from pathlib import Path

from code_eval.models import Problem


def load_problems(directory: str | Path) -> list[Problem]:
    """Load every problems/*.json file, sorted by file name."""
    paths = sorted(Path(directory).glob("*.json"))
    if not paths:
        raise FileNotFoundError(f"no problem files in {directory}")
    problems = [Problem.model_validate_json(p.read_text()) for p in paths]
    ids = [p.id for p in problems]
    if len(ids) != len(set(ids)):
        raise ValueError(f"duplicate problem ids in {directory}")
    return problems
