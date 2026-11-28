"""Title card, end card, and the English subtitle strip for each shot."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import config


def _font(size: int, ethiopic: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    windows = Path(r"C:\Windows\Fonts")
    names = ["nyala.ttf", "ebrima.ttf", "segoeui.ttf"] if ethiopic else ["segoeuib.ttf", "arialbd.ttf", "arial.ttf"]
    for name in names:
        path = windows / name
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def _wrap(text: str, limit: int = 42) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if len(trial) <= limit:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines[:3]


def _background(width: int, height: int) -> Image.Image:
    image = Image.new("RGB", (width, height))
    pixels = image.load()
    for y in range(height):
        mix = y / max(height - 1, 1)
        red = int(48 + 70 * (1 - mix))
        green = int(62 + 40 * (1 - mix))
        blue = int(36 + 10 * mix)
        for x in range(width):
            pixels[x, y] = (red, green, blue)
    return image


def _draw_centered(draw: ImageDraw.ImageDraw, lines: list[tuple[str, ImageFont.ImageFont, tuple]], width: int, top: int) -> None:
    y = top
    for text, font, fill in lines:
        box = draw.textbbox((0, 0), text, font=font)
        draw.text(((width - (box[2] - box[0])) / 2, y), text, font=font, fill=fill)
        y += (box[3] - box[1]) + 18


def make_title_card(board: dict) -> Path:
    path = config.CARDS / "title.png"
    image = _background(config.WIDTH, config.HEIGHT)
    draw = ImageDraw.Draw(image)
    _draw_centered(
        draw,
        [
            (board.get("title_amharic", ""), _font(64, ethiopic=True), (255, 236, 190)),
            (board["title"], _font(42), (255, 248, 230)),
        ],
        config.WIDTH,
        280,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return path


def make_end_card(board: dict) -> Path:
    path = config.CARDS / "end.png"
    image = _background(config.WIDTH, config.HEIGHT)
    draw = ImageDraw.Draw(image)
    _draw_centered(
        draw,
        [
            (board.get("end_card_text", "This film was made with AI"), _font(48), (255, 248, 230)),
            (board.get("end_card_text_amharic", ""), _font(36, ethiopic=True), (255, 228, 180)),
            (board["title"], _font(28), (220, 210, 190)),
        ],
        config.WIDTH,
        280,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return path


def make_subtitle(text: str, shot_id: int) -> Path:
    path = config.CARDS / f"sub_{shot_id:02d}.png"
    image = Image.new("RGBA", (config.WIDTH, 150), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    font = _font(32)
    lines = _wrap(text)
    line_height = 40
    block = line_height * len(lines)
    top = (150 - block) // 2
    draw.rounded_rectangle((80, 8, config.WIDTH - 80, 142), radius=18, fill=(0, 0, 0, 150))
    for index, line in enumerate(lines):
        box = draw.textbbox((0, 0), line, font=font)
        x = (config.WIDTH - (box[2] - box[0])) / 2
        draw.text((x, top + index * line_height), line, font=font, fill=(255, 255, 255, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return path
