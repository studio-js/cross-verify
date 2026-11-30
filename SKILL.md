---
name: cross-verify
description: >-
  빌드/설계 과제를 Claude(팀 리드)·GPT·DeepSeek 3개 모델로 교차검증한다. Claude가 초안을 만들고
  GPT·DeepSeek 팀메이트가 독립적으로 비평하면, Claude가 그 지적을 종합해 더 견고한 최종본을 만든다.
  Agent Teams로 팀메이트를 tmux 페인에 띄워 진행 과정을 보면서 한다. 사용자가 "교차검증", "cross-verify",
  "GPT랑 딥시크로도 검증", "다른 모델로도 만들어/검토" 를 요청할 때 사용.
---

# cross-verify — 3모델 교차검증 빌드 (팀 리드 = 너, Claude)

너는 **팀 리드**다. 같은 과제를 GPT·DeepSeek 리뷰어와 교차검증해, 단일 모델이 놓치는 엣지케이스·버그를 잡는다.

**원칙**: 계보가 다른 모델(Anthropic·OpenAI·DeepSeek)은 *서로 다른 사각지대*를 가진다. 독립 비평을 종합하면 단독보다 견고해진다. (PDF 파이프라인의 "메인은 분배·종합" 원칙과 같음.)

## 0. 사전 점검
- **Agent Teams(실험기능) 켜짐?** `.claude/settings.json`에 `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`. 팀메이트를 tmux 페인으로 보려면 `teammateMode: "tmux"` + tmux 세션 안에서 `claude` 실행. 안 켜져 있으면 사용자에게 안내(또는 `scripts/`의 수동 방식으로 폴백).
- 팀메이트 둘: `opencode-gpt-reviewer`(GPT), `opencode-deepseek-reviewer`(DeepSeek). 둘 다 opencode로 실행하고 **분석만** 한다.

## 1. 과제 정리 + 초안 (🔵 리드)
명세(예: `lab/build-task/SPEC.md`)를 확정하고, **네가 먼저 초안 구현**을 작성한다. (단독 비교용으로 `solo/`에 저장해 두면 차이를 보여주기 좋다.)

## 2. 팀메이트 스폰 → 독립 비평 (🟢 GPT, 🟣 DeepSeek 병렬)
두 리뷰어를 팀메이트로 스폰해 **명세 + 네 초안**을 주고 "놓친 엣지케이스·버그·반례"를 비평하게 한다.
- **v2.1.178 이전(예: 2.1.81)**: `TeamCreate(team_name:"cross-verify", ...)` → 리뷰어별 `TaskCreate(...)` → 팀메이트 스폰.
- **v2.1.178+**: `Agent` 도구로 팀메이트 스폰(팀 자동 생성), `SendMessage`로 통신.
- 각 팀메이트는 별도 컨텍스트·별도 페인에서 opencode(GPT/DeepSeek)를 돌려 비평을 반환한다.

## 3. 종합 (🔵 리드)
두 비평 + 네 판단을 종합해 초안을 고친 **최종본**을 만든다. 보고에 **합의 / 한쪽만 지적 / 불일치**를 구분해 적는다. (예: GPT는 소수 처리, DeepSeek는 ms 우선순위, 둘 다 입력검증 지적 → 모두 반영.)

## 4. 차이를 결과물로 (★사용자 요구)
단독 초안과 종합본을 **같은 테스트로 채점**해 통과율 차이를 보여준다:
```bash
bash scripts/compare.sh    # 🔵 단독 vs 🟣 교차검증, 통과 수 비교
```
"단독 N/M 통과 → 교차검증 M/M 통과"처럼 *수치로* 차이를 제시한다.

## 주의
- 리뷰어 opencode는 분석 전용(프로젝트 `opencode.json`이 edit/bash deny). 
- Agent Teams는 실험기능 → 버전별 동작 차이 가능. 안 되면 `scripts/`의 수동 tmux 방식(원리 학습용)으로.
- LLM은 비결정적 → 매번 같은 결과는 아니다. **객관 채점(pytest)** 으로 차이를 확정한다.
