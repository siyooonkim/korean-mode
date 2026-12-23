"""Offline lint for the Korean writing patterns banned by rules.txt.

Catches long sentences, quoted sentence subjects, nested modifier clauses, and
report/data translationese. This is a heuristic check, not a replacement for
reading the text.

  python3 lint.py --fixtures      # regression check against fixtures.json
  python3 lint.py FILE ...        # lint text files
"""
import argparse
import json
import re
from pathlib import Path

MAX_CHARS = 45

SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n+")
BULLET = re.compile(r"^\s*(?:[-*>]|\d+\.)\s+")
QUOTED_SUBJECT = re.compile(
    r"[\"“”'‘’][^\"“”'‘’\n]{12,}[\"“”'‘’]\s*(?:은|는|이|가|을|를|에|에서|와|과|로|으로|의|도|만)")
NESTED_CLAUSE = re.compile(
    r"(?:하는|되는|있는|없는|한|인|된)\s+[^,.;:!?\n]{1,30}?(?:이|가|은|는)\s+"
    r"[^,.;:!?\n]{1,30}?(?:에|에서|로|으로|와|과)\s+[^,.;:!?\n]{1,30}?"
    r"(?:인|한|된|있는|없는|하는|되는)\s*(?:경우|것|때)")
BANNED = [
    (re.compile(r"사후\s*등록"), "나중에 등록됨 / 휴무일 뒤에 등록됨"),
    (re.compile(r"(?:을|를)\s*사유로"), "~ 때문에 / 사유는 ~"),
    (re.compile(r"기등록"), "이미 등록된"),
    (re.compile(r"미관측"), "확인되지 않음 / 기록 없음"),
    (re.compile(r"경우가\s*(?:있습니다|있어요|있다)"), "~하기도 합니다 / ~할 수 있습니다"),
    (re.compile(r"상품\s*라인"), "주문 상품"),
    (re.compile(r"애셋\s*세트"), "광고 소재 묶음"),
]


def sentences(text):
    for line in text.splitlines():
        line = BULLET.sub("", line).strip()
        if not line:
            continue
        for part in SENTENCE_END.split(line):
            if part.strip():
                yield part.strip()


def violations(text):
    found = []
    for sentence in sentences(text):
        length = len(re.sub(r"\s", "", sentence))
        if length > MAX_CHARS:
            found.append(dict(kind="long_sentence", match=sentence, length=length))
        match = QUOTED_SUBJECT.search(sentence)
        if match:
            found.append(dict(kind="quoted_subject", match=match.group(0)))
        match = NESTED_CLAUSE.search(sentence)
        if match:
            found.append(dict(kind="nested_clause", match=match.group(0)))
        for pattern, fix in BANNED:
            match = pattern.search(sentence)
            if match:
                found.append(dict(kind="banned_phrase", match=match.group(0), fix=fix))
    return found


def check_fixtures(root):
    data = json.loads((root / "fixtures.json").read_text(encoding="utf-8"))
    failures = 0
    for case in data["bad"]:
        kinds = {v["kind"] for v in violations(case["text"])}
        missing = [kind for kind in case["expect"] if kind not in kinds]
        if missing:
            failures += 1
            print("FAIL bad:", case["name"], "missing", missing, "got", sorted(kinds))
        else:
            print("ok   bad:", case["name"], "->", ", ".join(sorted(kinds)))
    for case in data["good"]:
        found = violations(case["text"])
        if found:
            failures += 1
            print("FAIL good:", case["name"], found)
        else:
            print("ok   good:", case["name"])
    print(f"{len(data['bad'])} bad, {len(data['good'])} good, {failures} failures")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="*", help="text files to lint")
    parser.add_argument("--fixtures", action="store_true", help="run the fixtures.json regression check")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent

    if args.fixtures:
        raise SystemExit(1 if check_fixtures(root) else 0)

    total = 0
    for path in args.files:
        found = violations(open(path, encoding="utf-8").read())
        total += len(found)
        print(f"{path}: {len(found)} violations")
        for v in found:
            detail = f" ({v['length']} chars)" if v["kind"] == "long_sentence" else ""
            fix = f" -> {v['fix']}" if "fix" in v else ""
            print(f"  [{v['kind']}] {v['match']}{detail}{fix}")
    raise SystemExit(1 if total else 0)


if __name__ == "__main__":
    main()
