# korean-mode

AI가 한국어로 쓴 답변을 읽다가 ‘이게 무슨 뜻이지?’ 하고 다시 읽은 적 있나요?

korean-mode은 Claude Code와 Codex가 한국어로 답할 때 질문에 먼저 답하고 실제로 무엇을 했는지 구체적으로 설명하도록 돕는 플러그인입니다. 두 도구에 같은 상세 지침을 적용합니다.

## 답변 예시

**Before**

> 인증 추가가 이번 릴리스의 마지막 퍼즐 조각입니다

**After**

> 인증 기능을 추가하면 이번 릴리스에 필요한 작업이 모두 끝납니다.

**Before**

> "어떤 파일을 고치면 어떤 서비스를 다시 빌드해야 하는지"를 사람이 손으로 적은 표가 정하는데, 서비스가 import하는 공용 파일의 경로가 그 표에 빠져 있는 경우가 있습니다.

**After**

> 공용 파일을 고쳐도 배포 표에서 빠져 있으면, 그걸 쓰는 서비스가 다시 빌드 안 될 수 있습니다.

## 설치하기

### 터미널에서 직접 설치하기

처음 설치한다면 사용하는 도구의 명령만 실행하세요. 이미 설치한 적이 있다면 [기존 설치 확인](INSTALL.ko.md#기존-설치-확인)을 먼저 읽어 주세요.

**Claude Code**

```sh
claude plugin marketplace add siyooonkim/korean-mode
claude plugin install korean-mode@korean-mode-local
claude plugin list --json
```

**Codex CLI**

```sh
codex plugin marketplace add siyooonkim/korean-mode
codex plugin add korean-mode@korean-mode-local
codex plugin list --marketplace korean-mode-local --json
```

마지막 명령으로 나온 목록에서 `korean-mode@korean-mode-local`의 `enabled` 값이 `true`인지 확인하세요.

## 설치 후 설정

설치 후 도구를 다시 열고 다음 설정을 해야 합니다.

- **Claude Code**에서 `/output-style`을 입력하고 `korean-mode:Korean Mode`를 선택하세요. 현재 프로젝트의 출력 스타일이 바뀝니다. 플러그인이 켜져 있으면 `UserPromptSubmit` 훅이 매 프롬프트에 핵심 리마인드를 함께 넣습니다.
- **Codex CLI**에서 `/hooks` → `SessionStart`를 여세요. `Source`가 `Plugin - korean-mode@korean-mode-local`이고 명령이 `printf`로 한국어 지침이 담긴 JSON만 출력하는지 확인하세요. [명령이 잘려 보이면 전체 내용을 확인하세요.](INSTALL.ko.md#직접-활성화하기) `UserPromptSubmit` 훅도 같은 방법으로 확인하세요. 해당 훅만 승인하고 `Trusted`가 표시되면 새 세션을 시작하세요.

이제 평소처럼 질문하세요. 매번 별도 명령을 입력할 필요가 없습니다.

## 작동 원리

두 플러그인에 같은 [한국어 작성 지침](rules.txt)을 담았습니다.

- **Claude Code**는 [출력 스타일](plugins/claude/output-styles/korean-mode.md)을 통해 시스템 프롬프트에 지침을 추가합니다. 프롬프트를 보낼 때마다 [UserPromptSubmit 훅](plugins/claude/hooks/hooks.json)이 핵심 리마인드를 함께 넣습니다.
- **Codex CLI**는 새 세션을 시작할 때 [SessionStart 훅](plugins/codex/hooks/hooks.json)으로 전체 지침을 넣고, 프롬프트를 보낼 때마다 UserPromptSubmit 훅으로 핵심 리마인드를 넣습니다.

핵심 리마인드는 [reminder.txt](reminder.txt)에 10줄 이하로 따로 적어 두었습니다. 긴 대화에서 지침이 희석되지 않도록 매 프롬프트마다 짧게 다시 전달합니다.

`CLAUDE.md`와 `AGENTS.md`는 수정하지 않습니다. 지침이 추가돼 입력 토큰은 늘지만, 교정용으로 모델을 한 번 더 호출하지는 않습니다. 기존 지침과 충돌하면 일부 규칙은 적용되지 않을 수 있습니다.

[끄거나 제거하기](INSTALL.ko.md#끄거나-제거하기) · [기존 버전에서 이전하기](INSTALL.ko.md#기존-버전에서-이전하기) · [ZIP으로 설치하기](INSTALL.ko.md#zip으로-설치하기)
