"""Corgi Astronaut Slurping Ramen in Zero Gravity - Make.fun Bounty Entry"""

import math
import os
import struct
import zlib

W, H = 1024, 1024
buf = bytearray(W * H * 3)

# Palette
C_SPACE = (14, 18, 35)
C_EARTH_OCEAN = (35, 100, 195)
C_EARTH_CLOUD = (230, 245, 250)
C_EARTH_RIM = (110, 210, 255)
C_WALL = (210, 215, 222)
C_WALL_SHADOW = (165, 172, 182)
C_RIVET = (120, 128, 140)
C_WINDOW_RIM = (85, 95, 110)
C_CORGI_ORANGE = (245, 130, 40)
C_CORGI_DARK = (195, 90, 20)
C_CORGI_WHITE = (250, 248, 242)
C_CORGI_PINK = (255, 180, 195)
C_SUIT_WHITE = (240, 242, 248)
C_SUIT_ORANGE = (235, 80, 40)
C_SUIT_GRAY = (140, 150, 165)
C_VISOR = (190, 230, 250)
C_RAMEN_RED = (230, 45, 45)
C_RAMEN_CREAM = (255, 245, 210)
C_NOODLE = (245, 190, 75)
C_BROTH = (235, 150, 45)
C_CHOPSTICK = (190, 135, 75)
C_NARUTO_PINK = (235, 85, 125)
C_EGG_YOLK = (245, 210, 90)
C_SCALLION = (75, 175, 85)
C_INK = (32, 26, 24)

def set_pixel(x, y, r, g, b):
    if 0 <= x < W and 0 <= y < H:
        idx = (y * W + x) * 3
        buf[idx]     = max(0, min(255, r))
        buf[idx + 1] = max(0, min(255, g))
        buf[idx + 2] = max(0, min(255, b))

def draw_rect(x0, y0, x1, y1, color):
    x0, x1 = max(0, min(W, int(x0))), max(0, min(W, int(x1)))
    y0, y1 = max(0, min(H, int(y0))), max(0, min(H, int(y1)))
    r, g, b = color
    for y in range(y0, y1):
        row_start = (y * W + x0) * 3
        length = (x1 - x0) * 3
        buf[row_start : row_start + length] = bytes(color) * (x1 - x0)

def draw_circle(cx, cy, radius, color):
    r2 = radius * radius
    x_min = max(0, int(cx - radius))
    x_max = max(0, min(W, int(cx + radius + 1)))
    y_min = max(0, int(cy - radius))
    y_max = max(0, min(H, int(cy + radius + 1)))
    r, g, b = color
    for y in range(y_min, y_max):
        dy = y - cy
        dy2 = dy * dy
        row_idx = y * W
        for x in range(x_min, x_max):
            dx = x - cx
            if dx * dx + dy2 <= r2:
                idx = (row_idx + x) * 3
                buf[idx] = r
                buf[idx+1] = g
                buf[idx+2] = b

def draw_ellipse(cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    x_min = max(0, int(cx - rx))
    x_max = max(0, min(W, int(cx + rx + 1)))
    y_min = max(0, int(cy - ry))
    y_max = max(0, min(H, int(cy + ry + 1)))
    rx2, ry2 = rx * rx, ry * ry
    r, g, b = color
    for y in range(y_min, y_max):
        dy = y - cy
        dy2 = dy * dy
        row_idx = y * W
        for x in range(x_min, x_max):
            dx = x - cx
            if (dx * dx * ry2 + dy2 * rx2) <= (rx2 * ry2):
                idx = (row_idx + x) * 3
                buf[idx] = r
                buf[idx+1] = g
                buf[idx+2] = b

def draw_thick_line(x0, y0, x1, y1, thickness, color):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) * 2
    if steps == 0:
        steps = 1
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        draw_circle(x, y, thickness / 2, color)

def ink_circle(cx, cy, radius, color):
    draw_circle(cx, cy, radius + 3, C_INK)
    draw_circle(cx, cy, radius, color)

def ink_ellipse(cx, cy, rx, ry, color):
    draw_ellipse(cx, cy, rx + 3, ry + 3, C_INK)
    draw_ellipse(cx, cy, rx, ry, color)

# 1. Background Deep Space
draw_rect(0, 0, W, H, C_SPACE)

# Stars
import random
random.seed(42)
for _ in range(120):
    sx = random.randint(10, W - 10)
    sy = random.randint(10, H - 10)
    sr = random.choice([1, 1, 2, 2, 3])
    brightness = random.randint(180, 255)
    draw_circle(sx, sy, sr, (brightness, brightness, brightness))

# 2. Viewport Window Circle (cx=512, cy=380, r=280)
VW_CX, VW_CY, VW_R = 512, 380, 280

