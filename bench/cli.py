import argparse
import os
import sys

from . import report
from .runner import Ollama, evaluate, save


def main() -> None:
    parser = argparse.ArgumentParser(prog="tllm-bench", description="Turkish benchmark for local LLMs on Ollama")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="evaluate one or more Ollama models")
    run.add_argument("models", nargs="+")
    run.add_argument("--pull", action="store_true", help="pull the model first")
    run.add_argument("--delete", action="store_true", help="delete the model after the run")
    run.add_argument("--label", help="display name (single model only)")
    run.add_argument("--source", help="link to the model page (single model only)")
    run.add_argument("--ollama", default=os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434"))
    sub.add_parser("report", help="rebuild README table and docs/index.html")
    args = parser.parse_args()

    if args.command == "report":
        from .card import write_card

        print(f"{report.build()} model raporlandı")
        print(f"kart: {write_card()}")
        return

    ollama = Ollama(args.ollama)
    single = len(args.models) == 1
    failed = 0
    for model in args.models:
        try:
            if args.pull:
                print(f"indiriliyor: {model}", flush=True)
                ollama.pull(model)
            result = evaluate(ollama, model, args.label if single else None, args.source if single else None)
            path = save(result)
            print(f"{result['label']}: {result['total_score']}/{result['max_score']} · {result['avg_tok_s']} tok/s → {path.name}")
            for task_id, row in result["tasks"].items():
                print(f"  {task_id:7} {row['score']:>2}  {row['note']}")
        except Exception as error:
            failed += 1
            print(f"{model}: hata: {error}", file=sys.stderr)
        finally:
            if args.delete:
                try:
                    ollama.delete(model)
                except Exception:
                    pass
    report.build()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
