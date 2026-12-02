"""Validate exact synthetic observation types and normalized frame ranges."""


def normalize(anchor, tracking, presented, tracking_offset, playback_offset, ui_label):
    for value in (anchor, tracking, presented, ui_label):
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError("frame or label must be an exact nonnegative integer or None")
    if type(tracking_offset) is not int or type(playback_offset) is not int:
        raise ValueError("offsets must be exact integers")
    global_tracking = None if tracking is None else tracking + tracking_offset
    global_presented = None if presented is None else presented + playback_offset
    for value in (global_tracking, global_presented):
        if value is not None and value < 0:
            raise ValueError("present frames must have nonnegative normalized results")
    return global_tracking, global_presented