# Earth inside viewport
draw_circle(VW_CX, VW_CY, VW_R, C_EARTH_OCEAN)
# Earth continent blobs / clouds
for _ in range(15):
    ex = VW_CX + random.randint(-220, 220)
    ey = VW_CY + random.randint(50, 250)
    er = random.randint(30, 90)
    draw_circle(ex, ey, er, C_EARTH_CLOUD)

# Earth Atmosphere Rim
for y in range(VW_CY + 120, VW_CY + VW_R + 10):
    for x in range(VW_CX - VW_R, VW_CX + VW_R):
        dx, dy = x - VW_CX, y - VW_CY
        if dx*dx + dy*dy <= VW_R*VW_R and dy > 100:
            set_pixel(x, y, C_EARTH_RIM[0], C_EARTH_RIM[1], C_EARTH_RIM[2])

# Viewport Glass Shading / Gleam
for y in range(VW_CY - VW_R, VW_CY + VW_R):
    for x in range(VW_CX - VW_R, VW_CX + VW_R):
        dx, dy = x - VW_CX, y - VW_CY
        if dx*dx + dy*dy <= VW_R*VW_R:
            # Diagonal light sweep
            if -80 < (dx - dy) < -20 and dy < -50:
                r, g, b = buf[(y*W + x)*3:(y*W + x)*3+3]
                set_pixel(x, y, min(255, r+50), min(255, g+50), min(255, b+60))

# 3. Spaceship Cabin Walls & Panels
draw_rect(0, 0, W, 100, C_WALL)
draw_rect(0, 0, 100, H, C_WALL)
draw_rect(W-100, 0, W, H, C_WALL)
draw_rect(0, H-120, W, H, C_WALL)

# Panel shadow lines & rivets
draw_thick_line(100, 100, W-100, 100, 4, C_WALL_SHADOW)
draw_thick_line(100, H-120, W-100, H-120, 4, C_WALL_SHADOW)
draw_thick_line(100, 100, 100, H-120, 4, C_WALL_SHADOW)
draw_thick_line(W-100, 100, W-100, H-120, 4, C_WALL_SHADOW)

for rx_pos in [150, 512, 874]:
    draw_circle(rx_pos, 50, 6, C_RIVET)
    draw_circle(rx_pos, H - 60, 6, C_RIVET)

# Viewport Heavy Steel Bezel Rim (Outer)
ink_circle(VW_CX, VW_CY, VW_R + 25, C_WINDOW_RIM)
ink_circle(VW_CX, VW_CY, VW_R, C_SPACE) # clear inner

# Re-draw earth inside clean viewport radius
draw_circle(VW_CX, VW_CY, VW_R - 5, C_EARTH_OCEAN)
for _ in range(12):
    ex = VW_CX + random.randint(-200, 200)
    ey = VW_CY + random.randint(60, 230)
    er = random.randint(25, 75)
    draw_circle(ex, ey, er, C_EARTH_CLOUD)

# 4. Hero Corgi Astronaut (Floating at joyful tilt around cx=460, cy=500)
# Spacesuit Body (Chunky white & orange)
ink_ellipse(460, 520, 130, 150, C_SUIT_WHITE)
draw_ellipse(460, 530, 100, 120, C_SUIT_ORANGE)
draw_ellipse(460, 510, 80, 95, C_SUIT_WHITE) # chest plate

# Suit collar ring
ink_ellipse(460, 410, 85, 35, C_SUIT_GRAY)

# Corgi Head & Ears
CORGI_HX, CORGI_HY = 450, 340
# Big Perky Ears
ink_ellipse(CORGI_HX - 65, CORGI_HY - 85, 30, 60, C_CORGI_DARK)
draw_ellipse(CORGI_HX - 65, CORGI_HY - 85, 16, 42, C_CORGI_PINK)

ink_ellipse(CORGI_HX + 65, CORGI_HY - 85, 30, 60, C_CORGI_DARK)
draw_ellipse(CORGI_HX + 65, CORGI_HY - 85, 16, 42, C_CORGI_PINK)

# Head Base (Orange & White blaze)
ink_ellipse(CORGI_HX, CORGI_HY, 85, 75, C_CORGI_ORANGE)
draw_ellipse(CORGI_HX, CORGI_HY + 10, 55, 50, C_CORGI_WHITE) # white face mask

# Cheerful Eyes (Sparkling & Expressive)
draw_circle(CORGI_HX - 30, CORGI_HY - 5, 12, C_INK)
draw_circle(CORGI_HX + 30, CORGI_HY - 5, 12, C_INK)
draw_circle(CORGI_HX - 27, CORGI_HY - 8, 4, (255, 255, 255)) # catchlight
draw_circle(CORGI_HX + 33, CORGI_HY - 8, 4, (255, 255, 255))

