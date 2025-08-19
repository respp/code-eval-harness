import argparse

from code_eval.harness import evaluate
from code_eval.problems import load_problems
from code_eval.providers import DEFAULT_MODEL, AnthropicGenerator


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Sample solutions from a model and score pass@k.")
    parser.add_argument("problems", help="directory with problem JSON files")
    parser.add_argument("-n", "--samples", type=int, default=5, help="samples per problem")
    parser.add_argument("-k", type=int, action="append", help="k for pass@k (repeatable)")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--temperature", type=float, default=0.8)
    parser.add_argument("--timeout", type=float, default=5.0, help="seconds per solution")
    args = parser.parse_args(argv)

    ks = sorted(set(args.k or [1]))
    if max(ks) > args.samples:
        parser.error("every k must be <= samples")

    generator = AnthropicGenerator(model=args.model, temperature=args.temperature)
    report = evaluate(load_problems(args.problems), generator, args.samples, ks, args.timeout)
    print(report.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
