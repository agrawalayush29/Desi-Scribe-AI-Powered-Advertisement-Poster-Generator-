import os
import re
from PIL import ImageFont

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PATH = os.path.join(BASE_DIR, "font.ttf")

def clean_text(text: str) -> str:
    text = re.sub(r"\[.*?\]", "", text)
    text = re.sub(r"<.*?>",   "", text)
    text = text.replace('"', '').replace("'", "").strip()
    for prefix in ["Slogan:", "Here is a slogan:", "Answer:"]:
        if prefix in text:
            text = text.split(prefix)[-1].strip()
    return text

def load_fonts(title_size=90, slogan_size=55, small_size=38):
    try:
        tf = ImageFont.truetype(FONT_PATH, title_size)
        sf = ImageFont.truetype(FONT_PATH, slogan_size)
        mf = ImageFont.truetype(FONT_PATH, small_size)
        print(f"Font OK: {FONT_PATH}")
    except Exception as e:
        print(f"Font FAILED ({e}) - using default")
        tf = sf = mf = ImageFont.load_default()
    return tf, sf, mf

def enhance_image_prompt(business: str, desc: str, tone: str) -> str:
    base = (
        f"Professional product advertisement photo. "
        f"Subject: {desc}. Clean studio lighting, sharp focus on product, "
        f"commercial photography style. Do not include any text, words, or watermarks in the image."
    )
    if "Catchy" in tone: base += " Vibrant saturated colors, bold composition."
    elif "Professional" in tone: base += " Minimalist white background, sleek modern aesthetic."
    elif "Luxury" in tone: base += " Dark background, dramatic lighting, gold accents, premium feel."
    elif "Humorous" in tone: base += " Bright cheerful colors, playful fun composition."
    return base
