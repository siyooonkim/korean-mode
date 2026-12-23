# korean-mode 설치 안내

지금 쓰는 환경이 Orca 봇 채팅이면 [Orca 봇 설정](#orca-봇-설정)만 진행하세요. Claude Code나 Codex CLI를 직접 쓰고 있다면 [기존 설치 확인](#기존-설치-확인)부터 시작하세요.

Claude Code와 Codex CLI 중 현재 사용하는 도구에만 설치하세요. 두 도구 모두 마켓플레이스 이름은 `korean-mode-local`입니다. GitHub와 [설치용 ZIP](#zip으로-설치하기) 중 한 가지 방법만 선택하세요.

## 기존 설치 확인

아래 명령으로 현재 사용하는 도구의 마켓플레이스와 플러그인 목록을 확인하세요.

| 도구 | 마켓플레이스 | 플러그인 |
| --- | --- | --- |
| Claude Code | `claude plugin marketplace list` | `claude plugin list --json` |
| Codex CLI | `codex plugin marketplace list` | `codex plugin list --json` |

- `korean-mode@korean-mode-local`이 이미 있으면 재설치하지 말고 [설정 방법](#직접-활성화하기)을 확인하세요.
- 예전 버전인 `natural-korean@natural-korean-local`을 사용 중이라면 [이전 방법](#기존-버전에서-이전하기)을 먼저 읽어 주세요. 두 버전을 함께 켜면 지침이 중복될 수 있습니다.
- `korean-mode-local`이 이미 같은 저장소를 가리키면 아래 첫 번째 명령은 건너뛰세요. 출처가 다르거나 확인할 수 없다면 설치를 멈추세요.

## GitHub에서 설치하기

사용하는 도구에 해당하는 명령만 터미널에서 실행하세요. 마지막 명령은 설치 결과를 보여 줍니다.

Claude Code

```sh
claude plugin marketplace add siyooonkim/korean-mode
claude plugin install korean-mode@korean-mode-local
claude plugin list --json
```

Codex CLI

```sh
codex plugin marketplace add siyooonkim/korean-mode
codex plugin add korean-mode@korean-mode-local
codex plugin list --marketplace korean-mode-local --json
```

새로 설치했다면 목록에서 `korean-mode@korean-mode-local`을 찾으세요. 버전은 `0.4.0`, `enabled`는 `true`여야 합니다. 이 값만으로 작성 지침이 적용됐는지는 알 수 없습니다.

## 직접 활성화하기

- Claude Code를 다시 열고 `/output-style`에서 `korean-mode:Korean Mode`를 선택하세요. 현재 프로젝트에 설정이 저장됩니다. 기존 코딩 지침을 유지하려면 전체 시스템 프롬프트를 사용하세요. 짧은 프롬프트를 쓰고 있다면 터미널에서 `CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT=0 claude`로 실행하세요. 플러그인이 켜져 있으면 프롬프트를 보낼 때마다 `UserPromptSubmit` 훅이 핵심 리마인드를 함께 넣습니다. `/hooks`에서 `Source`가 `Plugin - korean-mode@korean-mode-local`인 `UserPromptSubmit` 훅을 확인하세요.
- Codex CLI를 다시 열고 시작 화면의 `Review hooks` 또는 `/hooks`에서 `SessionStart`와 `UserPromptSubmit` 훅을 선택하세요. 이름이 `Unnamed hook`으로 표시될 수 있습니다. `Source`가 `Plugin - korean-mode@korean-mode-local`인지 확인하세요. 명령이 잘려 보이면 설치된 플러그인의 `hooks/hooks.json` 전체를 [원본](plugins/codex/hooks/hooks.json)과 대조하세요. `SessionStart`는 전체 한국어 지침을, `UserPromptSubmit`은 핵심 리마인드를 `additionalContext`에 담은 JSON만 출력해야 합니다. 파일이나 네트워크에 접근하는 명령이 있으면 승인하지 마세요. 해당 훅 화면에서 `t trust`가 보이면 `t`를 눌러 그 훅만 승인하세요. 두 훅 모두 `Trusted`를 확인한 뒤 새 세션을 여세요. 훅이 바뀌면 다시 검토하세요.

## 끄거나 제거하기

Claude Code에서는 `/output-style`에서 이전 스타일을 선택하고, `/hooks`에서 korean-mode의 `UserPromptSubmit` 훅을 끄거나 플러그인을 비활성화하세요. Codex에서는 `/hooks`에서 `SessionStart`와 `UserPromptSubmit` 훅을 모두 끄고 새 세션을 여세요.

완전히 제거하려면 먼저 위와 같이 끈 뒤 도구를 종료하고 해당 명령만 실행하세요. 같은 마켓플레이스를 다른 플러그인이 사용 중이면 두 번째 줄은 건너뛰세요.

```sh
claude plugin uninstall korean-mode@korean-mode-local
claude plugin marketplace remove korean-mode-local
```

```sh
codex plugin remove korean-mode@korean-mode-local
codex plugin marketplace remove korean-mode-local
```

## 기존 버전에서 이전하기

기존 설치와 ZIP을 보관하세요. Claude Code에서는 기존 스타일을 기본값으로 돌린 뒤 새 플러그인을 설치하고 새 스타일을 선택하세요. Codex에서는 기존 `SessionStart` 훅을 끈 뒤 새 플러그인을 설치하고 `SessionStart`와 `UserPromptSubmit` 훅만 검토해 승인하세요. 되돌릴 때는 새 버전을 끄고 이전 스타일이나 훅을 다시 선택하세요.

## ZIP으로 설치하기

설치용 `korean-mode-0.4.0.zip`을 받은 폴더에서 아래 명령을 실행하세요. 직접 빌드하는 경우에는 저장소 루트에서 `python3 build.py`를 실행한 뒤 `cd dist`로 이동하세요.

```sh
mkdir -p "$HOME/.local/share" &&
unzip korean-mode-0.4.0.zip -d "$HOME/.local/share/korean-mode-0.4.0"
```

[GitHub 설치 명령](#github에서-설치하기)의 첫 줄에서 `siyooonkim/korean-mode`를 `"$HOME/.local/share/korean-mode-0.4.0/korean-mode"`로 바꾸고 나머지는 동일하게 진행하세요. 마켓플레이스가 이 폴더를 참조하므로 플러그인을 사용하는 동안에는 옮기거나 지우지 마세요.

## 설치 요청을 받은 도구가 지킬 사항

먼저 요청을 받은 환경을 확인하세요. Orca 봇이면 [Orca 봇 설정](#orca-봇-설정)만 따르고, Claude Code나 Codex CLI라면 아래 절차를 따르세요. 환경을 구분할 수 없으면 변경 전에 사용자에게 물어보세요.

1. 현재 도구의 기존 설치 여부를 먼저 확인하세요. 이미 설치돼 있다면 켜져 있는지 알려 주세요. 꺼진 플러그인을 임의로 켜거나 기존 버전을 제거하지 마세요. 이전 버전이 있으면 전환 요청을 받을 때까지 기다리세요.
2. 허용된 범위에서 현재 도구의 설치 명령만 실행하세요. 다른 플러그인, 로그인 정보, 프로젝트 설정은 유지하세요. 승인이 필요하면 사용자에게 요청하세요.
3. 목록 조회나 설치에 실패하면 멈추고 실패한 명령과 원인을 알려 주세요. 설치가 끝나면 목록에서 결과를 확인하고 사용자가 직접 할 설정을 알려 주세요. 출력 스타일 선택과 훅 승인은 사용자에게 맡기세요.

## Orca 봇 설정

1. 지금 대화 중인 봇의 공통 지침 파일인 `SOUL.md`를 찾으세요. 다른 봇의 설정은 건드리지 말고, 이 작업을 대신해 CLI 플러그인을 설치하거나 훅을 승인하지 마세요.
2. [rules.txt 원문](https://raw.githubusercontent.com/siyooonkim/korean-mode/main/rules.txt) 전체를 요약하거나 링크로 대체하지 말고 `<!-- korean-mode:start -->`와 `<!-- korean-mode:end -->` 사이에 넣으세요. 기존 블록이 있으면 그 블록만 교체하고 나머지 내용은 보존하세요. 같은 전문이 이미 있으면 중복해서 넣지 마세요.
3. 저장한 파일을 다시 읽어 지침이 원문과 일치하고 한 번만 들어 있는지 확인하세요. 새 채팅과 기존 채팅에서 실제로 적용됐는지도 각각 확인하세요. 파일 저장과 채팅 적용을 구분해 확인한 범위만 알리고, 확인하지 못한 채팅까지 적용됐다고 말하지 마세요.
