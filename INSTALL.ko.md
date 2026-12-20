# Natural Korean 로컬 설치

macOS에서 Claude Code 2.1.332와 Codex CLI 0.174.0으로 시험한 0.2.0 시제품입니다. 사용할 도구만 설치하세요. ZIP 안의 숨김 폴더까지 함께 풀어야 합니다. 0.1.0을 설치했다면 아래 절차로 별도 환경에서 새 버전을 시험할 수 있습니다. 기존 설치는 그대로 남습니다.

## 기존 설정과 분리하기

새 터미널에서 ZIP을 내려받은 폴더로 이동한 뒤 아래 명령을 실행하세요. 이 터미널에서만 두 도구의 설정과 플러그인 캐시를 임시 폴더로 분리합니다. 기존 로그인 정보도 복사하지 않습니다. 로그인 없이 설치와 목록 확인까지 할 수 있습니다. 실제 모델에 질문하려면 별도의 인증이나 로컬 모델이 필요할 수 있습니다.

```sh
PILOT="$(mktemp -d)" && unzip natural-korean-0.2.0.zip -d "$PILOT" &&
mkdir -p "$PILOT/home/.codex" "$PILOT/project" &&
cd "$PILOT/project" &&
export HOME="$PILOT/home" CODEX_HOME="$PILOT/home/.codex" CLAUDE_CONFIG_DIR="$PILOT/home/.claude"
echo "$PILOT"
```

오류가 나면 설치를 중단하세요. 이후 명령은 모두 같은 터미널에서 실행하세요. 설치 중에는 압축을 푼 폴더를 옮기거나 지우지 마세요.

## Claude Code

```sh
claude plugin marketplace add "${PILOT:?}/natural-korean"
claude plugin install natural-korean@natural-korean-local
claude plugin list
CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT=0 claude
```

플러그인을 설치해도 문체는 자동으로 바뀌지 않습니다. Claude Code에서 `/output-style`을 열고 `natural-korean:Natural Korean`을 선택하세요. 원래 문체로 돌아가려면 같은 메뉴에서 `default`를 선택하세요. 위 실행 명령은 전체 시스템 프롬프트를 사용합니다. 이때 `keep-coding-instructions: true`가 기존 코딩 지침을 유지합니다. 짧은 시스템 프롬프트에는 해당 지침이 없습니다.

## Codex

```sh
cat "${PILOT:?}/natural-korean/plugins/codex/hooks/hooks.json"
codex plugin marketplace add "$PILOT/natural-korean"
codex plugin add natural-korean@natural-korean-local
codex plugin list --marketplace natural-korean-local --json
codex
```

목록에서 `enabled`가 `true`인지 확인하세요. Codex에서 `/hooks`를 열어 이 플러그인의 `SessionStart` 명령을 검토하세요. `printf`로 상세 지침을 `additionalContext`에 담은 JSON만 출력합니다. 파일이나 네트워크에 접근하는 명령이 없는지 확인한 뒤 해당 훅만 신뢰하고 새 세션을 여세요. 신뢰하기 전에는 지침이 전달되지 않습니다. 훅이 바뀌면 다시 검토하세요.

## 문안만 받는지 확인하기

새 대화에서 “금요일 오후 3시 회의가 취소됐다고 팀에 알릴 문안만 써 줘.”라고 요청하세요. 예를 들어 “금요일 오후 3시 회의가 취소됐습니다.”처럼 바로 보낼 수 있는 문안만 나오면 됩니다. 시간과 취소 여부가 정확해야 하며 머리말, 설명, 대안, 작업 메모가 붙으면 실패입니다.

실험 C의 원문에는 문안만 출력하라는 별도 규칙이 없습니다. 실제 답변이 요청한 형식을 지키는지는 직접 확인해야 합니다.

## 해제하기

각 도구를 종료한 뒤 설치한 터미널에서 설치한 쪽의 명령만 실행하세요. 임시 환경을 벗어난 터미널에서 실행하면 기본 계정의 설치에 영향을 줄 수 있습니다.

```sh
claude plugin uninstall natural-korean@natural-korean-local
claude plugin marketplace remove natural-korean-local
```

```sh
codex plugin remove natural-korean@natural-korean-local
codex plugin marketplace remove natural-korean-local
```

터미널을 닫으면 임시 환경 변수도 사라집니다. 설치할 때 출력한 임시 폴더는 필요한 파일이 없는지 확인한 뒤 Finder에서 삭제하세요.

## 공식 문서와 시험 범위

- [Claude Code 출력 스타일](https://code.claude.com/docs/en/output-styles)과 [로컬 마켓플레이스](https://code.claude.com/docs/en/plugin-marketplaces)
- [Codex 플러그인 구성](https://developers.openai.com/codex/plugins/build)과 [훅 검토 및 실행](https://developers.openai.com/codex/hooks)

Codex 플러그인 문서는 수동 설치한 데스크톱 플러그인의 훅을 지원 범위로 명시합니다. 이 시제품은 위 CLI 버전에서만 실행을 확인했습니다. 데스크톱 앱과 대화형 승인 화면은 시험하지 않았습니다. 자동 시험은 임시 환경에서 명령이 예상한 값과 일치하는지 확인한 후 한 번만 훅 신뢰 검사를 생략했습니다.

로컬 수신기로 위 질문을 담은 요청을 검사했습니다. 스타일을 선택하기 전과 훅을 신뢰하기 전에는 지침이 없었습니다. 적용 후에는 두 CLI 모두 원문 전체(2,819자, UTF-8 6,495바이트)가 한 번씩 들어갔습니다. Codex에서는 `additionalContextLimit`을 따로 지정하지 않았고 기본 제한에서 원문이 잘리지 않았습니다. 실제 모델 응답은 생성하지 않았습니다.
