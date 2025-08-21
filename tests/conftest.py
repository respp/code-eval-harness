from pathlib import Path

import pytest

from code_eval.problems import load_problems

PROBLEMS_DIR = Path(__file__).parent.parent / "problems"


@pytest.fixture
def problems():
    return load_problems(PROBLEMS_DIR)
