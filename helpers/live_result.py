from models.enums import AchievementRateGrades, ClearLamps, TimingTypes
from models import BaseScoreBlock, FinishLivePayload

_RATE_WEIGHT = {
    int(TimingTypes.GOOD): 50.0,
    int(TimingTypes.GREAT): 80.0,
    int(TimingTypes.PERFECT): 100.0,
    int(TimingTypes.PERFECT_STAR): 101.0,
}

_RATE_CAP = 101.0
_GRADE_THRESHOLDS = (
    (100.95, AchievementRateGrades.SSS),
    (100.75, AchievementRateGrades.SSPlus),
    (100.5, AchievementRateGrades.SS),
    (100.25, AchievementRateGrades.SPlus),
    (100.0, AchievementRateGrades.S),
    (98.0, AchievementRateGrades.APlus),
    (95.0, AchievementRateGrades.A),
    (90.0, AchievementRateGrades.B),
    (80.0, AchievementRateGrades.C),
)


def _combo_broken(blocks: list[BaseScoreBlock]) -> bool:
    """Whether the blocks' own running combo ever falls back.

    Direct evidence of a dropped note that doesn't depend on the server agreeing with the
    client about which timings break a combo. Only a strict decrease counts, so a chart that
    reports no combo at all can't fake a break.
    """
    previous = 0
    for block in blocks:
        combo = int(block.combo)
        if combo < previous:
            return True
        previous = combo
    return False


def clear_lamp(is_cleared: bool, base_score_blocks: list[BaseScoreBlock]) -> int:
    """Fail (not cleared) / AllPerfect (no mis. no imperfect) / FullCombo (no misses) / Clear.

    TimingTypes runs worst..best, so both tiers are threshold tests: anything below GOOD
    (MISS / BAD, and None_ for a note that was never judged at all) breaks the combo, and
    anything below PERFECT keeps the run off All Perfect. Asking instead whether a timing
    *is* MISS or BAD let every value the server doesn't enumerate -- None_ above all -- pass
    as combo-safe, which reported a FullCombo on runs that plainly weren't one.
    """
    if not is_cleared:
        return int(ClearLamps.None_)
    blocks = base_score_blocks or []
    timings = [int(b.timing_type) for b in blocks]
    broken = sum(1 for t in timings if t < int(TimingTypes.GOOD))
    imperfect = sum(1 for t in timings if t < int(TimingTypes.PERFECT))
    if broken or _combo_broken(blocks):
        return int(ClearLamps.Clear)
    if imperfect:
        return int(ClearLamps.FullCombo)
    return int(ClearLamps.AllPerfect)


def good_or_worse_count(base_score_blocks: list[BaseScoreBlock]) -> int:
    """Notes judged GOOD or below -- GOOD / BAD / MISS / unjudged.

    This is what LiveUnlockConditionTypes.ExtraGoodCount budgets (see helpers/music_unlock),
    and it only exists here: the live row a finish writes keeps a clear lamp, not a judgement
    breakdown, so nothing downstream can recover it.
    """
    return sum(
        1
        for b in (base_score_blocks or [])
        if int(b.timing_type) <= int(TimingTypes.GOOD)
    )


def non_perfect_star_count(base_score_blocks: list[BaseScoreBlock]) -> int:
    """Notes judged below PERFECT* -- everything except the top judgement. Used for the
    Olivier star-badge (SpRate) loss-count bonus."""
    return sum(
        1
        for b in (base_score_blocks or [])
        if int(b.timing_type) != int(TimingTypes.PERFECT_STAR)
    )


def achievement_rate(base_score_blocks: list[BaseScoreBlock]) -> float:
    blocks = base_score_blocks or []
    total = len(blocks)
    if total == 0:
        return 0.0
    weighted = sum(_RATE_WEIGHT.get(int(b.timing_type), 0.0) for b in blocks)
    return weighted / total


def play_totals(payload: FinishLivePayload) -> tuple[int, bool]:
    """(score, is_cleared), derived from the hash-verified score blocks.

    The client submits score=0, max_combo=0, is_cleared=false and judges=null on
    FinishAndValidate -- it reports only the block lists, so every headline figure is the
    server's to recompute. Score is the sum of every block's score across all four lists;
    a run whose life never reached 0 is a clear.
    """
    lists = (
        payload.base_score_blocks,
        payload.sense_score_blocks,
        payload.star_act_score_blocks,
        payload.multi_live_additional_score_blocks,
    )
    score = sum(int(b.score) for lst in lists for b in (lst or []))
    base = payload.base_score_blocks or []
    is_cleared = bool(base) and int(base[-1].life) > 0
    return score, is_cleared


def rate_grade(rate: float) -> int:
    if rate > _RATE_CAP:
        return int(AchievementRateGrades.None_)
    for threshold, grade in _GRADE_THRESHOLDS:
        if rate >= threshold:
            return int(grade)
    return int(AchievementRateGrades.None_)
