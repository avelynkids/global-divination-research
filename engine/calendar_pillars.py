"""Year/month pillars based on explicit solar-term event instants."""
from dataclasses import dataclass
from datetime import timezone

STEMS = ("甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸")
BRANCHES = ("子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥")
JIA_ZI_BASE_YEAR = 1984
JIE_TO_MONTH_BRANCH = {
    "立春": "寅", "驚蟄": "卯", "清明": "辰", "立夏": "巳",
    "芒種": "午", "小暑": "未", "立秋": "申", "白露": "酉",
    "寒露": "戌", "立冬": "亥", "大雪": "子", "小寒": "丑",
}
YIN_MONTH_STEM_BY_YEAR_STEM = {
    "甲": "丙", "己": "丙", "乙": "戊", "庚": "戊",
    "丙": "庚", "辛": "庚", "丁": "壬", "壬": "壬",
    "戊": "甲", "癸": "甲",
}


@dataclass(frozen=True)
class PillarPair:
    year_pillar: str
    month_pillar: str
    year_boundary_term: str
    month_boundary_term: str
    year_boundary_utc: str
    month_boundary_utc: str


def sexagenary_year_pillar(gregorian_year):
    index = (gregorian_year - JIA_ZI_BASE_YEAR) % 60
    return STEMS[index % 10] + BRANCHES[index % 12]


def month_pillar_for_year_stem_and_branch(year_stem, month_branch):
    if year_stem not in STEMS:
        raise ValueError(f"Invalid year stem: {year_stem!r}")
    if month_branch not in BRANCHES:
        raise ValueError(f"Invalid month branch: {month_branch!r}")
    yin_stem = YIN_MONTH_STEM_BY_YEAR_STEM[year_stem]
    offset = (BRANCHES.index(month_branch) - BRANCHES.index("寅")) % 12
    return STEMS[(STEMS.index(yin_stem) + offset) % 10] + month_branch


def year_month_pillars_at(instant_utc, solar_term_events):
    if instant_utc.tzinfo is None:
        raise ValueError("instant_utc must be timezone-aware")
    instant_utc = instant_utc.astimezone(timezone.utc)
    events = list(solar_term_events)
    for event in events:
        if event.instant_utc.tzinfo is None:
            raise ValueError("All solar-term event instants must be timezone-aware")
    preceding = [e for e in events if e.instant_utc.astimezone(timezone.utc) <= instant_utc]
    lichun_events = [e for e in preceding if e.term_name == "立春"]
    jie_events = [e for e in preceding if e.term_name in JIE_TO_MONTH_BRANCH]
    if not lichun_events:
        raise ValueError("Solar-term data does not include the preceding 立春")
    if not jie_events:
        raise ValueError("Solar-term data does not include the preceding month-boundary 節")
    year_event = max(lichun_events, key=lambda e: e.instant_utc)
    month_event = max(jie_events, key=lambda e: e.instant_utc)
    cycle_year = year_event.instant_utc.astimezone(timezone.utc).year
    year_pillar = sexagenary_year_pillar(cycle_year)
    month_branch = JIE_TO_MONTH_BRANCH[month_event.term_name]
    month_pillar = month_pillar_for_year_stem_and_branch(year_pillar[0], month_branch)
    return PillarPair(
        year_pillar, month_pillar, "立春", month_event.term_name,
        year_event.instant_utc.astimezone(timezone.utc).isoformat(),
        month_event.instant_utc.astimezone(timezone.utc).isoformat(),
    )
