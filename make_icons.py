"""Creates icon-192.png and icon-512.png in this folder. Pure Python, no packages needed."""
import struct, zlib

def png(path, size):
    S = float(size)
    bg = (122, 79, 43)        # brown
    fg = (255, 255, 255)      # white
    rows = bytearray()
    cx, cy, ro, ri = 0.42, 0.42, 0.27, 0.19   # magnifier ring (relative units)
    for y in range(size):
        rows.append(0)                          # PNG filter byte
        yy = (y + 0.5) / S
        for x in range(size):
            xx = (x + 0.5) / S
            # rounded-square mask
            r = 0.2
            dx = max(abs(xx - 0.5) - (0.5 - r), 0)
            dy = max(abs(yy - 0.5) - (0.5 - r), 0)
            inside = dx * dx + dy * dy <= r * r
            col = bg if inside else (255, 255, 255)
            d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
            ring = ri <= d <= ro
            # handle: thick segment from ring edge to bottom-right
            x0, y0, x1, y1 = 0.6, 0.6, 0.82, 0.82
            t = max(0, min(1, ((xx - x0) * (x1 - x0) + (yy - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2)))
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            handle = ((xx - px) ** 2 + (yy - py) ** 2) ** 0.5 <= 0.045
            if inside and (ring or handle):
                col = fg
            rows += bytes(col)
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b"")
    open(path, "wb").write(data)

png("icon-192.png", 192)
png("icon-512.png", 512)
print("icons written")
