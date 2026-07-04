# image_gen.py — AI Content Engine · Day 3
# Prompt 4 — Hero Image via Flux.2 Pro (OpenRouter Images API)
# Endpoint: POST https://openrouter.ai/api/v1/images
# Response: { "data": [ { "b64_json": "..." } ] }

import base64
import httpx
from config import OPENROUTER_API_KEY, OPENROUTER_BASE, IMAGE_MODEL

_IMAGE_URL = f"{OPENROUTER_BASE}/images"

# ── Style map: tone → visual descriptor ───────────────────────────────────────
_STYLE_MAP = {
    "playful":       "vibrant flat illustration, bold saturated colours, fun geometric shapes, playful lighting",
    "premium":       "ultra-photorealistic product photography, elegant studio lighting, shallow depth of field, luxury feel",
    "eco":           "soft watercolour painting, natural earthy tones, organic textures, gentle diffused light",
    "professional":  "clean minimal corporate photography, crisp white background, sharp focus, modern design",
    "inspirational": "cinematic wide-angle photography, golden hour sunlight, epic dramatic scale, aspirational mood",
}
_DEFAULT_STYLE = "clean modern product photography, neutral background, highly detailed"


def build_image_prompt(product: str, tagline: str, tone: str) -> str:
    style = _STYLE_MAP.get(tone.lower(), _DEFAULT_STYLE)
    return (
        f"A {style} hero campaign image for '{product}'. "
        f"Visual mood: '{tagline}'. "
        f"Centred subject, 1:1 square composition. "
        f"No text, no logos, no watermarks. "
        f"Professional campaign quality, ultra-detailed, 4K."
    )


def generate_image(product: str, tagline: str, tone: str):
    """
    Call Flux.2 Pro via OpenRouter Images API.
    Returns (image_bytes, prompt_used).
    Headers are built here (not at import time) so the API key is always fresh.
    """
    img_prompt = build_image_prompt(product, tagline, tone)

    # Build headers here so OPENROUTER_API_KEY is read after load_dotenv() runs
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": IMAGE_MODEL,
        "prompt": img_prompt,
        "n": 1,
    }

    resp = httpx.post(
        _IMAGE_URL,
        headers=headers,
        json=payload,
        timeout=120.0,
    )

    if resp.status_code != 200:
        raise RuntimeError(
            f"Image API error {resp.status_code}: {resp.text[:400]}"
        )

    data = resp.json()
    b64_data = data["data"][0]["b64_json"]
    return base64.b64decode(b64_data), img_prompt
