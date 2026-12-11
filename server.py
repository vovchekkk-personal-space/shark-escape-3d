import functools
import http.server
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


def make_icon_png(path: str, size: int) -> None:
    w, h = size, size
    scale = size / 128.0
    rows = []
    for y in range(h):
        row = bytearray([0])
        sy = y / scale
        for x in range(w):
            sx = x / scale
            r, g, b, a = 6, 26, 56, 255
            if sy < 36:
                r, g, b = 12, 74, 110
            if 50 <= sx <= 96 and 48 <= sy <= 82 and (sy - 48) >= (sx - 50) * 0.4:
                r, g, b = 100, 116, 139
            if 64 <= sx <= 82 and 24 <= sy <= 52 and (sx - 64) <= (sy - 24) * 0.7:
                r, g, b = 71, 85, 105
            if (sx - 34) ** 2 + (sy - 72) ** 2 <= 12 ** 2:
                r, g, b = 250, 204, 21
            if 18 <= sx <= 48 and 84 <= sy <= 98:
                r, g, b = 56, 189, 248
            if (sx - 98) ** 2 + (sy - 30) ** 2 <= 9 ** 2:
                r, g, b = 34, 211, 238
            row.extend((r, g, b, a))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw, 9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def ensure_icons() -> None:
    make_icon_png(os.path.join(ROOT, "icon.png"), 128)
    make_icon_png(os.path.join(ROOT, "icon-192.png"), 192)
    make_icon_png(os.path.join(ROOT, "icon-512.png"), 512)


def main() -> None:
    ensure_icons()
    handler = functools.partial(NoCacheHandler, directory=ROOT)
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8792), handler)
    print("Shark Escape server listening on http://0.0.0.0:8792/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
