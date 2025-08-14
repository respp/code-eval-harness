import json
import resource
import subprocess
import sys
import tempfile
from pathlib import Path

from code_eval.models import Outcome, Verdict

MEMORY_LIMIT_BYTES = 512 * 1024 * 1024

# Runs inside the child process. It loads the solution, then runs every
# hidden test on its own so a single failure does not hide how many passed.
# The verdict goes to a file, not stdout, because the solution can print.
RUNNER = """
import json, sys, traceback

def main():
    tests = json.load(open("tests.json"))
    result = {"passed": 0, "total": len(tests), "kind": "passed", "detail": ""}
    ns = {"__name__": "solution"}
    try:
        exec(compile(open("solution.py").read(), "solution.py", "exec"), ns)
    except BaseException:
        result.update(kind="runtime_error", detail=traceback.format_exc(limit=2))
        return result
    for test in tests:
        try:
            exec(test, dict(ns))
            result["passed"] += 1
        except AssertionError:
            if result["kind"] == "passed":
                result.update(kind="wrong_answer", detail=test)
        except BaseException:
            if result["kind"] == "passed":
                result.update(kind="runtime_error", detail=traceback.format_exc(limit=2))
    return result

json.dump(main(), open("verdict.json", "w"))
"""


def _limit_resources(timeout: float) -> None:
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT_BYTES, MEMORY_LIMIT_BYTES))
    cpu = int(timeout) + 1
    resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))


def run_solution(code: str | None, tests: list[str], timeout: float = 5.0) -> Verdict:
    """Run one candidate solution against the hidden tests in a child process."""
    total = len(tests)
    if not code:
        return Verdict(outcome=Outcome.NO_CODE, total_tests=total)
    try:
        compile(code, "solution.py", "exec")
    except SyntaxError as err:
        return Verdict(outcome=Outcome.SYNTAX_ERROR, total_tests=total, detail=str(err))

    with tempfile.TemporaryDirectory(prefix="code-eval-") as tmp:
        work = Path(tmp)
        (work / "solution.py").write_text(code)
        (work / "tests.json").write_text(json.dumps(tests))
        (work / "runner.py").write_text(RUNNER)
        try:
            subprocess.run(
                [sys.executable, "-I", "runner.py"],
                cwd=work,
                env={},
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                timeout=timeout,
                preexec_fn=lambda: _limit_resources(timeout),
                check=False,
            )
        except subprocess.TimeoutExpired:
            return Verdict(outcome=Outcome.TIMEOUT, total_tests=total, detail=f"over {timeout}s")

        verdict_file = work / "verdict.json"
        if not verdict_file.exists():
            # Killed before it could write: CPU limit, out of memory or os._exit.
            return Verdict(
                outcome=Outcome.RUNTIME_ERROR,
                total_tests=total,
                detail="process died without a verdict",
            )
        raw = json.loads(verdict_file.read_text())

    return Verdict(
        outcome=Outcome(raw["kind"]),
        passed_tests=raw["passed"],
        total_tests=raw["total"],
        detail=raw["detail"],
    )
