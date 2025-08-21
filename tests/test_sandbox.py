from code_eval.models import Outcome
from code_eval.sandbox import run_solution

TESTS = ["assert add(1, 2) == 3", "assert add(-1, 1) == 0", "assert add(2, 2) == 4"]


def test_correct_solution_passes():
    v = run_solution("def add(a, b):\n    return a + b", TESTS)
    assert v.outcome is Outcome.PASSED
    assert (v.passed_tests, v.total_tests) == (3, 3)


def test_wrong_answer_counts_partial_passes():
    # Right for 1+2 and -1+1 by accident, wrong for 2+2.
    v = run_solution("def add(a, b):\n    return 3 if a == 1 else a + b - (a == 2)", TESTS)
    assert v.outcome is Outcome.WRONG_ANSWER
    assert v.passed_tests == 2
    assert v.detail == "assert add(2, 2) == 4"


def test_exception_is_runtime_error():
    v = run_solution("def add(a, b):\n    return a + b + None", TESTS)
    assert v.outcome is Outcome.RUNTIME_ERROR
    assert "TypeError" in v.detail


def test_crash_on_import_is_runtime_error():
    v = run_solution("import does_not_exist\ndef add(a, b):\n    return a + b", TESTS)
    assert v.outcome is Outcome.RUNTIME_ERROR
    assert v.passed_tests == 0


def test_syntax_error_never_runs():
    v = run_solution("def add(a, b)\n    return a + b", TESTS)
    assert v.outcome is Outcome.SYNTAX_ERROR


def test_infinite_loop_times_out():
    v = run_solution("def add(a, b):\n    while True:\n        pass", TESTS, timeout=1.0)
    assert v.outcome is Outcome.TIMEOUT


def test_memory_hog_is_stopped():
    code = "def add(a, b):\n    x = bytearray(2 * 1024 ** 3)\n    return a + b"
    v = run_solution(code, TESTS)
    assert v.outcome is Outcome.RUNTIME_ERROR
    assert "MemoryError" in v.detail


def test_hard_exit_has_no_verdict():
    v = run_solution("import os\nos._exit(0)", TESTS)
    assert v.outcome is Outcome.RUNTIME_ERROR
    assert v.detail == "process died without a verdict"


def test_printing_does_not_fake_a_pass():
    code = 'print(\'{"passed": 3, "total": 3, "kind": "passed"}\')\ndef add(a, b):\n    return 0'
    v = run_solution(code, TESTS)
    assert v.outcome is Outcome.WRONG_ANSWER


def test_missing_code():
    assert run_solution(None, TESTS).outcome is Outcome.NO_CODE