# Snout & Happy Grinning Mouth
draw_ellipse(CORGI_HX, CORGI_HY + 25, 24, 18, C_CORGI_WHITE)
draw_circle(CORGI_HX, CORGI_HY + 20, 7, C_INK) # nose
# Open panting grin
draw_ellipse(CORGI_HX, CORGI_HY + 42, 18, 12, C_INK)
draw_ellipse(CORGI_HX, CORGI_HY + 45, 10, 7, C_CORGI_PINK) # tongue

# Retracted Bubble Helmet Glass Rim around head
ink_circle(CORGI_HX, CORGI_HY, 110, C_VISOR)
draw_circle(CORGI_HX, CORGI_HY, 98, (0, 0, 0)) # hollow back so head shows

# Re-draw head inside helmet correctly so it pops
ink_ellipse(CORGI_HX - 65, CORGI_HY - 85, 30, 60, C_CORGI_DARK)
draw_ellipse(CORGI_HX - 65, CORGI_HY - 85, 16, 42, C_CORGI_PINK)
ink_ellipse(CORGI_HX + 65, CORGI_HY - 85, 30, 60, C_CORGI_DARK)
draw_ellipse(CORGI_HX + 65, CORGI_HY - 85, 16, 42, C_CORGI_PINK)
ink_ellipse(CORGI_HX, CORGI_HY, 85, 75, C_CORGI_ORANGE)
draw_ellipse(CORGI_HX, CORGI_HY + 10, 55, 50, C_CORGI_WHITE)
draw_circle(CORGI_HX - 30, CORGI_HY - 5, 12, C_INK)
draw_circle(CORGI_HX + 30, CORGI_HY - 5, 12, C_INK)
draw_circle(CORGI_HX - 27, CORGI_HY - 8, 4, (255, 255, 255))
draw_circle(CORGI_HX + 33, CORGI_HY - 8, 4, (255, 255, 255))
draw_ellipse(CORGI_HX, CORGI_HY + 25, 24, 18, C_CORGI_WHITE)
draw_circle(CORGI_HX, CORGI_HY + 20, 7, C_INK)
draw_ellipse(CORGI_HX, CORGI_HY + 42, 18, 12, C_INK)
draw_ellipse(CORGI_HX, CORGI_HY + 45, 10, 7, C_CORGI_PINK)

# 5. Zero-Gravity Ramen Gag (Cup at cx=620, cy=540)
RAMEN_X, RAMEN_Y = 620, 540
ink_ellipse(RAMEN_X, RAMEN_Y, 65, 75, C_RAMEN_RED)
draw_ellipse(RAMEN_X, RAMEN_Y - 5, 60, 68, C_RAMEN_CREAM) # ramen broth surface
# Branding stripe on cup
draw_thick_line(RAMEN_X - 50, RAMEN_Y + 10, RAMEN_X + 50, RAMEN_Y + 25, 14, (255, 255, 255))

# Floating Golden Wavy Noodles spilling out towards corgi
for nx, ny in [(560, 490), (530, 470), (500, 450), (470, 440)]:
    draw_thick_line(nx, ny, nx+30, ny+20, 10, C_NOODLE)

# Main slurpable noodle ribbon lifted by chopsticks
draw_thick_line(460, 430, 530, 480, 12, C_NOODLE)
draw_thick_line(530, 480, 600, 520, 12, C_NOODLE)

# Chopsticks held in paws
draw_thick_line(410, 410, 540, 500, 8, C_CHOPSTICK)
draw_thick_line(430, 400, 560, 510, 8, C_CHOPSTICK)

# Floating zero-G garnishes & broth droplets
# Cute pink Narutomaki fish cake with swirl
ink_circle(700, 460, 22, C_CORGI_WHITE)
draw_circle(700, 460, 12, C_NARUTO_PINK)

# Soft-boiled egg half
ink_circle(650, 630, 24, C_CORGI_WHITE)
draw_circle(650, 630, 12, C_EGG_YOLK)

# Scallion rings & broth droplets
for sx, sy in [(580, 610), (710, 540), (510, 570), (670, 420)]:
    draw_circle(sx, sy, 8, C_SCALLION)
    draw_circle(sx+15, sy-20, 6, C_BROTH)
    draw_circle(sx-25, sy+15, 5, C_BROTH)

# Encode PNG
def write_png(filename, width, height, rgb_data):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0) # filter type 0
        raw.extend(rgb_data[y * stride : (y + 1) * stride])
    
    compressed = zlib.compress(raw, 9)
    
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")
    
    os.makedirs(os.path.dirname(filename) or ".", exist_ok=True)
    with open(filename, "wb") as f:
        f.write(png)

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
try:
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), W, H, buf)
except OSError:
    fallback_dir = os.path.dirname(os.path.abspath(__file__))
    write_png(os.path.join(fallback_dir, "entry.png"), W, H, buf)
