"""Informational frozen synthetic stage checks."""
from sync_check import diagnose_sync

OFFSETS = {"tracking_offset": -400, "playback_offset": 80}
CASES = (
    ("Matching slide observation A", (100, 499, 20), "tracking"),
    ("Matching slide observation B", (100, 500, 21), "playback"),
    ("Shared displacement", (100, 499, 19), "both"),
    ("Aligned control", (100, 500, 20), "aligned_for_check"),
    ("Missing independent reference", (None, 499, 20), "hold"),
)

if __name__ == "__main__":
    for name, sample, expected in CASES:
        actual = diagnose_sync(*sample, **OFFSETS)
        print(f"{name}: {actual}, expected {expected} | {'MATCH' if actual == expected else 'MISMATCH'}")
