import pytest
from fastapi.testclient import TestClient

from code_eval.api import create_app


@pytest.fixture
def client(problems):
    return TestClient(create_app(problems, timeout=2.0))


def test_lists_problems_without_their_tests(client):
    body = client.get("/problems").json()
    assert [p["id"] for p in body] == ["two_sum", "balanced_brackets", "merge_intervals"]
    assert all("tests" not in p for p in body)
    assert body[1]["test_count"] == 6


def test_grades_a_full_model_reply(client):
    reply = (
        "Use a stack.\n```python\n"
        "def is_balanced(s):\n"
        "    pairs = {')': '(', ']': '[', '}': '{'}\n"
        "    stack = []\n"
        "    for ch in s:\n"
        "        if ch in '([{':\n"
        "            stack.append(ch)\n"
        "        elif ch in pairs:\n"
        "            if not stack or stack.pop() != pairs[ch]:\n"
        "                return False\n"
        "    return not stack\n```"
    )
    r = client.post("/problems/balanced_brackets/grade", json={"reply": reply})
    assert r.status_code == 200
    assert r.json() == {"outcome": "passed", "passed_tests": 6, "total_tests": 6, "detail": ""}


def test_reports_the_first_failing_test(client):
    reply = "```python\ndef merge_intervals(xs):\n    return xs\n```"
    body = client.post("/problems/merge_intervals/grade", json={"reply": reply}).json()
    assert body["outcome"] == "wrong_answer"
    assert body["passed_tests"] == 1
    assert (
        body["detail"] == "assert merge_intervals([[1, 3], [2, 6], [8, 10]]) == [[1, 6], [8, 10]]"
    )


def test_unknown_problem_is_404(client):
    r = client.post("/problems/nope/grade", json={"reply": "```\nx\n```"})
    assert r.status_code == 404
