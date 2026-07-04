# config.py — AI Content Engine · Day 3
import os
from dotenv import load_dotenv

load_dotenv()

# ── OpenRouter (text + image + video — one key) ────────────────────────────────
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE    = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

# ── Text model ─────────────────────────────────────────────────────────────────
TEXT_MODEL = os.getenv("LLM_MODEL", "openai/gpt-4o-mini")

# ── Image model — Flux.2 Pro via OpenRouter ────────────────────────────────────
IMAGE_MODEL = "black-forest-labs/flux.2-pro"
IMAGE_SIZE  = "1024x1024"

# ── Video model — Wan 2.7 (image-to-video) via OpenRouter ─────────────────────
VIDEO_MODEL    = "alibaba/wan-2.7"
VIDEO_DURATION = 5
