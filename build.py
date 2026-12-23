"""Generate the tracked Git marketplaces and optional ZIP from rules.txt and reminder.txt."""
import json
import re
from pathlib import Path
import shlex
from zipfile import ZipFile, ZipInfo

NAME = "korean-mode"
VERSION = "0.4.0"
MARKET = NAME + "-local"
DESCRIPTION = "한국어로 답할 때 결론을 먼저 쓰고 이유를 구체적으로 설명합니다."
STYLE_HEADER = """---
name: Korean Mode
description: 한국어 답변에 공통 작성 지침을 적용합니다.
keep-coding-instructions: true
force-for-plugin: false
---
"""


def read_sources(root):
    rules = (root / "rules.txt").read_bytes().decode("utf-8")
    if re.findall(r"^## (\d+)\.", rules, re.M) != list("123456789"):
        raise ValueError("Expected rules sections 1–9 in order")
    reminder = (root / "reminder.txt").read_bytes().decode("utf-8").strip("\n")
    if not 1 <= len(reminder.splitlines()) <= 10:
        raise ValueError("Expected at most 10 lines in reminder.txt")
    return rules, reminder


def hook_event(event, context):
    # A literal command keeps the entire payload visible during hook review.
    payload = {"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}
    command = "printf '%s\\n' " + shlex.quote(json.dumps(payload, ensure_ascii=False))
    return {event: [{"hooks": [dict(type="command", command=command)]}]}


def build_files(root):
    rules, reminder = read_sources(root)
    manifest = dict(name=NAME, version=VERSION, description=DESCRIPTION)
    return {
        ".claude-plugin/marketplace.json": dict(name=MARKET, owner=dict(name=NAME), description=DESCRIPTION,
            plugins=[dict(name=NAME, source="./plugins/claude")]),
        "plugins/claude/.claude-plugin/plugin.json": dict(manifest, author=dict(name=NAME), outputStyles="./output-styles/"),
        "plugins/claude/output-styles/korean-mode.md": STYLE_HEADER + rules,
        "plugins/claude/hooks/hooks.json": {"hooks": hook_event("UserPromptSubmit", reminder)},
        ".agents/plugins/marketplace.json": dict(name=MARKET, interface=dict(displayName="Korean Mode"),
            plugins=[dict(name=NAME, source=dict(source="local", path="./plugins/codex"),
                          policy=dict(installation="AVAILABLE", authentication="ON_INSTALL"),
                          category="Productivity")]),
        "plugins/codex/.codex-plugin/plugin.json": manifest,
        "plugins/codex/hooks/hooks.json": {"hooks": {
            **hook_event("SessionStart", rules),
            **hook_event("UserPromptSubmit", reminder),
        }},
        "rules.txt": rules,
        "reminder.txt": reminder,
        "INSTALL.ko.md": (root / "INSTALL.ko.md").read_text(encoding="utf-8"),
        "README.md": (root / "README.md").read_text(encoding="utf-8"),
    }


def serialize(data):
    return data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main():
    root = Path(__file__).resolve().parent
    files = build_files(root)
    out = root / "dist" / (NAME + "-" + VERSION + ".zip")
    out.parent.mkdir(exist_ok=True)
    with ZipFile(out, "w") as archive:
        for path, data in files.items():
            data = serialize(data)
            if "/" in path:
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data.encode("utf-8"))
            entry = ZipInfo(NAME + "/" + path)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    print(out)


if __name__ == "__main__":
    main()
