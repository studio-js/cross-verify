# 객관 채점기 — 단독본/교차검증본을 동일 기준으로 테스트한다.
#   사용: DURATION_MODULE=solo.duration   python3 -m pytest test_duration.py -q
#   (compare.sh 가 solo/ 와 crossverify/ 둘 다 돌려 통과 수를 비교)
import importlib, os, math
import pytest

MOD = os.environ.get("DURATION_MODULE", "solo.duration")
parse_duration = importlib.import_module(MOD).parse_duration

# (입력, 기대 초) — 정상 케이스
OK = [
    ("1h30m", 5400),
    ("2d4h", 187200),
    ("90m", 5400),
    ("1h30m15s", 5415),
    ("500ms", 0.5),       # ms vs m 함정
    ("1.5h", 5400),       # 소수 함정
    ("1H30M", 5400),      # 대소문자 함정
    ("1h 30m", 5400),     # 공백 함정
]
# 잘못된 입력 → ValueError 여야
BAD = ["", "abc", "30", "1x", "-1h", "1h2x"]


@pytest.mark.parametrize("s,expected", OK)
def test_ok(s, expected):
    assert math.isclose(parse_duration(s), expected, rel_tol=1e-9)


@pytest.mark.parametrize("s", BAD)
def test_bad(s):
    with pytest.raises(ValueError):
        parse_duration(s)
