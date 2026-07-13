import os
import random
from datetime import datetime, timezone, timedelta
from io import BytesIO

from flask import Flask, send_file, Response
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)

SPRITE_DIR = os.path.join(os.path.dirname(__file__), "sprites")

# Two 2-frame idle animations (DP-style and HS-style). One set is picked
# at random per request, then its 2 frames are looped to make Charmander
# bounce/wave.
SPRITE_SETS = {
    "dp": ["dp_frame1.png", "dp_frame2.png"],
    "hs": ["hs_frame1.png", "hs_frame2.png"],
}

LOOPS = 3                # how many times to repeat the 2-frame bounce
FRAME_DURATION_MS = 350  # how long each frame shows
CACHE_SECONDS = 300      # how often GitHub's camo proxy will refetch (5 min)
WHITE_TOLERANCE = 15     # how close to pure white counts as "background"

# IST offset, since greetings should match your local time not server time
IST = timezone(timedelta(hours=5, minutes=30))


def get_greeting_text():
    hour = datetime.now(IST).hour
    if 5 <= hour < 12:
        return "Good morning, Abhi!"
    elif 12 <= hour < 17:
        return "Hey Abhi!"
    elif 17 <= hour < 21:
        return "Good evening, Abhi!"
    else:
        return "Still coding, Abhi?"


def whiten_to_transparent(img):
    """Turn near-white background pixels transparent so it doesn't show
    as a white box on GitHub's dark mode."""
    img = img.convert("RGBA")
    data = img.getdata()
    new_data = []
    t = WHITE_TOLERANCE
    for r, g, b, a in data:
        if r > 255 - t and g > 255 - t and b > 255 - t:
            new_data.append((r, g, b, 0))
        else:
            new_data.append((r, g, b, a))
    img.putdata(new_data)
    return img


def load_sprite_set(name):
    filenames = SPRITE_SETS[name]
    frames = []
    for fname in filenames:
        path = os.path.join(SPRITE_DIR, fname)
        img = Image.open(path)
        img = whiten_to_transparent(img)
        frames.append(img)
    return frames


def build_greeting_gif():
    set_name = random.choice(list(SPRITE_SETS.keys()))
    base_frames = load_sprite_set(set_name)

    # Loop the 2-frame bounce a few times so it reads as a greeting,
    # not just a single blink
    frames = (base_frames * LOOPS)

    text = get_greeting_text()
    w, h = frames[0].size

    # Extra vertical space for the caption
    caption_h = 30
    canvas_frames = []

    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 14)
    except OSError:
        font = ImageFont.load_default()

    for frame in frames:
        canvas = Image.new("RGBA", (w, h + caption_h), (255, 255, 255, 0))
        canvas.paste(frame, (0, 0), frame)
        draw = ImageDraw.Draw(canvas)

        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        draw.text(((w - text_w) // 2, h + 6), text, fill=(255, 90, 0, 255), font=font)

        canvas_frames.append(_to_transparent_gif_frame(canvas))

    buf = BytesIO()
    canvas_frames[0].save(
        buf,
        format="GIF",
        save_all=True,
        append_images=canvas_frames[1:],
        duration=FRAME_DURATION_MS,
        loop=0,
        disposal=2,
        transparency=255,
    )
    buf.seek(0)
    return buf


def _to_transparent_gif_frame(canvas):
    """Convert an RGBA frame to palette mode for GIF, reserving index 255
    for transparent pixels so the background stays see-through."""
    alpha = canvas.split()[-1]
    p_img = canvas.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255)
    transparent_mask = alpha.point(lambda a: 255 if a <= 128 else 0)
    p_img.paste(255, transparent_mask)
    p_img.info["transparency"] = 255
    return p_img


@app.route("/charmander.gif")
def charmander():
    gif_buf = build_greeting_gif()
    response = send_file(gif_buf, mimetype="image/gif")
    response.headers["Cache-Control"] = f"public, max-age={CACHE_SECONDS}"
    return response


@app.route("/")
def index():
    return Response(
        '<img src="/charmander.gif" alt="Charmander greeting" />',
        mimetype="text/html",
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
