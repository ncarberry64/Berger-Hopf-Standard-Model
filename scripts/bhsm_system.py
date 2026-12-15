"""Navigate and reproduce the BHSM systems milestone from any working directory."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bhsm.systems.integration import replay
from bhsm.systems.model import NOTES, SNAPSHOT, detail, document, load, route, snapshot


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2) + "\n"


def materialize(root):
    book, index, obligations, complete = load(root)
    report = snapshot(book, index, obligations, complete, replay(root))
    return {NOTES: document(book, index, obligations), SNAPSHOT: encode(report)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_mutually_exclusive_group()
    commands.add_argument("--topic", metavar="ID", help="one research question in JSON")
    commands.add_argument("--route", nargs=2, metavar=("FROM", "TO"), help="shortest declared path")
    commands.add_argument("--json", action="store_true", help="all research questions with inputs and outputs")
    commands.add_argument("--check", action="store_true", help="verify the two tracked products without writing")
    commands.add_argument("--write", action="store_true", help="rebuild only the research guide and baseline")
    args = parser.parse_args()
    book, index, _, _ = load(ROOT)
    for name in args.route or ([args.topic] if args.topic else []):
        if name not in index:
            parser.error("unknown topic " + name + ". Choose from " + ", ".join(index))
    if args.topic:
        print(encode(detail(book, index, args.topic)), end="")
    elif args.route:
        path = route(index, *args.route)
        if not path:
            parser.error("no declared path")
        print("Connection path only. Inspect each topic's assumptions before transferring a result.")
        print(path[0])
        for a, b in zip(path, path[1:]):
            print("  -- " + index[a]["outputs"][b] + " --> " + b)
    elif args.json:
        print(encode(dict(book, topics=[detail(book, index, key) for key in index])), end="")
    elif args.write or args.check:
        products = materialize(ROOT)
        if products != materialize(ROOT):
            raise SystemExit("The two materializations disagree.")
        for path, value in products.items():
            target = ROOT / path
            if args.write:
                target.parent.mkdir(exist_ok=True, parents=True)
                target.write_text(value, encoding="utf-8", newline="\n")
            elif not target.exists() or target.read_text(encoding="utf-8") != value:
                raise SystemExit(f"{path} differs. Investigate the discrepancy before rebuilding.")
            print(("Wrote " if args.write else "Verified ") + path.as_posix())
    else:
        for key, topic in index.items():
            print(f"{key:12} {topic['title']}")
        print("Use --topic ID, --route FROM TO, --json or --check.")


if __name__ == "__main__":
    # A Windows pipe may default to a code page that loses mathematical symbols.
    sys.stdout.reconfigure(encoding="utf-8")
    main()
