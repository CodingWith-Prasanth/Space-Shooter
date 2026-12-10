import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

WIDTH, HEIGHT = 600, 300
FRAME_COUNT = 64
FRAME_DURATION_MS = 70
OUTPUT = Path("assets/space-shooter.gif")
TEXT = "HELLO GUYS"

random.seed(23)


def load_font(size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


font = load_font(62)
mask = Image.new("L", (WIDTH, HEIGHT), 0)
mask_draw = ImageDraw.Draw(mask)
bbox = mask_draw.textbbox((0, 0), TEXT, font=font, stroke_width=0)
text_width = bbox[2] - bbox[0]
text_height = bbox[3] - bbox[1]
text_x = (WIDTH - text_width) // 2
text_y = 76 - bbox[1]
mask_draw.text((text_x, text_y), TEXT, font=font, fill=255)

targets = []
for y in range(72, 158, 5):
    for x in range(18, WIDTH - 18, 5):
        if mask.getpixel((x, y)) >= 128:
            targets.append((x, y))

random.shuffle(targets)
target_count = max(1, len(targets))
launch_span = 42
travel_frames = 8
target_starts = [
    int(index * launch_span / target_count)
    for index in range(target_count)
]

stars = [
    (random.randrange(WIDTH), random.randrange(HEIGHT), random.choice((1, 1, 2)))
    for _ in range(110)
]

ship_x = WIDTH // 2
ship_y = HEIGHT - 34
frames = []

for frame_number in range(FRAME_COUNT):
    frame = Image.new("RGBA", (WIDTH, HEIGHT), (4, 7, 20, 255))
    background = ImageDraw.Draw(frame)

    for star_x, star_y, radius in stars:
        y = (star_y + frame_number * (radius + 1)) % HEIGHT
        brightness = 130 + ((star_x + frame_number * 3) % 110)
        background.ellipse(
            (star_x, y, star_x + radius, y + radius),
            fill=(brightness // 2, brightness, 255, 255),
        )

    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)

    for index, (target_x, target_y) in enumerate(targets):
        launch_frame = target_starts[index]
        elapsed = frame_number - launch_frame

        if elapsed >= travel_frames:
            glow_draw.ellipse(
                (target_x - 2, target_y - 2, target_x + 2, target_y + 2),
                fill=(20, 220, 255, 255),
            )
        elif 0 <= elapsed < travel_frames:
            progress = elapsed / travel_frames
            bullet_x = ship_x + (target_x - ship_x) * progress
            bullet_y = ship_y + (target_y - ship_y) * progress
            glow_draw.ellipse(
                (bullet_x - 3, bullet_y - 3, bullet_x + 3, bullet_y + 3),
                fill=(130, 245, 255, 255),
            )

    glow = glow.filter(ImageFilter.GaussianBlur(4))
    frame = Image.alpha_composite(frame, glow)

    sharp = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sharp_draw = ImageDraw.Draw(sharp)

    for index, (target_x, target_y) in enumerate(targets):
        if frame_number - target_starts[index] >= travel_frames:
            sharp_draw.ellipse(
                (target_x - 1, target_y - 1, target_x + 1, target_y + 1),
                fill=(190, 250, 255, 255),
            )

    for index, (target_x, target_y) in enumerate(targets):
        elapsed = frame_number - target_starts[index]
        if 0 <= elapsed < travel_frames:
            progress = elapsed / travel_frames
            bullet_x = ship_x + (target_x - ship_x) * progress
            bullet_y = ship_y + (target_y - ship_y) * progress
            sharp_draw.ellipse(
                (bullet_x - 2, bullet_y - 2, bullet_x + 2, bullet_y + 2),
                fill=(255, 255, 255, 255),
            )

    sharp_draw.polygon(
        [
            (ship_x, ship_y - 19),
            (ship_x - 15, ship_y + 13),
            (ship_x, ship_y + 7),
            (ship_x + 15, ship_y + 13),
        ],
        fill=(30, 190, 255, 255),
    )
    sharp_draw.polygon(
        [(ship_x - 6, ship_y + 9), (ship_x - 11, ship_y + 22), (ship_x, ship_y + 12)],
        fill=(255, 105, 35, 255),
    )
    sharp_draw.polygon(
        [(ship_x + 6, ship_y + 9), (ship_x + 11, ship_y + 22), (ship_x, ship_y + 12)],
        fill=(255, 105, 35, 255),
    )

    if frame_number >= 52:
        subtitle_font = load_font(17)
        subtitle = "WELCOME!"
        sub_bbox = sharp_draw.textbbox((0, 0), subtitle, font=subtitle_font)
        sharp_draw.text(
            ((WIDTH - (sub_bbox[2] - sub_bbox[0])) // 2, 181),
            subtitle,
            font=subtitle_font,
            fill=(110, 205, 255, 255),
        )

    frame = Image.alpha_composite(frame, sharp)
    frames.append(frame.convert("RGB"))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
frames[0].save(
    OUTPUT,
    save_all=True,
    append_images=frames[1:],
    duration=FRAME_DURATION_MS,
    loop=0,
    optimize=True,
)
print(f"Generated {OUTPUT}")
