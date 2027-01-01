import random
from PIL import Image, ImageDraw, ImageFilter
from utils.helpers import load_fonts

def wrap_text_pixels(draw, text, font, max_width):
    """Wrap by actual pixel width, not character count."""
    words   = text.split()
    lines   = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        w    = draw.textbbox((0, 0), test, font=font)[2]
        if w <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def draw_slogan_bottom(draw, lines, font, canvas_w, canvas_h):
    """Anchor slogan block 60 px above the bottom edge."""
    line_h  = font.size + 14
    block_h = len(lines) * line_h
    y       = canvas_h - block_h - 60

    for line in lines:
        lw = draw.textbbox((0, 0), line, font=font)[2]
        x  = (canvas_w - lw) / 2
        draw.text((x + 2, y + 2), line, font=font, fill=(0, 0, 0, 180))
        draw.text((x,     y    ), line, font=font, fill="white")
        y += line_h

def create_social_layout(img, business, slogan, format_type, logo_img=None, logo_position="top_right"):
    """
    BUG FIX 3: Story format was cropping the source image to landscape
    instead of compositing it properly onto a 9:16 canvas.
    Now we always start from a fresh canvas of the correct dimensions
    and SCALE the source image to fit \u2014 never crop it arbitrarily.
    """
    title_font, slogan_font, small_font = load_fonts()

    def apply_logo(canvas_img):
        if not logo_img:
            return
        logo = logo_img.copy()
        max_width = int((canvas_img.width // 5) * 0.6)
        ratio = max_width / logo.width
        new_size = (int(logo.width * ratio), int(logo.height * ratio))
        logo = logo.resize(new_size)

        if logo_position == "top_right":
            position = (canvas_img.width - logo.width - 30, 30)
        elif logo_position == "top_left":
            position = (30, 30)
        elif logo_position == "bottom_right":
            position = (canvas_img.width - logo.width - 30, canvas_img.height - logo.height - 30)
        elif logo_position == "bottom_center":
            position = ((canvas_img.width - logo.width) // 2, canvas_img.height - logo.height - 30)
        else:
            position = (30, 30)

        shadow = Image.new("RGBA", logo.size, (0, 0, 0, 120))
        shadow_pos = (position[0] + 5, position[1] + 5)
        canvas_img.paste(shadow, shadow_pos, shadow)
        canvas_img.paste(logo, position, logo)

    # \u2500\u2500 SQUARE 1:1 \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500
    if format_type != "Story":
        # BUG FIX 1: Always work on a fresh 1024x1024 copy of the source image
        # so repeated calls never shrink the canvas.
        TARGET = 1024
        canvas = img.convert("RGBA").resize((TARGET, TARGET), Image.LANCZOS)
        w, h   = canvas.size

        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        d.rectangle([(0, h - 220), (w, h)],  fill=(0, 0, 0, 210))
        d.rectangle([(0, 0),       (w, 160)], fill=(0, 0, 0, 180))
        canvas = Image.alpha_composite(canvas, overlay)
        
        apply_logo(canvas)
        
        draw   = ImageDraw.Draw(canvas)

        # Title
        title_text = business.upper()
        tw = draw.textbbox((0, 0), title_text, font=title_font)[2]
        tx = max(10, (w - tw) / 2)
        draw.text((tx + 2, 32), title_text, font=title_font, fill=(0, 0, 0, 160))
        draw.text((tx,     30), title_text, font=title_font, fill="#FFD700")

        # Slogan
        lines = wrap_text_pixels(draw, slogan, slogan_font, w - 60)
        draw_slogan_bottom(draw, lines, slogan_font, w, h)

        return canvas

    # \u2500\u2500 STORY 9:16 \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500
    else:
        WIDTH, HEIGHT = 1080, 1920
        canvas = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))

        # Blurred full-bleed background \u2014 scale source to fill canvas
        bg = img.convert("RGB")
        bg_ratio     = WIDTH / HEIGHT
        src_ratio    = bg.width / bg.height
        if src_ratio > bg_ratio:
            # source is wider \u2014 fit height, crop width
            new_h = HEIGHT + 200
            new_w = int(new_h * src_ratio)
        else:
            # source is taller \u2014 fit width, crop height
            new_w = WIDTH + 200
            new_h = int(new_w / src_ratio)
        bg = bg.resize((new_w, new_h), Image.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=28))
        # Centre-crop to canvas size
        left = (new_w - WIDTH)  // 2
        top  = (new_h - HEIGHT) // 2
        bg   = bg.crop((left, top, left + WIDTH, top + HEIGHT))
        canvas.paste(bg, (0, 0))

        # Dark overlay
        overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 140))
        canvas.paste(
            Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0)),
            (0, 0),
            overlay
        )

        # BUG FIX 3: Product image \u2014 scale to fit inside a square region,
        # preserving aspect ratio. Never distort.
        PRODUCT_SIZE = 860
        product      = img.convert("RGB")
        product.thumbnail((PRODUCT_SIZE, PRODUCT_SIZE), Image.LANCZOS)
        pw, ph = product.size
        px     = (WIDTH  - pw) // 2
        py     = (HEIGHT - ph) // 2 - 80   # slightly above centre

        # White border frame
        border_pad = 10
        border     = Image.new("RGB", (pw + border_pad*2, ph + border_pad*2), (255, 255, 255))
        canvas.paste(border,  (px - border_pad, py - border_pad))
        canvas.paste(product, (px, py))

        canvas = canvas.convert("RGBA")
        apply_logo(canvas)

        draw = ImageDraw.Draw(canvas)

        # Title
        title_text = business.upper()
        tw = draw.textbbox((0, 0), title_text, font=title_font)[2]
        tx = max(20, (WIDTH - tw) / 2)
        draw.text((tx + 2, 122), title_text, font=title_font, fill=(0, 0, 0, 160))
        draw.text((tx,     120), title_text, font=title_font, fill="#FFD700")

        # Slogan
        lines = wrap_text_pixels(draw, slogan, slogan_font, WIDTH - 80)
        draw_slogan_bottom(draw, lines, slogan_font, WIDTH, HEIGHT - 60)

        # Dynamic Call-To-Action hint
        cta_options = ["SHOP NOW", "EXPLORE", "BUY NOW", "SWIPE UP", ""]
        cta = random.choice(cta_options)
        if cta:
            hint = f"^ {cta} ^"
            hw   = draw.textbbox((0, 0), hint, font=small_font)[2]
            draw.text(((WIDTH - hw) / 2, HEIGHT - 55), hint, font=small_font, fill="#888888")

        return canvas
