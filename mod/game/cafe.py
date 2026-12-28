"""The Café: what its counters count. No speech here. docs/memory-map.md,
"The Café's counters"."""

import system

KIND = system.VERSION.CAFE_SCENE
# The text boxes with a number after a picture, over the shop, the goat and
# her garden -> what the player has that many of (set by 00335760, 00244928)
COUNTERS = {"info_coinT_00": "coins", "info_coinT_01": "flow_balls", "info_coinT_02": "coins",
            "info_goatT_01": "turnips", "info_goatT_02": "silver_turnips", "info_goatT_03": "gold_turnips"}
