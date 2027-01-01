"""Single samples out of the game's sound files, as WAV files that ctx.audio
can play. They are made from the player's own game file when first needed.
No speech here. docs/memory-map.md, "Samples in a group file"."""

import array
import os
import struct
import wave

import paths
import system
from verticalblank.systems.n3ds_files import romfs_files

GROUP_FILES, GROUP_DATA = 0x7800, 0x7801        # the parts of a group file (CGRP)
ARCHIVE_LIST, ARCHIVE_DATA = 0x6800, 0x6801     # of a wave archive (CWAR)
WAVE_INFO, WAVE_DATA = 0x7000, 0x7001           # of a sample (CWAV)
DSP_ADPCM = 2       # how the samples are packed
FRAME = 14          # samples in 8 bytes


def u32(data, at):
    return struct.unpack_from("<I", data, at)[0]


def parts(data, at):
    """{kind: where its contents start} of the file that starts there."""
    count = struct.unpack_from("<H", data, at + 16)[0]
    entries = (struct.unpack_from("<HxxII", data, at + 20 + 12 * i) for i in range(count))
    return {kind: at + offset + 8 for kind, offset, size in entries}


def group_file(name):
    """The bytes of sound/group/<name>.bcgrp."""
    wanted = name + ".bcgrp"
    with open(paths.game(), "rb") as game:
        for path, at, size in romfs_files(paths.game()):
            if os.path.basename(path.replace("\\", "/")) == wanted:
                game.seek(at)
                return game.read(size)
    raise LookupError("no %s in the game file" % wanted)


def archive(group, number):
    """Where the sound archive's file with that number starts in the group."""
    inside = parts(group, 0)
    table = inside[GROUP_FILES]
    for i in range(u32(group, table)):
        entry = table + u32(group, table + 8 + 8 * i)
        if u32(group, entry) == number:
            return inside[GROUP_DATA] + u32(group, entry + 8)
    raise LookupError("no file %d in the group" % number)


def decode(data, at):
    """(samples, sample rate) of the one-channel sample that starts there."""
    inside = parts(data, at)
    info = inside[WAVE_INFO]
    if data[info] != DSP_ADPCM:
        raise ValueError("sample packed in way %d, not %d" % (data[info], DSP_ADPCM))
    rate, count = u32(data, info + 4), u32(data, info + 12)
    channel = info + 20 + u32(data, info + 28)
    packed = inside[WAVE_DATA] + u32(data, channel + 4)
    settings = channel + u32(data, channel + 12)
    factors = struct.unpack_from("<16h", data, settings)
    before, earlier = struct.unpack_from("<hh", data, settings + 34)
    samples = array.array("h")
    for frame in range(packed, packed + 8 * -(-count // FRAME), 8):
        scale, pair = 1 << (data[frame] & 15), 2 * (data[frame] >> 4)
        for i in range(FRAME):
            byte = data[frame + 1 + i // 2]
            step = byte & 15 if i % 2 else byte >> 4
            step -= 16 * (step > 7)
            value = (step * scale * 2048 + 1024 + factors[pair] * before + factors[pair + 1] * earlier) >> 11
            before, earlier = max(-32768, min(32767, value)), before
            samples.append(before)
    return samples[:count], rate


def wav_files(group_name, number, samples):
    """{sample: its WAV file}, each made when it isn't there yet. number: the
    wave archive's file in the group."""
    folder = os.path.join(paths.GAME_SOUNDS, system.VERSION.PRODUCT)
    found = {s: os.path.join(folder, "%s %d.wav" % (group_name, s)) for s in samples}
    missing = [s for s in samples if not os.path.exists(found[s])]
    if missing:
        os.makedirs(folder, exist_ok=True)
        group = group_file(group_name)
        start = archive(group, number)
        inside = parts(group, start)
        table = inside[ARCHIVE_LIST]
        for s in missing:
            write(found[s], *decode(group, inside[ARCHIVE_DATA] + u32(group, table + 4 + 12 * s + 4)))
    return found


def write(path, samples, rate):
    """Under another name first, so that a half-written file is never used."""
    with wave.open(path + ".new", "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(samples.tobytes())
    os.replace(path + ".new", path)
