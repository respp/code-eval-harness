# code-eval-harness

A small harness to check whether an LLM writes Python that actually works. It asks a model for
`n` solutions per problem, runs each one against hidden tests in a child process with a timeout
and a memory limit, sorts the failures (wrong answer, runtime error, syntax error, timeout, no
code) and reports pass@k with the unbiased estimator from the Codex paper.

It also serves a tiny FastAPI grader: paste a full model reply and get a verdict for one problem.

## Run it

Needs [uv](https://docs.astral.sh/uv/) and Python 3.12.

```sh
uv sync
uv run pytest -q                      # no API key needed, the model is faked in tests
```

Score a model (needs `ANTHROPIC_API_KEY`):

```sh
uv run code-eval problems -n 10 -k 1 -k 5
```

```json
{
  "model": "claude-sonnet-4-20250514",
  "samples_per_problem": 10,
  "problems": [
    {"problem_id": "two_sum", "samples": 10, "correct": 9,
     "outcomes": {"passed": 9, "wrong_answer": 1}, "pass_at_k": {"1": 0.9, "5": 1.0}}
  ],
  "pass_at_k": {"1": 0.9, "5": 1.0}
}
```

(The numbers above show the shape of the output, not a real measurement.)

Grade replies by hand:

```sh
CODE_EVAL_PROBLEMS=problems uv run uvicorn code_eval.api:app_from_env --factory
curl -s localhost:8000/problems
curl -s -X POST localhost:8000/problems/two_sum/grade \
  -H 'content-type: application/json' \
  -d '{"reply": "```python\ndef two_sum(nums, target):\n    return [0, 1]\n```"}'
# {"outcome":"wrong_answer","passed_tests":2,"total_tests":4,"detail":"assert two_sum([3, 2, 4], 6) == [1, 2]"}
```

## Problems

One JSON file per problem in `problems/`: an `id`, the `prompt` the model sees, the
`entry_point` function name and a list of `tests`, one `assert` each. The API never returns the
tests.

## Design decisions

- **Each test runs on its own.** The runner keeps going after the first failure, so a verdict
  says "4 of 6 passed" and which assert broke first, not only "failed".
- **The verdict goes to a file, not stdout.** A solution can print whatever it wants; it cannot
  print a fake pass. If the process dies before writing the file (`os._exit`, killed by a limit)
  it counts as a runtime error.
- **Syntax is checked before spawning anything.** `compile()` in the parent is cheap and gives a
  clean `syntax_error` instead of a traceback from the child.
- **The last fenced block wins.** Models often show a first try or a usage example before the
  final answer. A reply with no fence is `no_code`; the harness does not guess which lines are
  Python.
- **pass@k uses the unbiased estimator** (`1 - C(n-c, k) / C(n, k)`), checked in the tests
  against brute force over every combination. The run score is the mean over problems.
- **The model sits behind a one-method `Generator` protocol**, so tests use a scripted generator
  and a fake Anthropic client, and nothing calls a paid API in CI.

## Limits

The child process has `rlimit` caps on CPU and memory and an empty environment, but it is not a
container: it can still read files and open sockets, so only run model code you would run on
your own machine. Samples run one after another, not in parallel.

## License

MIT
