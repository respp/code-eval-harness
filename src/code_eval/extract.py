import re

FENCE = re.compile(r"```(?:python|py)?[ \t]*\n(.*?)```", re.DOTALL)


def extract_code(text: str) -> str | None:
    """Return the last fenced code block in a model reply.

    Models often show a wrong first try or a usage example before the final
    answer, so the last block wins. A reply with no fence counts as no code:
    guessing which lines are Python is worse than failing loudly.
    """
    blocks = FENCE.findall(text)
    if not blocks:
        return None
    code = blocks[-1].strip("\n")
    return code or None
