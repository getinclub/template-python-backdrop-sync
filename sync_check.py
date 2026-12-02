"""Classify a fictional fixed-offset backdrop sync check."""
from contract import normalize


def diagnose_sync(anchor, tracking_frame, presented_frame, *, tracking_offset, playback_offset, ui_label=None):
    tracking, playback = normalize(anchor, tracking_frame, presented_frame,
                                   tracking_offset, playback_offset, ui_label)
    if anchor is None or tracking is None or playback is None:
        return "hold"
    relative = tracking - playback
    if relative == 0:
        return "aligned_for_check"
    return "tracking" if relative < 0 else "playback"
