import os
import torch
from huggingface_hub import InferenceClient
from transformers import BlipProcessor, BlipForConditionalGeneration
from dotenv import load_dotenv

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    print("WARNING: No HF_TOKEN found in environment.")

text_client = InferenceClient(model="Qwen/Qwen2.5-72B-Instruct", token=HF_TOKEN)
image_client = InferenceClient(model="black-forest-labs/FLUX.1-schnell", token=HF_TOKEN)

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Loading BLIP on {device}...")
try:
    blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
    blip_model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base").to(device)
    print("BLIP loaded successfully.")
except Exception as e:
    print(f"Error loading BLIP model: {e}")
    blip_processor = None
    blip_model = None

def get_blip_caption(image):
    if not blip_model or not blip_processor:
        raise Exception("BLIP model is not loaded")
    inputs = blip_processor(image, return_tensors="pt").to(device)
    out = blip_model.generate(**inputs, max_new_tokens=50)
    caption = blip_processor.decode(out[0], skip_special_tokens=True).strip()
    return caption

def get_business_info(caption):
    prompt = (
        f"I have a product with this description: '{caption}'. "
        "Suggest a short Business Name (max 3 words) and a Tone (choose from: Catchy, Professional, Luxury, Humorous) "
        "that would fit an advertisement for it. "
        "Format EXACTLY like this: Business Name | Tone"
    )
    res = text_client.chat_completion(
        messages=[{"role": "user", "content": prompt}],
        max_tokens=30
    )
    res_text = res.choices[0].message.content.strip().replace("\n", "")
    parts = res_text.split("|")
    if len(parts) >= 2:
        name = parts[0].strip()
        tone = parts[1].strip()
    else:
        name = "My Business"
        tone = "Professional"
    return name, tone

def generate_slogan(lang, b_type, desc, tone):
    res = text_client.chat_completion(
        messages=[{"role": "user", "content":
            f"Write one short {tone} advertising slogan for a {b_type} that sells {desc}. "
            f"Language: {lang}. Output ONLY the slogan. No quotes. No explanation."}],
        max_tokens=60
    )
    return res.choices[0].message.content

def generate_poster_slogan(b_type, desc, tone, lang):
    res = text_client.chat_completion(
        messages=[{
            "role": "user",
            "content": f"Write one short {tone} advertising slogan for a {b_type} that sells {desc}. Language: {lang}. Max 8 words. Output ONLY the slogan. No quotes."
        }],
        max_tokens=40
    )
    return res.choices[0].message.content

def generate_image_from_prompt(prompt):
    return image_client.text_to_image(prompt)
