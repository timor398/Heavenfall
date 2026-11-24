# Memory map

Europe version (CTR-P-BPJP), Citra core. Each entry: confirmed live, from
code, or guess. Game addresses.

- Emulated memory: the block of 10001000 (hex) bytes in retroarch.exe, from
  +40 (confirmed live after a RetroArch restart, 2026-11-24).
- 00100000 code, 0039A000 read-only data (both equal the game file), 00521000
  data and bss (confirmed live).
- 08000000 heap, at 2C00000 in the emulated memory (confirmed by reading
  message files and pointers there). Its size F22000 is a guess.
- 30000000 linear memory, at 0 (guess, from pointers).
- 083F1062 and 089481A4: "Select save data" on the file menu. The first is
  in the message file; the second may be the text box (guess).

## The game file

- Text: /EU{EN,FR,GE,IT,SP}message/pajama.zlib: 4 bytes of size, zlib, SARC
  archive of MSBT files, UTF-16. 5715 texts in each language, same order.
