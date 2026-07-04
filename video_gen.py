# video_gen.py — AI Content Engine · Day 3
# Prompt 5 — Promotional Video via Wan 2.7 (OpenRouter Async Video API)
#
# Workflow:
#   1. POST  /api/v1/videos   → { id, polling_url, status: "pending" }
#   2. GET   /api/v1/videos/{id}  → poll until status == "completed"
#   3. GET   /api/v1/videos/{id}/content?index=0  → download mp4 bytes

import time
import base64
import httpx
from config import OPENROUTER_API_KEY, OPENROUTER_BASE, VIDEO_MODEL, VIDEO_DURATION

_POLL_INTERVAL = 15   # seconds between polls
_MAX_WAIT      = 600  # timeout after 10 minutes

# ── Motion prompt templates keyed by tone ─────────────────────────────────────
_MOTION_MAP = {
    "playful":       "Gentle bouncy zoom-in, bright colours pop, playful light pulses, camera drifts slowly sideways.",
    "premium":       "Slow cinematic push-in, elegant light shifts, background bokeh shimmers softly, luxurious pace.",
    "eco":           "Peaceful drift forward, soft natural light filters through, subtle breeze movement, organic feel.",
    "professional":  "Clean steady zoom-in, crisp constant lighting, confident minimal motion, precise and sharp.",
    "inspirational": "Epic slow push toward horizon, golden light flares gently, camera tilts upward, uplifting scale.",
}
_DEFAULT_MOTION = "Slow cinematic push-in, soft light shifts gently, background mostly still, smooth and professional."


def build_motion_prompt(product: str, tone: str) -> str:
    motion = _MOTION_MAP.get(tone.lower(), _DEFAULT_MOTION)
    return (
        f"Product showcase for {product}. "
        f"{motion} "
        f"No text overlays, no logos. Smooth, high-quality, {VIDEO_DURATION} seconds."
    )


def generate_video(image_bytes: bytes, product: str, tone: str):
    """
    Generate a video clip via OpenRouter's async video API (Wan 2.7).
    Returns (video_bytes, motion_prompt_used).
    Raises RuntimeError on failure or timeout.
    """
    motion_prompt = build_motion_prompt(product, tone)

    # Build headers here so OPENROUTER_API_KEY is read after load_dotenv() runs
    auth_header = {"Authorization": f"Bearer {OPENROUTER_API_KEY}"}
    json_header = {**auth_header, "Content-Type": "application/json"}

    # Encode image as base64 data URI (first frame for i2v)
    b64_img   = base64.b64encode(image_bytes).decode("utf-8")
    image_uri = f"data:image/png;base64,{b64_img}"

    # ── Step 1: Submit ──────────────────────────────────────────────────────
    payload = {
        "model":    VIDEO_MODEL,
        "prompt":   motion_prompt,
        "duration": VIDEO_DURATION,
        "frame_images": [
            {
                "type": "image_url",
                "image_url": {"url": image_uri},
                "frame_type": "first_frame",
            }
        ],
    }

    submit_resp = httpx.post(
        f"{OPENROUTER_BASE}/videos",
        headers=json_header,
        json=payload,
        timeout=60.0,
    )
    if submit_resp.status_code not in (200, 202):
        raise RuntimeError(
            f"Video submit error {submit_resp.status_code}: {submit_resp.text[:400]}"
        )

    job      = submit_resp.json()
    job_id   = job["id"]
    poll_url = job.get("polling_url", f"{OPENROUTER_BASE}/videos/{job_id}")

    # ── Step 2: Poll ────────────────────────────────────────────────────────
    elapsed = 0
    while elapsed < _MAX_WAIT:
        time.sleep(_POLL_INTERVAL)
        elapsed += _POLL_INTERVAL

        poll_resp = httpx.get(
            poll_url,
            headers=auth_header,
            timeout=30.0,
        )
        poll_resp.raise_for_status()
        status_data = poll_resp.json()
        status      = status_data.get("status", "")

        if status == "completed":
            break
        elif status == "failed":
            raise RuntimeError(
                f"Video generation failed: {status_data.get('error', 'unknown error')}"
            )
        # pending / in_progress → keep polling
    else:
        raise RuntimeError(f"Video generation timed out after {_MAX_WAIT}s")

    # ── Step 3: Download content ────────────────────────────────────────────
    content_resp = httpx.get(
        f"{OPENROUTER_BASE}/videos/{job_id}/content",
        params={"index": 0},
        headers=auth_header,
        timeout=120.0,
        follow_redirects=True,
    )
    content_resp.raise_for_status()
    return content_resp.content, motion_prompt
