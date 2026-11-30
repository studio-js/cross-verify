# 🟣 교차검증 종합본 — Claude 초안 + GPT·DeepSeek 비평 반영.
#  합의(둘 다): 입력 전체가 유효 토큰으로 소비됐는지 미검증 → fullmatch/잔여검사 필요.
#            → abc·30·1x·1h2x 가 에러 대신 잘못된 값(0.0/일부합) 반환하던 버그.
#  GPT 추가: 공백만 있는 문자열이 truthy 라 통과 / 쉼표·플러스 등 임의 구분자 묵인.
#  초안에서 이미 맞춘 것: ms vs m 우선순위, 소수, 대소문자.
#  스펙: 음수 거부.
import re

_UNITS = {"ms": 0.001, "s": 1.0, "m": 60.0, "h": 3600.0, "d": 86400.0}
# ms를 m보다 먼저 — "500ms"가 "500m"로 오인되지 않게. 소수 허용.
_TOKEN = re.compile(r"([0-9]*\.?[0-9]+)\s*(ms|s|m|h|d)", re.IGNORECASE)


def parse_duration(s):
    if not isinstance(s, str) or not s.strip():   # GPT: 공백-only도 거부
        raise ValueError(f"빈 입력: {s!r}")
    text = s.strip().lower()
    if text.startswith("-"):                       # 스펙: 음수 거부
        raise ValueError(f"음수 불가: {s!r}")

    total, pos, matched = 0.0, 0, False
    for m in _TOKEN.finditer(text):
        if text[pos:m.start()].strip():            # GPT: 토큰 사이 비-공백 구분자 거부
            raise ValueError(f"파싱 불가: {s!r}")
        total += float(m.group(1)) * _UNITS[m.group(2)]
        pos, matched = m.end(), True
    if not matched or text[pos:].strip():          # 합의: 단위 없음/잔여 문자 거부
        raise ValueError(f"파싱 불가: {s!r}")
    return total
