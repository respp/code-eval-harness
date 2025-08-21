import pytest

from code_eval.harness import evaluate
from code_eval.models import Outcome, Problem
from code_eval.providers import ScriptedGenerator

PROBLEM = Problem(
    id="add",
    prompt="Add two numbers.",
    entry_point="add",
    tests=["assert add(1, 2) == 3", "assert add(0, 0) == 0"],
)

GOOD = "Here you go:\n```python\ndef add(a, b):\n    return a + b\n```"
WRONG = "```python\ndef add(a, b):\n    return a - b\n```"
LOOP = "```python\ndef add(a, b):\n    while True:\n        pass\n```"
PROSE = "You can just use the + operator."


def test_counts_each_outcome_and_scores_pass_at_k():
    gen = ScriptedGenerator([GOOD, WRONG, PROSE, GOOD])
    report = evaluate([PROBLEM], gen, n=4, ks=[1, 2])

    [result] = report.problems
    assert result.correct == 2
    assert result.outcomes == {Outcome.PASSED: 2, Outcome.WRONG_ANSWER: 1, Outcome.NO_CODE: 1}
    assert result.pass_at_k[1] == pytest.approx(0.5)
    # 1 - C(2,2)/C(4,2) = 1 - 1/6
    assert result.pass_at_k[2] == pytest.approx(5 / 6)


def test_a_hung_sample_does_not_stop_the_run():
    gen = ScriptedGenerator([LOOP, GOOD])
    report = evaluate([PROBLEM], gen, n=2, ks=[1], timeout=1.0)
    assert report.problems[0].outcomes == {Outcome.TIMEOUT: 1, Outcome.PASSED: 1}


def test_overall_score_is_the_mean_over_problems(problems):
    two_sum, balanced = problems[0], problems[1]
    solved = (
        "```python\ndef two_sum(nums, target):\n"
        "    seen = {}\n"
        "    for i, x in enumerate(nums):\n"
        "        if target - x in seen:\n"
        "            return [seen[target - x], i]\n"
        "        seen[x] = i\n```"
    )
    gen = ScriptedGenerator([solved, solved, PROSE, PROSE])
    report = evaluate([two_sum, balanced], gen, n=2, ks=[1])
    assert report.pass_at_k[1] == pytest.approx(0.5)
    assert report.model == "scripted"


def test_prompt_names_the_entry_point():
    seen = []

    class Recorder:
        model = "recorder"

        def generate(self, prompt):
            seen.append(prompt)
            return GOOD

    evaluate([PROBLEM], Recorder(), n=1, ks=[1])
    assert seen == ["Add two numbers.\n\nWrite a function named `add`."]


def test_no_problems_is_an_error():
    with pytest.raises(ValueError):
        evaluate([], ScriptedGenerator([]), n=1, ks=[1])
