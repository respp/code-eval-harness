from enum import StrEnum

from pydantic import BaseModel, Field


class Problem(BaseModel):
    id: str
    prompt: str
    entry_point: str
    # Hidden tests: one assert statement per item, run against the solution.
    tests: list[str] = Field(min_length=1)


class Outcome(StrEnum):
    PASSED = "passed"
    WRONG_ANSWER = "wrong_answer"
    RUNTIME_ERROR = "runtime_error"
    SYNTAX_ERROR = "syntax_error"
    TIMEOUT = "timeout"
    NO_CODE = "no_code"


class Verdict(BaseModel):
    outcome: Outcome
    passed_tests: int = 0
    total_tests: int = 0
    detail: str = ""


class ProblemReport(BaseModel):
    problem_id: str
    samples: int
    correct: int
    outcomes: dict[Outcome, int]
    pass_at_k: dict[int, float]


class RunReport(BaseModel):
    model: str
    samples_per_problem: int
    problems: list[ProblemReport]
    pass_at_k: dict[int, float]
