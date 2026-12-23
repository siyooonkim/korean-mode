"""Compare real Claude Code answers with korean-mode off and on.

Runs each prompt several times per condition, counts phrases that rules.txt
asks the model to avoid, and writes a blind side-by-side file for human review.
Uses the local Claude Code login, so every run spends real model quota.
"""
import argparse
import json
import random
import re
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import lint

PROMPTS = [
    "Redis 캐시를 붙이면 우리 API 응답이 빨라질까? 판단 기준을 설명해줘.",
    "방금 로그인 API에 JWT 리프레시 토큰 로테이션을 추가했다고 가정하고, 팀장에게 보낼 작업 보고를 써줘.",
    "마이크로서비스와 모놀리스 중 5명 스타트업이면 뭘 고를지 추천해줘.",
    "Python에서 'list index out of range' 오류가 나는 흔한 원인과 해결 방법을 알려줘.",
    "Git rebase와 merge의 차이를 처음 배우는 사람에게 설명해줘.",
    "다음 분기 백엔드 팀 목표를 세 줄로 정리해줘. 주제는 장애 대응 시간 단축이야.",
    "PostgreSQL 인덱스를 추가했는데 쿼리가 오히려 느려졌어. 가능한 원인이 뭐야?",
    "코드 리뷰에서 동료의 PR을 반려해야 해. 기분 나쁘지 않게 코멘트를 써줘.",
]

root = Path(__file__).resolve().parent


def avoided_phrases(rules):
    section = re.search(r"^## 5\..*?(?=^## )", rules, re.M | re.S).group(0)
    return [line[2:].rstrip(".") for line in section.splitlines() if line.startswith("- ")]


def ask(prompt, enabled, model, project):
    cmd = ["claude", "-p"]
    if model:
        cmd += ["--model", model]
    if enabled:
        cmd += ["--plugin-dir", str(root / "plugins/claude"),
                "--settings", json.dumps({"outputStyle": "korean-mode:Korean Mode"})]
    p = subprocess.run(cmd + [prompt], cwd=project, text=True, timeout=600,
                       stdin=subprocess.DEVNULL, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"claude exited {p.returncode}: {p.stderr[-800:]}")
    return p.stdout.strip()


def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=positive, default=3, help="answers per prompt and condition (default 3)")
    parser.add_argument("--limit", type=positive, help="use only the first N prompts")
    parser.add_argument("--model", help="model passed to claude --model")
    parser.add_argument("--jobs", type=positive, default=4, help="parallel claude processes (default 4)")
    parser.add_argument("--seed", type=int, help="seed for the blind A/B order (default: random, saved in the key)")
    args = parser.parse_args()
    seed = args.seed if args.seed is not None else random.randrange(2 ** 32)

    rules = (root / "rules.txt").read_text(encoding="utf-8")
    phrases = avoided_phrases(rules)
    prompts = PROMPTS[:args.limit] if args.limit else PROMPTS
    jobs = [(i, run, on) for i in range(len(prompts)) for run in range(args.runs) for on in (False, True)]

    # An empty project keeps repository instructions such as CLAUDE.md out of both conditions.
    with tempfile.TemporaryDirectory() as project, ThreadPoolExecutor(args.jobs) as pool:
        futures = [pool.submit(ask, prompts[i], on, args.model, project) for i, _, on in jobs]
        try:
            answers = [f.result() for f in futures]
        except Exception:
            pool.shutdown(cancel_futures=True)
            raise

    results = []
    for (i, run, on), text in zip(jobs, answers):
        hits = {p: text.count(p) for p in phrases if p in text}
        results.append(dict(prompt=prompts[i], run=run, enabled=on, chars=len(text), avoided=hits,
                            violations=[v["kind"] for v in lint.violations(text)], answer=text))

    print(f"{len(prompts)} prompts x {args.runs} runs, {len(phrases)} avoided phrases from rules.txt section 5")
    print("condition  answers  avg_chars  avoided_phrase_hits  lint_violations")
    for on in (False, True):
        rows = [r for r in results if r["enabled"] == on]
        print(f"{'on' if on else 'off':<9}  {len(rows):>7}  {sum(r['chars'] for r in rows) / len(rows):>9.0f}"
              f"  {sum(sum(r['avoided'].values()) for r in rows):>19}"
              f"  {sum(len(r['violations']) for r in rows):>15}")

    out = root / "dist" / ("eval-" + time.strftime("%Y%m%d-%H%M%S"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    rng = random.Random(seed)
    blind, key = [], []
    for i, prompt in enumerate(prompts):
        for run in range(args.runs):
            pair = [r for r in results if r["prompt"] == prompt and r["run"] == run]
            rng.shuffle(pair)
            n = len(key) + 1
            key.append(dict(pair=n, A="on" if pair[0]["enabled"] else "off", B="on" if pair[1]["enabled"] else "off"))
            blind.append(f"## {n}. {prompt}\n\n### A\n\n{pair[0]['answer']}\n\n### B\n\n{pair[1]['answer']}\n")
    (out / "blind.md").write_text("\n---\n\n".join(blind), encoding="utf-8")
    (out / "blind-key.json").write_text(json.dumps(dict(seed=seed, pairs=key), indent=1) + "\n", encoding="utf-8")
    print("saved", out)


if __name__ == "__main__":
    main()
