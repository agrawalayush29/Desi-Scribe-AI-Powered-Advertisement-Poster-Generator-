# Desi-Scribe

Desi-Scribe turns a product photo or a short description into a finished advertisement poster with a slogan in the language you choose.

## What it does

- Describes an uploaded product photo with BLIP, then suggests a business name and tone with Qwen.
- Writes a short slogan in one of seven languages: English, Hindi, Tamil, Marathi, Spanish, French, or German.
- Generates a product image with FLUX.1-schnell, or uses your own photo.
- Lays out a square (1:1) or story (9:16) poster, with an optional logo.

## How it works

```
photo -> BLIP (local) -> caption -> Qwen2.5-72B -> name, tone, slogan
description -> FLUX.1-schnell -> product image
image + slogan + logo -> Pillow layout -> JPEG poster
```

BLIP runs on your machine. Qwen and FLUX run through the Hugging Face Inference API, so generation time depends on that service. Posters took about 3 to 6 seconds in the author's runs.

## Stack

FastAPI, Hugging Face Transformers, Hugging Face Inference API, PyTorch, Pillow, Firebase Authentication, HTML, CSS, and JavaScript.

## Run it

1. Install the dependencies.

   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and add a Hugging Face token.
3. Put your own Firebase web configuration in `frontend/firebase.js`. The studio requires sign-in.
4. Start the API on port 5001.

   ```bash
   python main.py
   ```

5. Serve the frontend in a second terminal, then open http://localhost:8080.

   ```bash
   python -m http.server 8080 --directory frontend
   ```

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | Health check |
| POST | `/analyze-image` | Describe a photo and suggest a business name and tone |
| POST | `/generate-slogan` | Write a slogan |
| POST | `/generate-poster` | Return a finished poster as a base64 JPEG |

## Limitations

- The bundled font covers Latin and Devanagari scripts, so Tamil slogans do not render correctly on posters yet.
- The API address is fixed to `http://localhost:5001` in `frontend/script.js`.

`font.ttf` is Noto Sans Devanagari, licensed under the SIL Open Font License.
