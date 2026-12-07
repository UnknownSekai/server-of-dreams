_BASE = ("score", "life", "note_id", "timing_type", "combo")
_SENSE = ("score", "life", "time_event_second", "sense_id", "combo")
_STAR_ACT = ("score", "life", "time_event_second", "combo")
_MULTI = ("score", "life", "time_event_second", "combo")


def _chain_ok(blocks, fields: tuple) -> bool:
    running = 0
    for block in blocks or []:
        running += sum(int(getattr(block, f)) for f in fields)
        if int(block.hash) != running:
            return False
    return True


def verify_score_blocks(payload) -> bool:
    """True if every score-block hash chain in the FinishLive payload is self-consistent."""
    return (
        _chain_ok(payload.base_score_blocks, _BASE)
        and _chain_ok(payload.sense_score_blocks, _SENSE)
        and _chain_ok(payload.star_act_score_blocks, _STAR_ACT)
        and _chain_ok(payload.multi_live_additional_score_blocks, _MULTI)
    )
