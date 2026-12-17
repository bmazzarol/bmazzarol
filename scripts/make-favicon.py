#!/usr/bin/env python3
"""
make-favicon.py - turn a project icon PNG into a browser ready favicon.ico.

The monorepo icons are drawn at 128x128 in the same house style, but a 128 pixel
image is wasted on a 16 pixel browser tab. This trims and re centres the art,
then writes a multi size ICO with 16, 32 and 48 pixel DIB frames using the
correct ICONDIRENTRY layout.

Pure standard library, no Pillow, so it runs anywhere the docs are built.

Usage:
  ./scripts/make-favicon.py <icon.png> <favicon.ico>
  ./scripts/make-favicon.py <icon.png> <favicon.ico> --sizes 16 32 48 --normalise
"""

import argparse
import struct
import sys
import zlib

CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}


def read_png(path):
    """Return (width, height, rgba bytearray) for an 8 bit non interlaced PNG."""
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG")

    pos = 8
    width = height = bitdepth = colortype = interlace = 0
    palette = b""
    idat = bytearray()
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 8 + length + 4
        if tag == b"IHDR":
            width, height, bitdepth, colortype, _, _, interlace = struct.unpack(
                ">IIBBBBB", body
            )
        elif tag == b"PLTE":
            palette = body
        elif tag == b"IDAT":
            idat.extend(body)
        elif tag == b"IEND":
            break

    if bitdepth != 8 or interlace != 0:
        raise ValueError(f"{path} must be 8 bit and non interlaced")
    if colortype not in CHANNELS:
        raise ValueError(f"{path} has unsupported colour type {colortype}")

    channels = CHANNELS[colortype]
    raw = zlib.decompress(bytes(idat))
    stride = width * channels
    prev = bytearray(stride)
    pixels = bytearray(width * height * 4)

    for y in range(height):
        line = raw[y * (stride + 1): y * (stride + 1) + stride + 1]
        filter_type, scan = line[0], bytearray(line[1:])
        if filter_type == 0:
            pass
        elif filter_type == 1:
            for i in range(stride):
                left = scan[i - channels] if i >= channels else 0
                scan[i] = (scan[i] + left) & 0xFF
        elif filter_type == 2:
            for i in range(stride):
                scan[i] = (scan[i] + prev[i]) & 0xFF
        elif filter_type == 3:
            for i in range(stride):
                left = scan[i - channels] if i >= channels else 0
                scan[i] = (scan[i] + (left + prev[i]) // 2) & 0xFF
        elif filter_type == 4:
            for i in range(stride):
                left = scan[i - channels] if i >= channels else 0
                upleft = prev[i - channels] if i >= channels else 0
                scan[i] = (scan[i] + max(0, min(255, left + prev[i] - upleft))) & 0xFF
        else:
            raise ValueError(f"{path} has unknown filter type {filter_type}")
        prev = scan

        for x in range(width):
            src = x * channels
            if channels == 4:
                r, g, b, a = scan[src:src + 4]
            elif channels == 3:
                r, g, b, a = scan[src:src + 3] + (255,)
            elif channels == 2:
                v = scan[src]
                r, g, b, a = v, v, v, scan[src + 1]
            elif colortype == 3:
                r, g, b = palette[scan[src] * 3:scan[src] * 3 + 3]
                a = 255
            else:
                r = g = b = scan[src]
                a = 255
            dst = (y * width + x) * 4
            pixels[dst:dst + 4] = bytes((r, g, b, a))

    return width, height, pixels


def resample(pixels, width, height, out_w, out_h):
    """Area average from one size to another, averaging in premultiplied space.

    Every source pixel is splatted across the output cells it overlaps, which
    keeps the art centred when the sizes do not divide evenly, such as 128 into
    48, and works in both directions.
    """
    acc = [0.0] * (out_w * out_h * 4)
    for sy in range(height):
        y0, y1 = sy * out_h / height, (sy + 1) * out_h / height
        for sx in range(width):
            x0, x1 = sx * out_w / width, (sx + 1) * out_w / width
            i = (sy * width + sx) * 4
            r, g, b, a = pixels[i], pixels[i + 1], pixels[i + 2], pixels[i + 3]
            if a == 0:
                continue
            for oy in range(int(y0), min(out_h, int(y1) + (1 if y1 > int(y1) else 0))):
                wy = min(y1, oy + 1) - max(y0, oy)
                if wy <= 0:
                    continue
                for ox in range(int(x0), min(out_w, int(x1) + (1 if x1 > int(x1) else 0))):
                    wx = min(x1, ox + 1) - max(x0, ox)
                    if wx <= 0:
                        continue
                    weight = wx * wy * a
                    j = (oy * out_w + ox) * 4
                    acc[j] += r * weight
                    acc[j + 1] += g * weight
                    acc[j + 2] += b * weight
                    acc[j + 3] += weight

    out = bytearray()
    for i in range(0, len(acc), 4):
        alpha = acc[i + 3]
        if alpha <= 0:
            out.extend(b"\x00\x00\x00\x00")
        else:
            out.extend(bytes((
                min(255, round(acc[i] / alpha)),
                min(255, round(acc[i + 1] / alpha)),
                min(255, round(acc[i + 2] / alpha)),
                min(255, round(alpha)),
            )))
    return bytes(out)


def bounding_box(pixels, width, height):
    """Smallest rectangle holding every pixel with any alpha."""
    min_x, min_y, max_x, max_y = width, height, -1, -1
    for i in range(0, len(pixels), 4):
        if pixels[i + 3] > 0:
            x, y = (i // 4) % width, (i // 4) // width
            min_x, max_x = min(min_x, x), max(max_x, x)
            min_y, max_y = min(min_y, y), max(max_y, y)
    if max_x < 0:
        raise ValueError("the icon is completely transparent")
    return min_x, min_y, max_x - min_x + 1, max_y - min_y + 1


def normalise(pixels, width, height, canvas=128, pad=6):
    """Trim the transparent border, scale to fit and re centre on a square canvas.

    The icons were drawn by hand at different times, so the amount of breathing
    room around them varies. This is the same pass normalise-icons.py does, with
    the same canvas and padding, but without Pillow.
    """
    left, top, art_w, art_h = bounding_box(pixels, width, height)
    side = canvas - 2 * pad
    scale = min(side / art_w, side / art_h)
    out_w = max(1, int(round(art_w * scale)))
    out_h = max(1, int(round(art_h * scale)))

    cropped = bytearray()
    for y in range(top, top + art_h):
        for x in range(left, left + art_w):
            i = (y * width + x) * 4
            cropped.extend(pixels[i:i + 4])

    scaled = resample(cropped, art_w, art_h, out_w, out_h)
    canvas_pixels = bytearray(canvas * canvas * 4)
    ox, oy = (canvas - out_w) // 2, (canvas - out_h) // 2
    for y in range(out_h):
        for x in range(out_w):
            src = (y * out_w + x) * 4
            dst = ((oy + y) * canvas + ox + x) * 4
            canvas_pixels[dst:dst + 4] = scaled[src:src + 4]
    return canvas_pixels, canvas, canvas


def dib_frame(size, rgba):
    """A DIB frame: BITMAPINFOHEADER, bottom up BGRA pixels, then the AND mask."""
    header = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    pixels = bytearray()
    for y in range(size - 1, -1, -1):
        for x in range(size):
            r, g, b, a = rgba[(y * size + x) * 4:(y * size + x) * 4 + 4]
            pixels.extend(bytes((b, g, r, a)))
    mask_stride = ((size + 31) // 32) * 4
    mask = bytearray(mask_stride * size)
    for y in range(size):
        for x in range(size):
            if rgba[(y * size + x) * 4 + 3] == 0:
                mask[y * mask_stride + x // 8] |= 1 << (7 - x % 8)
    return header + bytes(pixels) + bytes(mask)


def write_ico(path, frames):
    """frames is a list of (size, rgba) written smallest first."""
    images = [dib_frame(size, rgba) for size, rgba in frames]
    out = bytearray(struct.pack("<HHH", 0, 1, len(images)))
    offset = 6 + 16 * len(images)
    for (size, _), image in zip(frames, images):
        # ICONDIRENTRY: width byte, height byte, colour count byte, reserved byte,
        # planes WORD, bits per pixel WORD, size DWORD, offset DWORD.
        out += struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(image), offset)
        offset += len(image)
    out += b"".join(images)
    with open(path, "wb") as f:
        f.write(bytes(out))
    return len(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="project icon PNG, usually 128x128")
    parser.add_argument("output", help="favicon.ico to write")
    parser.add_argument("--sizes", nargs="+", type=int, default=[16, 32, 48])
    parser.add_argument(
        "--normalise",
        action="store_true",
        help="trim the transparent border and re centre the art on a 128px canvas first",
    )
    args = parser.parse_args()

    width, height, pixels = read_png(args.source)
    if args.normalise:
        pixels, width, height = normalise(pixels, width, height)

    frames = [(size, resample(pixels, width, height, size, size)) for size in args.sizes]
    written = write_ico(args.output, frames)
    print(f"{args.output}: {', '.join(str(s) for s in args.sizes)}px, {written} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
