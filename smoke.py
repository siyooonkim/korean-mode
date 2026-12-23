"""Offline and integration checks. Capture model inputs, never fabricate answers."""
import argparse
import json
import os
import shlex
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
import subprocess
import tempfile
from threading import Thread
from zipfile import ZipFile

import build
import lint

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--review", action="store_true",
                    help="Open Codex in the temporary home for manual hook review")
parser.add_argument("--offline", action="store_true",
                    help="Only check built files, hooks and lint fixtures; do not run claude or codex")
args = parser.parse_args()

root = Path(__file__).resolve().parent
rules, reminder = build.read_sources(root)
prompt = "금요일 오후 3시 회의가 취소됐다고 팀에 알릴 문안만 써 줘."
requests = []


def hook_literal(event, context):
    payload = {"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}
    return "printf '%s\\n' " + shlex.quote(json.dumps(payload, ensure_ascii=False))


def offline_checks():
    files = build.build_files(root)
    for path, data in files.items():
        if "/" not in path:
            continue
        on_disk = (root / path).read_text(encoding="utf-8")
        assert (json.loads(on_disk) if not isinstance(data, str) else on_disk) == data, \
            f"{path} is out of sync with rules.txt/reminder.txt; run python3 build.py"
    required = ["35~45자", "큰따옴표", "관형절", "사후 등록", "~을/를 사유로", "기등록",
                "미관측", "경우가 있습니다", "상품 라인", "애셋 세트"]
    missing = [phrase for phrase in required if phrase not in rules]
    assert not missing, f"rules.txt is missing: {missing}"
    assert 1 <= len(reminder.splitlines()) <= 10
    for path, event, context in (("plugins/claude/hooks/hooks.json", "UserPromptSubmit", reminder),
                                 ("plugins/codex/hooks/hooks.json", "SessionStart", rules),
                                 ("plugins/codex/hooks/hooks.json", "UserPromptSubmit", reminder)):
        command = files[path]["hooks"][event][0]["hooks"][0]["command"]
        assert command == hook_literal(event, context), (path, event)
        out = subprocess.run(["sh", "-c", command], text=True, capture_output=True, check=True).stdout
        assert json.loads(out)["hookSpecificOutput"] == \
            {"hookEventName": event, "additionalContext": context}, (path, event)
    print("built files in sync; rules and reminder hooks print the expected payload")
    failures = lint.check_fixtures(root)
    assert not failures, "lint fixture check failed"


class Capture(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if self.path.endswith(("/messages", "/responses")) or "/messages?" in self.path:
            requests.append(json.loads(body))
        self.send_error(400, "End of local input check")

    def log_message(self, *args):
        pass


def run(*args, capture=False):
    requests.clear()
    p = subprocess.run(args, cwd=project, env=env, text=True, timeout=25,
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if capture:
        if not requests:
            raise RuntimeError(p.stdout[-1200:])
        return requests[-1]
    print(p.stdout.strip())
    p.check_returncode()


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, (list, dict)):
        for v in obj.values() if isinstance(obj, dict) else obj:
            yield from strings(v)


def check(body, context, expected, expected_reminder):
    assert any(prompt in s for s in strings(body)), "prompt missing"
    count = sum(s.count(rules) for s in strings(context))
    full = sum(s.count(rules) for s in strings(body))
    markers = [sum(s.count(line) for s in strings(body))
               for line in (rules.splitlines()[0], rules.splitlines()[-1])]
    rem = sum(s.count(reminder) for s in strings(body))
    print(len(rules.encode()), "bytes, context / request / start / end", count, full, *markers, "reminder", rem)
    assert count == full == expected and markers == [expected, expected]
    assert (rem >= 1) if expected_reminder else (rem == 0)


if args.offline:
    offline_checks()
    print("offline checks passed")
    raise SystemExit(0)

with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Capture) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:" + str(server.server_port)
    home = Path(tmp).resolve()
    project = home / "project"
    project.mkdir()
    (home / ".codex").mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), LANG="en_US.UTF-8",
               CODEX_HOME=str(home / ".codex"), CLAUDE_CONFIG_DIR=str(home / ".claude"),
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
               CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
               CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT="0", ANTHROPIC_API_KEY="dummy",
               ANTHROPIC_BASE_URL=base)
    with ZipFile(root / f"dist/{build.NAME}-{build.VERSION}.zip") as archive:
        # Only run the literal printf commands built from the reviewed local sources.
        session_literal = hook_literal("SessionStart", rules)
        reminder_literal = hook_literal("UserPromptSubmit", reminder)
        hook = json.loads(archive.read("korean-mode/plugins/codex/hooks/hooks.json"))
        if hook != {"hooks": {
                "SessionStart": [{"hooks": [{"type": "command", "command": session_literal}]}],
                "UserPromptSubmit": [{"hooks": [{"type": "command", "command": reminder_literal}]}],
        }}:
            raise ValueError("Unexpected Codex hook definition")
        claude_hook = json.loads(archive.read("korean-mode/plugins/claude/hooks/hooks.json"))
        if claude_hook != {"hooks": {
                "UserPromptSubmit": [{"hooks": [{"type": "command", "command": reminder_literal}]}],
        }}:
            raise ValueError("Unexpected Claude hook definition")
        if json.loads(archive.read("korean-mode/plugins/codex/.codex-plugin/plugin.json")).get("hooks"):
            raise ValueError("Unexpected hook override")
        for entry in archive.namelist():
            assert archive.read(entry) == (root / entry.split("/", 1)[1]).read_bytes(), entry
        archive.extractall(home)
    market = str(home / "korean-mode")
    plugin = "korean-mode@korean-mode-local"
    run("claude", "plugin", "marketplace", "add", market)
    run("claude", "plugin", "install", plugin)
    for enabled in (False, True):
        settings = {"outputStyle": "korean-mode:Korean Mode"} if enabled else {}
        body = run("claude", "-p", "--settings", json.dumps(settings), prompt, capture=True)
        # The plugin's UserPromptSubmit hook adds the reminder even before the output style is chosen.
        check(body, body["messages"], int(enabled), 1)
    run("claude", "plugin", "uninstall", plugin)
    run("claude", "plugin", "marketplace", "remove", "korean-mode-local")

    run("codex", "plugin", "marketplace", "add", market)
    run("codex", "plugin", "add", plugin, "--json")
    provider = ["-c", 'model_provider="capture"', "-c", 'model="gpt-5.4"',
                "-c", 'model_providers.capture={name="Capture",base_url="' + base +
                '/v1",wire_api="responses",request_max_retries=0}']
    for trusted in ([False, True] if args.review else [False]):
        if trusted:
            print("Review only korean-mode's SessionStart and UserPromptSubmit hooks in /hooks, then exit Codex.", flush=True)
            subprocess.run(["codex", *provider], cwd=project, env=env, check=True)
        body = run("codex", "exec", "--skip-git-repo-check", *provider, prompt, capture=True)
        check(body, [i for i in body["input"] if i.get("role") == "developer"], int(trusted), int(trusted))
    if not args.review:
        print("Trusted Codex hooks not tested. Run smoke.py --review for manual approval.")
    run("codex", "plugin", "remove", plugin)
    run("codex", "plugin", "marketplace", "remove", "korean-mode-local")
    server.shutdown()
