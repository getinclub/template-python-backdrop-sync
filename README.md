# The Backdrop That Slid

Two fictional stage snapshots show the same backdrop slide, but the same visible symptom doesn't justify the same diagnosis. The preflight must distinguish the inputs against an independent reference instead of comparing only to each other.

Edit only `diagnose_sync` in `sync_check.py`; preserve normalization, the monitor and tests. Requires Python 3.11+ and the standard library only.

```sh
python monitor.py
python -m unittest discover -v
```

The monitor is informational. Unittest is the local acceptance gate. Open a PR against main with the before/after and regression evidence.

## Exact contract

`diagnose_sync(anchor, tracking_frame, presented_frame, *, tracking_offset, playback_offset, ui_label=None) -> str`

- `anchor`, `tracking_frame`, `presented_frame` and `ui_label` are each an exact built-in int at least zero, or `None` meant as missing. Zero is known. The two mandatory keyword-only offsets are exact built-in signed ints. No coercion, booleans or subclasses.
- The anchor is already in the review timeline's coordinates. Normalize each available source separately by adding its own offset to its local frame: tracking uses `tracking_offset`; presented uses `playback_offset`. A present source must have a nonnegative normalized result, even when either other source or anchor is missing.
- Validate every supplied value and each available normalized result before classification. Invalid values raise `ValueError`; message and precedence are unspecified. Keep the call to the supplied `normalize` function, which does this validation.
- Return `"hold"` if the anchor, tracking frame or presented frame is missing. The UI label is display metadata: validate it, but never use it to fill missing evidence or override a result.
- Otherwise, independently compare both normalized sources against the anchor:

| Tracking differs | Presented differs | Exact return value |
| --- | --- | --- |
| no | no | `aligned_for_check` |
| yes | no | `tracking` |
| no | yes | `playback` |
| yes | yes | `both` |

Labels describe the comparisons for this individual check only, not a cause, latency estimate, or readiness guarantee. The observed backdrop slide is narrative context, not an input. This is an offline fixed-integer-offset exercise; no video decoding, frames from a stage, timestamps, timecode standards, hardware, SDKs, display calibration, mutation or cross-call state.
