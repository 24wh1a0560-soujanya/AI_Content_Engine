# AI Content Engine

**One product brief → five AI-generated assets, in seconds.**

A Streamlit-powered content generation pipeline that takes a single product brief and automatically produces a full marketing asset suite using LLMs, image generation, and video generation APIs — all wired through a clean, dark-themed UI.

---

## What it builds

| # | Asset | Technique | Model / API |
|---|-------|-----------|-------------|
| 1 | Campaign tagline | Few-shot prompting | OpenRouter (gpt-4o-mini) |
| 2 | 200-word blog intro | Role-based prompting | OpenRouter (gpt-4o-mini) |
| 3 | Social posts (Twitter / Instagram / LinkedIn) | Structured output (JSON) | OpenRouter (gpt-4o-mini) |
| 4 | Campaign hero image | Image prompt formula | Flux.2 Pro via OpenRouter |
| 5 | 5-second promo video | Image-to-video | Wan 2.7 via OpenRouter |

---

## Project Structure

```
AI_Content_Engine/
├── app.py          — Streamlit UI (sidebar form + multi-column output)
├── text_gen.py     — tagline, blog intro, and social post generation
├── image_gen.py    — hero image via Flux.2 Pro (OpenRouter)
├── video_gen.py    — promo video via Wan 2.7 (OpenRouter)
├── config.py       — centralised API settings and model config
├── .env            — API keys (never commit this)
├── .env.example    — template for required environment variables
└── .gitignore      — ignores secrets, cache, and generated media
```

---

## Setup

### 1. Clone & install dependencies

```bash
git clone <your-repo-url>
cd AI_Content_Engine
pip install streamlit openai python-dotenv
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

```env
# .env
OPENROUTER_API_KEY=sk-or-v1-...        # Required — text, image, and video
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=openai/gpt-4o-mini
```

> **Note:** All three generation modes (text, image, video) use a single OpenRouter API key. No separate Runway key is needed.

### 3. Run the app

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## Usage

1. Fill in the **sidebar form** with your product brief (name, description, tone, target audience).
2. Click **Generate All Assets**.
3. The app generates all five assets in parallel and displays them in a two-column layout.
4. Each asset includes a **"Prompt reveal"** expander so the full prompt pipeline is visible and inspectable.

---

## Key Design Decisions

- **Single API key** — All models (text, image, video) are accessed through OpenRouter, simplifying credential management.
- **Modular generators** — Each asset type lives in its own module (`text_gen.py`, `image_gen.py`, `video_gen.py`), making it easy to swap models.
- **Prompt transparency** — Every generated output exposes the underlying prompt, making the pipeline educational and debuggable.
- **Graceful degradation** — If image or video generation fails (e.g. insufficient credits), the app shows a placeholder instead of crashing.

---

## Models Used

| Task | Model |
|------|-------|
| Text generation | `openai/gpt-4o-mini` (via OpenRouter) |
| Image generation | `black-forest-labs/flux.2-pro` (via OpenRouter) |
| Video generation | `alibaba/wan-2.7` (via OpenRouter) |

Models are configured in `config.py` and can be swapped without touching the generation logic.

---

## Requirements

- Python 3.10+
- `streamlit`
- `openai` (used as the OpenRouter-compatible client)
- `python-dotenv`

---

## Notes

- Generated images and videos are **not committed** to the repo (see `.gitignore`).
- Both `.env` and `.env.example` are excluded from git — keep your keys private.
