"""Generate the tracked Git marketplaces and optional ZIP from rules.txt."""
import json
import re
from pathlib import Path
import shlex
from zipfile import ZipFile, ZipInfo

root = Path(__file__).resolve().parent
rules = (root / "rules.txt").read_bytes().decode("utf-8")
if re.findall(r"^## (\d+)\.", rules, re.M) != list("12345679") + ["10"]:
    raise ValueError("Expected experiment C sections 1–7, 9 and 10")

name = "korean-mode"
market = name + "-local"
manifest = dict(name=name, version="0.3.0", description="한국어로 답할 때 결론을 먼저 쓰고 이유를 구체적으로 설명합니다.")
style = """---
name: Korean Mode
description: 한국어 답변에 공통 작성 지침을 적용합니다.
keep-coding-instructions: true
force-for-plugin: false
---
""" + rules

# A literal command keeps the entire payload visible during hook review.
payload = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": rules}}
command = "printf '%s\\n' " + shlex.quote(json.dumps(payload, ensure_ascii=False))
files = {
    ".claude-plugin/marketplace.json": dict(name=market, owner=dict(name=name), description=manifest["description"],
        plugins=[dict(name=name, source="./plugins/claude")]),
    "plugins/claude/.claude-plugin/plugin.json": dict(manifest, author=dict(name=name), outputStyles="./output-styles/"),
    "plugins/claude/output-styles/korean-mode.md": style,
    ".agents/plugins/marketplace.json": dict(name=market, interface=dict(displayName="Korean Mode"),
        plugins=[dict(name=name, source=dict(source="local", path="./plugins/codex"),
                      policy=dict(installation="AVAILABLE", authentication="ON_INSTALL"),
                      category="Productivity")]),
    "plugins/codex/.codex-plugin/plugin.json": manifest,
    "plugins/codex/hooks/hooks.json": {"hooks": {"SessionStart": [
        {"hooks": [dict(type="command", command=command)]}
    ]}},
    "rules.txt": rules,
    "INSTALL.ko.md": (root / "INSTALL.ko.md").read_text(encoding="utf-8"),
    "README.md": (root / "README.md").read_text(encoding="utf-8"),
}
out = root / "dist" / (name + "-" + manifest["version"] + ".zip")
out.parent.mkdir(exist_ok=True)
with ZipFile(out, "w") as archive:
    for path, data in files.items():
        if not isinstance(data, str):
            data = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        if "/" in path:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data.encode("utf-8"))
        entry = ZipInfo(name + "/" + path)
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, data)
print(out)
