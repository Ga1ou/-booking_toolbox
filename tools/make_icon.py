"""Draw the app icon: BookingToolbox/Assets.xcassets/AppIcon.appiconset/icon-1024.png.

A ticket in the paper colour on the clay colour of the three pages. iOS wants one square
picture of 1024 x 1024 with no see-through parts; it rounds the corners itself.

Needs Pillow (pip install pillow). Only run it to change the icon:

    python tools/make_icon.py
"""
import os

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ICON = os.path.join(ROOT, "BookingToolbox", "Assets.xcassets", "AppIcon.appiconset", "icon-1024.png")

SIZE = 1024
SCALE = 4                     # draw four times as large, then shrink: smooth edges
CLAY = (176, 79, 44)          # #B04F2C
PAPER = (245, 240, 230)       # #F5F0E6
SHADOW = (140, 60, 32)        # a darker clay, under the ticket


def ticket(colour, lines):
    """A ticket on a see-through sheet: rounded corners, a notch on each side, a tear line."""
    side = SIZE * SCALE
    sheet = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    left, top, right, bottom = (int(side * part) for part in (0.15, 0.31, 0.85, 0.69))
    draw.rounded_rectangle([left, top, right, bottom], radius=int(side * 0.045), fill=colour)

    tear = int(side * 0.62)                      # where the stub is torn off
    notch = int(side * 0.038)
    for edge in (top, bottom):                   # a bite out of the top and the bottom edge
        draw.ellipse([tear - notch, edge - notch, tear + notch, edge + notch], fill=(0, 0, 0, 0))
    if lines:
        dot = int(side * 0.010)
        for step in range(7):                    # the dotted tear line
            y = top + int((bottom - top) * (0.20 + 0.10 * step))
            draw.ellipse([tear - dot, y - dot, tear + dot, y + dot], fill=CLAY)
        thick = int(side * 0.030)
        for row, width in enumerate((0.34, 0.26, 0.30)):   # three lines of "text"
            y = top + int((bottom - top) * (0.27 + 0.23 * row))
            start = left + int(side * 0.07)
            draw.rounded_rectangle([start, y - thick // 2, start + int(side * width), y + thick // 2],
                                   radius=thick // 2, fill=CLAY)
        box = int(side * 0.055)                  # a square on the stub, like a seat number
        middle_x = (tear + right) // 2
        middle_y = (top + bottom) // 2
        draw.rounded_rectangle([middle_x - box, middle_y - box, middle_x + box, middle_y + box],
                               radius=int(side * 0.014), fill=CLAY)
    return sheet.rotate(12, resample=Image.BICUBIC)


def main():
    side = SIZE * SCALE
    picture = Image.new("RGBA", (side, side), CLAY + (255,))
    shadow = ticket(SHADOW, lines=False)
    picture.alpha_composite(shadow, (int(side * 0.012), int(side * 0.022)))
    picture.alpha_composite(ticket(PAPER, lines=True))
    picture = picture.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    picture.save(ICON, optimize=True)
    print("wrote %s: %d x %d, %s" % (os.path.relpath(ICON, ROOT), picture.width, picture.height, picture.mode))


if __name__ == "__main__":
    main()
