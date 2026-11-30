# cross-verify

Claude가 쓴 초안을 GPT 계열과 DeepSeek 계열의 검토 에이전트가 각각 비평하면 Claude가 두 비평을 종합해 최종본을 만드는 Claude Code 스킬입니다.

## 전후 비교

시연 과제는 기간 문자열(`"1h30m"`, `"500ms"`)을 초로 바꾸는 함수 `parse_duration` 입니다(`lab/build-task/`). 같은 테스트 14건으로 두 구현을 채점했습니다.

| 구현 | 통과한 테스트 |
|---|---|
| Claude 단독 초안(`solo/duration.py`) | 14건 가운데 9건 |
| 교차 검증을 거친 구현(`crossverify/duration.py`) | 14건 가운데 14건 |

```
$ bash scripts/compare.sh
================ 교차검증 차이 채점 ================
── 🔵 Claude 단독 1패스 (solo.duration) ──
FAILED test_duration.py::test_bad[-1h] - Failed: DID NOT RAISE <class 'ValueE...
FAILED test_duration.py::test_bad[1h2x] - Failed: DID NOT RAISE <class 'Value...
5 failed, 9 passed in 0.03s

── 🟣 Claude + GPT + DeepSeek 교차검증 (crossverify.duration) ──
..............                                                           [100%]
14 passed in 0.01s
```

단독 초안이 통과하지 못한 5건은 모두 잘못된 입력(`abc`, `30`, `1x`, `-1h`, `1h2x`)에서 오류를 내는지 보는 테스트입니다.

## 하는 일

1. 사전 점검: Agent Teams 설정과 검토 에이전트 2개의 준비 상태 확인
2. 과제 정리와 초안: 명세를 확정하고 Claude가 먼저 초안 구현. 단독 초안은 비교용으로 따로 저장
3. 독립 비평: GPT 검토 에이전트와 DeepSeek 검토 에이전트가 별도의 컨텍스트에서 초안을 비평. 검토 에이전트 정의에서 파일 편집 도구(Write, Edit)를 빼고 `opencode.json` 으로 검토 모델의 파일 수정과 셸 실행을 막음
4. 종합: Claude가 두 비평을 모아 최종본 구현. 두 에이전트가 함께 지적한 것, 한쪽만 지적한 것, 의견이 갈린 것을 구분해 전달
5. 비교: 단독 초안과 최종본을 같은 테스트로 채점해 통과 수의 차이 표시

## 설치

```
git clone https://github.com/studio-js/cross-verify.git ~/.claude/skills/cross-verify
```

한 프로젝트에서만 쓰려면 clone 경로를 그 프로젝트의 `.claude/skills/cross-verify` 로 바꿉니다. `agents/` 의 검토 에이전트 정의 2개는 프로젝트의 `.claude/agents/` 에, `opencode.json` 은 프로젝트 루트에 복사합니다.

## 쓰는 법

Claude Code에서 「교차검증해 줘」, 「GPT랑 딥시크로도 검증해 줘」처럼 요청하면 이 스킬을 씁니다. 비교만 다시 실행하려면 `bash scripts/compare.sh` 를 입력합니다.

## 파일 구성

| 경로 | 내용 |
|---|---|
| `SKILL.md` | 스킬 본문. 사전 점검부터 비교까지의 순서 |
| `agents/opencode-gpt-reviewer.md`, `agents/opencode-deepseek-reviewer.md` | 검토 에이전트 정의. opencode로 각 모델을 실행하고 비평만 반환 |
| `opencode.json` | opencode로 실행하는 검토 모델의 파일 수정과 셸 실행을 막는 설정 |
| `lab/build-task/` | 시연 과제의 명세(`SPEC.md`), 테스트, 단독 초안과 교차 검증본 |
| `scripts/compare.sh` | 두 구현을 같은 테스트로 채점하는 스크립트 |

## 요구 사항

- Claude Code의 Agent Teams(실험 기능). `.claude/settings.json` 에 `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` 이 필요하고 Claude Code 버전에 따라 동작이 다를 수 있음
- 검토 에이전트를 tmux 창으로 나눠 보려면 tmux와 `teammateMode: "tmux"` 설정
- opencode CLI와 GPT, DeepSeek 모델을 호출할 수 있는 계정. 모델 3개를 호출하므로 단독 작업보다 시간과 비용이 더 듦
- 비교 스크립트: Python 3.13과 pytest(`PYTHON` 환경 변수로 다른 Python 지정 가능)

## 만든 배경

여러 모델을 tmux 창에 띄워 함께 쓰는 실험 프로젝트에서 만들었습니다. 한 모델의 초안을 다른 계열의 모델이 검토하면 테스트 통과 수가 달라지는지 확인하는 데 썼습니다.

## 라이선스

MIT License입니다. 전문은 `LICENSE` 에 있습니다.
