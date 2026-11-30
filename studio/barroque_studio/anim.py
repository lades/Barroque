"""The BUSY Bar animation format (.anim, signature "bicycle1").

Every frame lasts 1/fps, and a frame may carry only the pixels that changed since the
previous one (a mask says which). Reference: lib/anim_file/anim_file_format.h and
scripts/seq2anim.py in the firmware sources.

    Header (34 bytes, little-endian)
      "bicycle1", flags u8, width u8, height u8, colour format u8 (0 = BGR888, 2 = BGRA8888),
      max mask length u16 (bits), max pixel length u16 (bytes), fps u8, 0 u8,
      sections length u32, frames length u32, section count u32, frame count u32
    Section "default": first frame u32, last frame u32, offset of the first frame u32, name + NUL
    Frame: encoding u8 (pixels in the low nibble, mask in the high one), mask length u16 (bits),
      pixel length u16 (bytes), then the mask, then the raw pixels of the present pixels only.

Three kinds of frame are written: full (mask "all white"), identical to the previous one
(mask "all black", 5 bytes), or partial (bitmap mask, most significant bit first, followed
by the pixels that changed). `decode` reads a file back with the same checks as the firmware.
"""

from __future__ import annotations

import struct

from PIL import Image

SIGNATURE = b"bicycle1"
HEADER = "<8sBBBBHHBBIIII"
HEADER_LEN = struct.calcsize(HEADER)  # 34
FRAME = "<BHH"
MASK_BLACK, MASK_WHITE, MASK_BITMAP = 0, 1, 4
PX_RAW = 0
BGR888, BGRA8888 = 0, 2


def pack(img: Image.Image, alpha: bool = False) -> bytes:
    """Pixels in the order the device wants: B, G, R (and A)."""
    if alpha:
        src = img.convert("RGBA").tobytes()
        out = bytearray(len(src))
        out[0::4] = src[2::4]
        out[1::4] = src[1::4]
        out[2::4] = src[0::4]
        out[3::4] = src[3::4]
        return bytes(out)
    src = img.convert("RGB").tobytes()
    out = bytearray(len(src))
    out[0::3] = src[2::3]
    out[1::3] = src[1::3]
    out[2::3] = src[0::3]
    return bytes(out)


