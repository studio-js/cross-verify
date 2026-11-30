# 🔵 Claude 단독 1패스 — 빠르게 짠 첫 초안.
# 결합/소수/대소문자/ms는 의식했지만, 검증(잔여문자·단위없음)은 대충 넘어갔다.
import re

_UNITS = {"ms": 0.001, "s": 1.0, "m": 60.0, "h": 3600.0, "d": 86400.0}
_TOKEN = re.compile(r"(\d+\.?\d*)\s*(ms|s|m|h|d)", re.IGNORECASE)


def parse_duration(s):
    if not s:
        raise ValueError("빈 입력")
    total = 0.0
    for num, unit in _TOKEN.findall(s.lower()):
        total += float(num) * _UNITS[unit]
    return total
