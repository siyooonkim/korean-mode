"""Offline integration check. Capture model inputs, never fabricate answers."""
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

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--review", action="store_true",
                    help="Open Codex in the temporary home for manual SessionStart review")
args = parser.parse_args()

root = Path(__file__).resolve().parent
rules = (root / "rules.txt").read_bytes().decode("utf-8")
prompt = "금요일 오후 3시 회의가 취소됐다고 팀에 알릴 문안만 써 줘."
requests = []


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


def check(body, context, expected):
    assert any(prompt in s for s in strings(body)), "prompt missing"
    count = sum(s.count(rules) for s in strings(context))
    full = sum(s.count(rules) for s in strings(body))
    markers = [sum(s.count(line) for s in strings(body))
               for line in (rules.splitlines()[0], rules.splitlines()[-1])]
    print(len(rules.encode()), "bytes, context / request / start / end", count, full, *markers)
    assert count == full == expected and markers == [expected, expected]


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
    with ZipFile(root / "dist/korean-mode-0.3.0.zip") as archive:
        # Only run the one literal printf built from the reviewed local rules.
        payload = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": rules}}
        literal = "printf '%s\\n' " + shlex.quote(json.dumps(payload, ensure_ascii=False))
        hook = json.loads(archive.read("korean-mode/plugins/codex/hooks/hooks.json"))
        if hook != {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": literal}]}]}}:
            raise ValueError("Unexpected hook definition")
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
        check(body, body["messages"], int(enabled))
    run("claude", "plugin", "uninstall", plugin)
    run("claude", "plugin", "marketplace", "remove", "korean-mode-local")

    run("codex", "plugin", "marketplace", "add", market)
    run("codex", "plugin", "add", plugin, "--json")
    provider = ["-c", 'model_provider="capture"', "-c", 'model="gpt-5.4"',
                "-c", 'model_providers.capture={name="Capture",base_url="' + base +
                '/v1",wire_api="responses",request_max_retries=0}']
    for trusted in ([False, True] if args.review else [False]):
        if trusted:
            print("Review only korean-mode's SessionStart hook in /hooks, then exit Codex.", flush=True)
            subprocess.run(["codex", *provider], cwd=project, env=env, check=True)
        body = run("codex", "exec", "--skip-git-repo-check", *provider, prompt, capture=True)
        check(body, [i for i in body["input"] if i.get("role") == "developer"], int(trusted))
    if not args.review:
        print("Trusted Codex hook not tested. Run smoke.py --review for manual approval.")
    run("codex", "plugin", "remove", plugin)
    run("codex", "plugin", "marketplace", "remove", "korean-mode-local")
    server.shutdown()
