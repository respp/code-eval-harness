from types import SimpleNamespace

from code_eval.providers import DEFAULT_MODEL, SYSTEM_PROMPT, AnthropicGenerator


class FakeMessages:
    def __init__(self, content):
        self.content = content
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(content=self.content)


def text(t):
    return SimpleNamespace(type="text", text=t)


def test_sends_the_prompt_with_the_system_rules():
    messages = FakeMessages([text("```python\nx = 1\n```")])
    gen = AnthropicGenerator(client=SimpleNamespace(messages=messages), temperature=0.5)

    assert gen.generate("solve it") == "```python\nx = 1\n```"
    [call] = messages.calls
    assert call["model"] == DEFAULT_MODEL
    assert call["temperature"] == 0.5
    assert call["system"] == SYSTEM_PROMPT
    assert call["messages"] == [{"role": "user", "content": "solve it"}]


def test_joins_text_blocks_and_skips_the_rest():
    content = [text("part one "), SimpleNamespace(type="thinking", thinking="hmm"), text("two")]
    gen = AnthropicGenerator(client=SimpleNamespace(messages=FakeMessages(content)))
    assert gen.generate("x") == "part one two"
