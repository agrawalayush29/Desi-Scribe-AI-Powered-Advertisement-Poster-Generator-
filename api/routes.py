import io
import base64
import traceback
from PIL import Image
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Request
from pydantic import BaseModel
from typing import Optional

from services.ai_service import (
    get_blip_caption,
    get_business_info,
    generate_slogan,
    generate_poster_slogan,
    generate_image_from_prompt
)
from services.image_service import create_social_layout
from utils.helpers import clean_text, enhance_image_prompt

router = APIRouter()

class SloganRequest(BaseModel):
    language: str = "English"
    business_type: str = "business"
    product_description: str = ""
    ad_type: str = "Catchy"

@router.get("/")
def home():
    return {"status": "active", "message": "Desi-Scribe Backend is Live!"}

@router.post("/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        image.thumbnail((512, 512))

        try:
            caption = get_blip_caption(image)
            if caption:
                caption = caption[0].upper() + caption[1:]
            name, tone = get_business_info(caption)
        except Exception as e:
            print(f"BLIP/Qwen failed: {e}")
            caption = "A product image"
            name = "My Business"
            tone = "Professional"

        return {
            "status": "success",
            "description": caption,
            "business_type": name,
            "tone": tone
        }
    except Exception as e:
        traceback.print_exc()
        return {"status": "error", "error": str(e)}

@router.post("/generate-slogan")
def generate_slogan_endpoint(data: SloganRequest):
    try:
        raw_slogan = generate_slogan(data.language, data.business_type, data.product_description, data.ad_type)
        cleaned = clean_text(raw_slogan)
        return {"status": "success", "slogan": cleaned}
    except Exception as e:
        return {"status": "error", "error": str(e)}

@router.post("/generate-poster")
async def generate_poster_endpoint(request: Request):
    try:
        # Check if form data or json
        content_type = request.headers.get('Content-Type', '')
        
        logo_img = None
        logo_applied = False
        use_img = False
        img = None
        
        if 'multipart/form-data' in content_type:
            form = await request.form()
            b_type = str(form.get("business_type", "Business"))
            desc = str(form.get("product_description", "product"))
            tone = str(form.get("ad_type", "Catchy"))
            lang = str(form.get("language", "English"))
            fmt = str(form.get("format", "Square"))
            use_img = str(form.get("use_uploaded_image", "false")).lower() == "true"
            logo_position = str(form.get("logo_position", "top_right"))
            
            logo_file = form.get("logo")
            if logo_file and getattr(logo_file, "filename", ""):
                logo_bytes = await logo_file.read()
                logo_img = Image.open(io.BytesIO(logo_bytes)).convert("RGBA")
                logo_applied = True
                
            image_file = form.get("image")
            if use_img and image_file and getattr(image_file, "filename", ""):
                img_bytes = await image_file.read()
                img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        else:
            data = await request.json()
            b_type = str(data.get("business_type", "Business"))
            desc = str(data.get("product_description", "product"))
            tone = str(data.get("ad_type", "Catchy"))
            lang = str(data.get("language", "English"))
            fmt = str(data.get("format", "Square"))
            use_img = str(data.get("use_uploaded_image", "false")).lower() == "true"
            logo_position = str(data.get("logo_position", "top_right"))

        # 1. Generate Slogan
        raw_slogan = generate_poster_slogan(b_type, desc, tone, lang)
        slogan = clean_text(raw_slogan)

        # 2. Generate or Use Image
        if not use_img or not img:
            img_prompt = enhance_image_prompt(b_type, desc, tone)
            img = generate_image_from_prompt(img_prompt)

        # 3. Layout
        final = create_social_layout(img, b_type, slogan, fmt, logo_img, logo_position)

        # 4. Convert to base64
        buf = io.BytesIO()
        final = final.convert("RGB")
        final.save(buf, format="JPEG", quality=88, optimize=True)
        buf.seek(0)
        img_b64 = base64.b64encode(buf.getvalue()).decode()

        return {
            "status": "success",
            "image_url": f"data:image/jpeg;base64,{img_b64}",
            "slogan": slogan,
            "logo_applied": logo_applied,
            "logo_position": logo_position
        }
    except Exception as e:
        traceback.print_exc()
        return {"status": "error", "error": str(e)}
