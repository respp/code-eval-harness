import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from code_eval.extract import extract_code
from code_eval.models import Problem, Verdict
from code_eval.problems import load_problems
from code_eval.sandbox import run_solution


class GradeRequest(BaseModel):
    # The full model reply, fences and all. The same extraction as the CLI runs on it.
    reply: str


class ProblemSummary(BaseModel):
    id: str
    prompt: str
    entry_point: str
    test_count: int


def create_app(problems: list[Problem], timeout: float = 5.0) -> FastAPI:
    by_id = {p.id: p for p in problems}
    app = FastAPI(title="code-eval-harness")

    @app.get("/problems")
    def list_problems() -> list[ProblemSummary]:
        # The tests stay hidden: a grader that shows them gets solutions tuned to them.
        return [
            ProblemSummary(
                id=p.id, prompt=p.prompt, entry_point=p.entry_point, test_count=len(p.tests)
            )
            for p in problems
        ]

    @app.post("/problems/{problem_id}/grade")
    def grade(problem_id: str, body: GradeRequest) -> Verdict:
        problem = by_id.get(problem_id)
        if problem is None:
            raise HTTPException(status_code=404, detail=f"unknown problem {problem_id}")
        return run_solution(extract_code(body.reply), problem.tests, timeout)

    return app


def app_from_env() -> FastAPI:
    return create_app(load_problems(os.environ.get("CODE_EVAL_PROBLEMS", "problems")))
