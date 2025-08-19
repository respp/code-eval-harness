from collections import Counter

from code_eval.extract import extract_code
from code_eval.models import Outcome, Problem, ProblemReport, RunReport, Verdict
from code_eval.passk import pass_at_k
from code_eval.providers import Generator
from code_eval.sandbox import run_solution


def build_prompt(problem: Problem) -> str:
    return f"{problem.prompt.strip()}\n\nWrite a function named `{problem.entry_point}`."


def evaluate_problem(
    problem: Problem, generator: Generator, n: int, ks: list[int], timeout: float
) -> ProblemReport:
    prompt = build_prompt(problem)
    verdicts: list[Verdict] = []
    for _ in range(n):
        reply = generator.generate(prompt)
        verdicts.append(run_solution(extract_code(reply), problem.tests, timeout))

    outcomes = Counter(v.outcome for v in verdicts)
    correct = outcomes[Outcome.PASSED]
    return ProblemReport(
        problem_id=problem.id,
        samples=n,
        correct=correct,
        outcomes=dict(outcomes),
        pass_at_k={k: pass_at_k(n, correct, k) for k in ks},
    )


def evaluate(
    problems: list[Problem],
    generator: Generator,
    n: int,
    ks: list[int],
    timeout: float = 5.0,
) -> RunReport:
    if not problems:
        raise ValueError("no problems to evaluate")
    reports = [evaluate_problem(p, generator, n, ks, timeout) for p in problems]
    # The benchmark score is the mean of the per-problem estimates.
    overall = {k: sum(r.pass_at_k[k] for r in reports) / len(reports) for k in ks}
    return RunReport(
        model=generator.model,
        samples_per_problem=n,
        problems=reports,
        pass_at_k=overall,
    )
