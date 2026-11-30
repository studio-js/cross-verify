#!/usr/bin/env bash
# 🔵 단독 vs 🟣 교차검증 결과를 같은 테스트로 채점해 "차이"를 수치로 보여준다.
# 사용:  bash scripts/compare.sh
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TASK="$DIR/lab/build-task"
cd "$TASK"

run() {  # $1 = 모듈(solo.duration | crossverify.duration), $2 = 라벨
  echo "── $2 ($1) ──"
  DURATION_MODULE="$1" "${PYTHON:-python3.13}" -m pytest test_duration.py -q 2>&1 | tail -3
  echo ""
}

echo "================ 교차검증 차이 채점 ================"
run "solo.duration"        "🔵 Claude 단독 1패스"
run "crossverify.duration" "🟣 Claude + GPT + DeepSeek 교차검증"
echo "통과 수가 높을수록 좋다. 단독본이 놓친 함정(ms·소수·대문자·검증)을 교차검증본이 잡았는지 비교하라."
