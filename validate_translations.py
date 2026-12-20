"""Validate translation keys and numeric placeholders across language packs."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLACEHOLDER = re.compile(r"\{\d+\}")


def placeholders(value):
    if isinstance(value, str):
        return set(PLACEHOLDER.findall(value))
    if isinstance(value, list) and all(isinstance(line, str) for line in value):
        return set(PLACEHOLDER.findall("\n".join(value)))
    raise ValueError("Translation must be a string or a list of strings")


def main():
    packs = {}
    for path in sorted((ROOT / "lang").glob("*/translation.json")):
        packs[path.parent.name] = json.loads(path.read_text(encoding="utf-8"))
    if not packs:
        raise SystemExit("No translation packs found")

    reference = packs.get("en_us", next(iter(packs.values())))
    errors = []
    for locale, pack in packs.items():
        for key in sorted(reference.keys() - pack.keys()):
            errors.append(f"{locale}: missing {key}")
        for key in sorted(pack.keys() - reference.keys()):
            errors.append(f"{locale}: unexpected {key}")
        for key in reference.keys() & pack.keys():
            if type(reference[key]) is not type(pack[key]):
                errors.append(f"{locale}: type differs for {key}")
            elif placeholders(reference[key]) != placeholders(pack[key]):
                errors.append(f"{locale}: placeholders differ for {key}")
    if errors:
        raise SystemExit("\n".join(sorted(errors)))
    print(f"Validated {len(packs)} packs with {len(reference)} keys")


if __name__ == "__main__":
    main()