def encode(frames: list[Image.Image], fps: int, holds: list[int] | None = None, alpha: bool = False) -> bytes:
    """PIL images of the same size; `holds` is how many ticks each one stays (1 by default).

    `alpha=True` writes BGRA8888, for overlays played on top of something else.
    """
    if not frames:
        raise ValueError("no frame")
    if not 1 <= fps <= 255:
        raise ValueError("fps out of range")
    width, height = frames[0].size
    if width > 255 or height > 255:
        raise ValueError("image too large")
    holds = holds or [1] * len(frames)
    n = width * height
    bpp = 4 if alpha else 3

    shown: list[bytes] = []
    for img, hold in zip(frames, holds):
        if img.size != (width, height):
            raise ValueError("all frames must have the same size")
        data = pack(img, alpha)
        shown.extend([data] * max(0, hold))
    if not shown:
        raise ValueError("nothing to show")

    chunk = bytearray()
    max_mask = 0
    max_px = 0
    prev: bytes | None = None
    for data in shown:
        if prev is None:
            record = struct.pack(FRAME, PX_RAW | (MASK_WHITE << 4), 0, len(data)) + data
            max_px = max(max_px, len(data))
        else:
            changed = [i for i in range(n) if data[bpp * i:bpp * i + bpp] != prev[bpp * i:bpp * i + bpp]]
            if not changed:
                record = struct.pack(FRAME, PX_RAW | (MASK_BLACK << 4), 0, 0)
            elif (n + 7) // 8 + bpp * len(changed) < bpp * n:
                bits = bytearray((n + 7) // 8)
                pixels = bytearray()
                for i in changed:
                    bits[i // 8] |= 0x80 >> (i % 8)
                    pixels += data[bpp * i:bpp * i + bpp]
                record = struct.pack(FRAME, PX_RAW | (MASK_BITMAP << 4), n, len(pixels)) + bytes(bits) + bytes(pixels)
                max_mask = max(max_mask, n)
                max_px = max(max_px, len(pixels))
            else:
                record = struct.pack(FRAME, PX_RAW | (MASK_WHITE << 4), 0, len(data)) + data
                max_px = max(max_px, len(data))
        chunk += record
        prev = data

    name = b"default\x00"
    sections_len = 12 + len(name)
    section = struct.pack("<III", 0, len(shown) - 1, HEADER_LEN + sections_len) + name
    header = struct.pack(HEADER, SIGNATURE, 0, width, height, BGRA8888 if alpha else BGR888, max_mask, max_px, fps, 0,
                         sections_len, len(chunk), 1, len(shown))
    return header + section + bytes(chunk)


def decode(blob: bytes) -> tuple[int, int, int, list[bytes]]:
    """Reads a file back with the firmware's own checks (anim_file_load.c, anim_file_seq.c,
    anim_file_img.c). Returns (width, height, fps, full frames in device byte order)."""
    if len(blob) < HEADER_LEN:
        raise ValueError("Incomplete header")
    sig, flags, w, h, color, max_mask, _max_px, fps, _, sec_len, frames_len, sec_count, count = \
        struct.unpack_from(HEADER, blob)
    if sig != SIGNATURE:
        raise ValueError("Invalid signature")
    if color not in (BGR888, BGRA8888) or flags != 0:
        raise ValueError("Invalid color format / flags")
    if not sec_count or not count:
        raise ValueError("Invalid section / frame count")
    if len(blob) != HEADER_LEN + sec_len + frames_len:
        raise ValueError("Invalid size")
    sections = blob[HEADER_LEN:HEADER_LEN + sec_len]
    if sections[-1] != 0:
        raise ValueError("Invalid Sections chunk termination")
    start, end, offs = struct.unpack_from("<III", sections)
    if sections[12:].split(b"\x00")[0] != b"default" or start != 0 or end != count - 1 or offs != HEADER_LEN + sec_len:
        raise ValueError("Invalid section 0")
    bpp = 4 if color == BGRA8888 else 3
    n = w * h
    pos = offs
    canvas = bytearray(bpp * n)
    out: list[bytes] = []
    for _ in range(count):
        joint, mask_bits, px_len = struct.unpack_from(FRAME, blob, pos)
        pos += 5
        mask_enc, px_enc = joint >> 4, joint & 0xF
        if px_enc != PX_RAW:
            raise ValueError("unexpected pixel encoding")
        if mask_enc in (MASK_BLACK, MASK_WHITE):
            if mask_bits:
                raise ValueError("mask_length != 0 with Fully{Black,White}")
        elif mask_bits > max_mask:
            raise ValueError("frame.mask_length > file.max_mask_length")
        mask = blob[pos:pos + (mask_bits + 7) // 8]
        pos += (mask_bits + 7) // 8
        if px_len > bpp * n:
            raise ValueError("pixel_length larger than raw unencoded pixel data")
        px = blob[pos:pos + px_len]
        pos += px_len
        if mask_enc == MASK_WHITE:
            targets = list(range(n))
        elif mask_enc == MASK_BLACK:
            targets = []
        elif mask_enc == MASK_BITMAP:
            targets = [i for i in range(min(mask_bits, n)) if mask[i // 8] & (0x80 >> (i % 8))]
        else:
            raise ValueError("unexpected mask encoding")
        if len(targets) * bpp != len(px):
            raise ValueError("leftover / overrun pixels after dispersion")
        for k, i in enumerate(targets):
            canvas[bpp * i:bpp * i + bpp] = px[bpp * k:bpp * k + bpp]
        out.append(bytes(canvas))
    if pos != len(blob):
        raise ValueError("trailing data")
    return w, h, fps, out
