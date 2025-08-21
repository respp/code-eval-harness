from code_eval.extract import extract_code


def test_takes_the_last_block():
    reply = (
        "First try:\n```python\ndef f():\n    return 1\n```\n"
        "Fixed version:\n```python\ndef f():\n    return 2\n```\n"
    )
    assert extract_code(reply) == "def f():\n    return 2"


def test_accepts_bare_and_py_fences():
    assert extract_code("```\nx = 1\n```") == "x = 1"
    assert extract_code("```py\nx = 1\n```") == "x = 1"


def test_no_fence_is_no_code():
    assert extract_code("def f():\n    return 1") is None


def test_empty_block_is_no_code():
    assert extract_code("```python\n```") is None
