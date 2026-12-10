"""
HD-1: a synthetic face video for Chromium's fake camera (no real people). A drawn oval face on a plain background,
written as Y4M (YUV 4:2:0), generated at test time so no video is kept in the repository.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT, FRAMES = 640, 480, 15


def frame(i):
    image = Image.new("RGB", (WIDTH, HEIGHT), (214, 222, 228))
    draw = ImageDraw.Draw(image)
    dx = (i % 5) - 2                                              # a slight sway, like a hand-held phone
    cx, cy = WIDTH // 2 + dx, HEIGHT // 2 + 10
    draw.ellipse((cx - 120, cy - 165, cx + 120, cy + 165), fill=(176, 124, 92))            # face
    draw.ellipse((cx - 130, cy - 185, cx + 130, cy - 60), fill=(40, 30, 28))              # hair
    for ex in (-50, 50):
        draw.ellipse((cx + ex - 24, cy - 40, cx + ex + 24, cy - 14), fill=(245, 240, 235))  # eye white
        draw.ellipse((cx + ex - 10, cy - 36, cx + ex + 10, cy - 16), fill=(45, 30, 25))    # iris
        draw.line((cx + ex - 30, cy - 62, cx + ex + 30, cy - 66), fill=(45, 30, 25), width=7)  # brow
    draw.polygon([(cx, cy - 10), (cx - 18, cy + 45), (cx + 18, cy + 45)], fill=(160, 108, 80))  # nose
    draw.chord((cx - 48, cy + 60, cx + 48, cy + 110), 0, 180, fill=(150, 70, 70))          # mouth
    return image.filter(ImageFilter.GaussianBlur(1.2))


def write(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as out:
        out.write(f"YUV4MPEG2 W{WIDTH} H{HEIGHT} F15:1 Ip A1:1 C420jpeg\n".encode())
        for i in range(FRAMES):
            y, cb, cr = frame(i).convert("YCbCr").split()
            half = (WIDTH // 2, HEIGHT // 2)
            out.write(b"FRAME\n" + y.tobytes() + cb.resize(half).tobytes() + cr.resize(half).tobytes())
    return path
