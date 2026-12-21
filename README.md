# korean-mode

Claude Code와 Codex CLI가 한국어로 답할 때 어색한 번역투와 불필요한 비유, 반복을 줄여 주는 플러그인입니다.

## 답변 예시

질문

검색창에 ‘서울’까지 입력했는데 왜 ‘서’로 검색한 결과가 나와?

Before

검색 요청 순서와 응답 수신 순서의 불일치로 인해 ‘서울’에 대한 검색 결과가 ‘서’에 대한 검색 결과로 대체되는 현상이 발생했습니다.

After

‘서울’ 검색 결과가 먼저 도착했습니다. 그 뒤에 ‘서’ 검색 결과가 도착하면서 화면이 다시 바뀌었습니다.

## 설치하기

아래 두 방법 중 하나를 선택하세요.

### AI에게 설치 요청하기

Claude Code 또는 Codex CLI에서 이렇게 요청하세요. GitHub에 접근하거나 명령을 실행할 때 승인이 필요할 수 있습니다.

```text
https://github.com/siyooonkim/korean-mode/blob/main/INSTALL.ko.md
이 안내에 따라 지금 쓰는 도구에만 korean-mode를 설치해 줘.
기존 설정은 유지하고, 설치 결과와 내가 직접 할 일을 알려 줘.
```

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

두 방법 모두 설치 후 도구를 다시 열고 다음 설정을 직접 해야 합니다.

- **Claude Code**에서 `/output-style`을 입력하고 `korean-mode:Korean Mode`를 선택하세요. 현재 프로젝트의 출력 스타일이 바뀝니다.
- **Codex CLI**에서 `/hooks` → `SessionStart`를 여세요. `Source`가 `Plugin - korean-mode@korean-mode-local`이고 명령이 `printf`로 한국어 지침이 담긴 JSON만 출력하는지 확인하세요. [명령이 잘려 보이면 전체 내용을 확인하세요.](INSTALL.ko.md#직접-활성화하기) 해당 훅만 승인하고 `Trusted`가 표시되면 새 세션을 시작하세요.

이제 평소처럼 질문하세요. 매번 별도 명령을 입력할 필요가 없습니다.

## 작동 원리

두 플러그인에 같은 [한국어 작성 지침](rules.txt)을 담았습니다. 위 예시에서는 ‘응답 수신 순서의 불일치’라는 표현을 풀어 어떤 검색 결과가 먼저 도착했는지 설명했습니다.

- **Claude Code**는 [출력 스타일](plugins/claude/output-styles/korean-mode.md)을 통해 시스템 프롬프트에 지침을 추가합니다.
- **Codex CLI**는 새 세션을 시작할 때 [SessionStart 훅](plugins/codex/hooks/hooks.json)을 실행합니다. 이 명령이 출력한 지침을 `additionalContext`에 담아 모델에 전달합니다.

`CLAUDE.md`와 `AGENTS.md`는 수정하지 않습니다. 지침이 추가돼 입력 토큰은 늘지만, 교정용으로 모델을 한 번 더 호출하지는 않습니다. 기존 지침과 충돌하면 일부 규칙은 적용되지 않을 수 있습니다.

[끄거나 제거하기](INSTALL.ko.md#끄거나-제거하기) · [기존 버전에서 이전하기](INSTALL.ko.md#기존-버전에서-이전하기) · [ZIP으로 설치하기](INSTALL.ko.md#zip으로-설치하기)
