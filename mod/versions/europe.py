"""Europe: Rhythm Paradise Megamix (English, French, German, Spanish,
Italian). Addresses: docs/memory-map.md says how sure each one is."""

PRODUCT = "CTR-P-BPJP"
HEAP = 0x2C00000    # where the heap (08000000) starts in the emulated memory
PANE_KINDS = {0x4F8000, 0x4F81AC, 0x4F820C, 0x4F8150}
TEXT_BOX = 0x4F820C
