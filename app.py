# app.py — AI Content Engine · Premium UI
# Run: streamlit run app.py

import time
from pathlib import Path
from dotenv import load_dotenv
import streamlit as st

load_dotenv(Path(__file__).parent / ".env")

from text_gen  import generate_tagline, generate_blog, generate_social
from image_gen import generate_image, build_image_prompt
from video_gen import generate_video, build_motion_prompt
from config    import TEXT_MODEL, IMAGE_MODEL, VIDEO_MODEL, OPENROUTER_API_KEY

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Content Engine",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=Inter:wght@300;400;500;600&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
    background: #05050d;
    color: #e2e8f0;
}

#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }
.block-container { padding: 0 2.5rem 5rem !important; max-width: 1340px; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #07080f 0%, #0a0b15 100%) !important;
    border-right: 1px solid rgba(139,92,246,0.12) !important;
}
[data-testid="stSidebar"] * { color: #7c8a9e !important; font-family: 'Inter', sans-serif !important; }
[data-testid="stSidebar"] strong { color: #c4cdd9 !important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { font-size: 0.81rem !important; }

/* ── Sidebar inputs ── */
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea {
    background: #0c0e1a !important;
    border: 1px solid rgba(139,92,246,0.2) !important;
    color: #e2e8f0 !important;
    border-radius: 10px !important;
    font-size: 0.875rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
[data-baseweb="input"] input:focus,
[data-baseweb="textarea"] textarea:focus {
    border-color: rgba(139,92,246,0.55) !important;
    box-shadow: 0 0 0 3px rgba(139,92,246,0.1) !important;
    outline: none !important;
}
[data-baseweb="select"] > div {
    background: #0c0e1a !important;
    border: 1px solid rgba(139,92,246,0.2) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}
label {
    color: #5a6478 !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
}

/* ── Generate button ── */
[data-testid="stButton"] button {
    background: #0f0a1e !important;
    color: #ffd700 !important;
    border: 1px solid rgba(255,215,0,0.5) !important;
    border-radius: 12px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    padding: 0.75rem 1.4rem !important;
    width: 100% !important;
    transition: all 0.25s ease !important;
    box-shadow: 0 0 18px rgba(255,215,0,0.15) !important;
}
[data-testid="stButton"] button:hover {
    background: rgba(255,215,0,0.08) !important;
    border-color: rgba(255,215,0,0.85) !important;
    box-shadow: 0 0 28px rgba(255,215,0,0.3) !important;
    transform: translateY(-2px) !important;
    color: #fff7cc !important;
}

/* ── Download button ── */
[data-testid="stDownloadButton"] button {
    background: rgba(139,92,246,0.08) !important;
    border: 1px solid rgba(139,92,246,0.3) !important;
    color: #a78bfa !important;
    border-radius: 10px !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    width: 100% !important;
    padding: 0.55rem !important;
    transition: all 0.2s !important;
}
[data-testid="stDownloadButton"] button:hover {
    background: rgba(139,92,246,0.18) !important;
    border-color: rgba(139,92,246,0.55) !important;
    color: #c4b5fd !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #05050d; }
::-webkit-scrollbar-thumb { background: #1a1d30; border-radius: 4px; }

/* ── Error / warning overrides ── */
[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-size: 0.84rem !important;
}

/* ── Status widget ── */
[data-testid="stStatusWidget"] {
    background: #0c0e1a !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-radius: 10px !important;
}

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: #0c0e1a !important;
    border: 1px solid rgba(139,92,246,0.15) !important;
    border-radius: 12px !important;
    padding: 14px 18px !important;
}
[data-testid="stMetricLabel"] { color: #3d4558 !important; font-size: 0.65rem !important; text-transform: uppercase; letter-spacing: 0.1em; }
[data-testid="stMetricValue"] { color: #a78bfa !important; font-family: 'Syne', sans-serif !important; font-size: 1.15rem !important; font-weight: 700 !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: #080a14 !important;
    border: 1px solid rgba(255,255,255,0.04) !important;
    border-radius: 10px !important;
}
[data-testid="stExpander"] summary { color: #4a5568 !important; font-size: 0.78rem !important; }
</style>
""", unsafe_allow_html=True)


# ── Custom HTML component styles ───────────────────────────────────────────────
st.markdown("""
<style>
/* ── Hero banner ── */
.ce-hero {
    background: linear-gradient(135deg, #0a0614 0%, #0c0a1e 40%, #080e1c 100%);
    border-bottom: 1px solid rgba(139,92,246,0.18);
    padding: 48px 0 44px;
    margin: 0 -2.5rem 40px;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.ce-hero::before {
    content: '';
    position: absolute;
    top: -80px; left: 50%;
    transform: translateX(-50%);
    width: 700px; height: 360px;
    background: radial-gradient(ellipse, rgba(109,40,217,0.2) 0%, rgba(219,39,119,0.06) 50%, transparent 70%);
    pointer-events: none;
}
.ce-hero-eyebrow {
    font-size: 0.68rem; font-weight: 700; letter-spacing: 0.22em;
    text-transform: uppercase; color: #9333ea; margin-bottom: 16px;
}
.ce-hero-title {
    font-family: 'Syne', sans-serif; font-size: 3.6rem; font-weight: 800; line-height: 1.08;
    background: linear-gradient(120deg, #ffd700 0%, #fff7e6 45%, #ffe566 75%, #ffd700 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
    filter: drop-shadow(0 0 40px rgba(255,215,0,0.35));
    margin-bottom: 0;
    letter-spacing: -0.01em;
}
.ce-hero-sub {
    font-size: 0.93rem; color: #3d4558; max-width: 480px;
    margin: 0 auto 28px; line-height: 1.65;
}
.ce-pill-row { display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; }
.ce-pill {
    background: rgba(109,40,217,0.1); border: 1px solid rgba(109,40,217,0.28);
    color: #a78bfa; border-radius: 999px; padding: 4px 14px;
    font-size: 0.7rem; font-weight: 600; letter-spacing: 0.07em;
}

/* ── Section headings ── */
.ce-section {
    font-family: 'Syne', sans-serif; font-size: 0.78rem; font-weight: 700;
    color: #c4cdd9; letter-spacing: 0.14em; text-transform: uppercase;
    display: flex; align-items: center; gap: 8px;
    margin-bottom: 18px; padding-bottom: 10px;
    border-bottom: 1px solid rgba(255,255,255,0.05);
}

/* ── Asset cards ── */
.ce-card {
    background: linear-gradient(135deg, #0b0d1a 0%, #0d0f1e 100%);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px; padding: 22px 24px; margin-bottom: 16px;
    transition: border-color 0.25s, box-shadow 0.25s;
}
.ce-card:hover {
    border-color: rgba(139,92,246,0.28);
    box-shadow: 0 4px 28px rgba(109,40,217,0.12);
}
.ce-card-label {
    font-size: 0.63rem; font-weight: 700; letter-spacing: 0.14em;
    text-transform: uppercase; color: #3d4558;
    display: flex; align-items: center; gap: 8px; margin-bottom: 14px;
}
.ce-badge {
    background: rgba(139,92,246,0.12); border: 1px solid rgba(139,92,246,0.3);
    color: #a78bfa; border-radius: 999px; padding: 2px 9px;
    font-size: 0.6rem; font-weight: 700; letter-spacing: 0.07em;
}
.ce-badge-flux {
    background: rgba(236,72,153,0.1); border-color: rgba(236,72,153,0.3); color: #f472b6;
}
.ce-badge-wan {
    background: rgba(6,182,212,0.1); border-color: rgba(6,182,212,0.3); color: #22d3ee;
}

/* ── Tagline ── */
.ce-tagline {
    font-family: 'Syne', sans-serif; font-size: 1.85rem; font-weight: 800; line-height: 1.2;
    background: linear-gradient(135deg, #f8fafc, #c084fc);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}

/* ── Blog ── */
.ce-blog { font-size: 0.875rem; color: #8896aa; line-height: 1.9; white-space: pre-line; }

/* ── Social ── */
.ce-social-label { font-size: 0.66rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; margin: 14px 0 6px; }
.tw { color: #38bdf8; } .ig { color: #f472b6; } .li { color: #60a5fa; }
.ce-social-box {
    background: #06080f; border: 1px solid rgba(255,255,255,0.05);
    border-radius: 10px; padding: 12px 14px;
    font-size: 0.84rem; color: #7c8a9e; line-height: 1.7; white-space: pre-line;
}
.ce-char { font-size: 0.65rem; color: #1f2535; margin-top: 4px; text-align: right; }

/* ── Prompt box ── */
.ce-prompt {
    background: #06080f; border: 1px solid rgba(255,255,255,0.04);
    border-radius: 8px; padding: 10px 14px;
    font-family: 'Courier New', monospace; font-size: 0.74rem;
    color: #3d4558; line-height: 1.6; margin-top: 8px;
}

/* ── Sidebar branding ── */
.sb-brand {
    background: linear-gradient(135deg, #0f0a1e, #1a0f2e);
    border: 1px solid rgba(255,215,0,0.25);
    border-radius: 14px; padding: 18px 20px; margin-bottom: 22px; text-align: center;
}
.sb-brand-title {
    font-family: 'Syne',sans-serif !important; font-size: 1.05rem !important;
    font-weight: 800 !important; letter-spacing: 0.04em !important;
    background: linear-gradient(120deg, #ffd700, #fff7e6, #ffd700);
    -webkit-background-clip: text !important; -webkit-text-fill-color: transparent !important;
    background-clip: text !important;
}
.sb-div  { height: 1px; background: rgba(255,255,255,0.05); margin: 14px 0; }
.sb-dot-on  { display:inline-block; width:7px; height:7px; background:#4ade80; border-radius:50%; margin-right:7px; }
.sb-dot-off { display:inline-block; width:7px; height:7px; background:#ef4444; border-radius:50%; margin-right:7px; }
.sb-chip {
    background: rgba(109,40,217,0.1); border: 1px solid rgba(109,40,217,0.22);
    border-radius: 7px; padding: 4px 10px; font-size: 0.7rem !important;
    color: #9d79f5 !important; font-family: monospace !important; word-break: break-all; margin-bottom: 6px;
}

/* ── Idle placeholder ── */
.ce-idle {
    text-align: center; padding: 70px 20px;
    border: 1px dashed rgba(109,40,217,0.2);
    border-radius: 20px; margin-top: 20px;
    background: rgba(109,40,217,0.02);
}
.ce-idle-icon { font-size: 3rem; margin-bottom: 18px; }
.ce-idle-title { font-family:'Syne',sans-serif; font-size:1.25rem; font-weight:700; color:#2a2f45; margin-bottom:10px; }
.ce-idle-sub   { font-size:0.86rem; color:#1a1f30; }
</style>
""", unsafe_allow_html=True)



# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        '<div class="sb-brand">'
        '<div class="sb-brand-title">AI Content Engine</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown("**PRODUCT BRIEF**")
    product  = st.text_input("Product name",    placeholder="e.g. EcoSip bamboo bottle")
    audience = st.text_input("Target audience", placeholder="e.g. eco-conscious millennials")
    tone     = st.selectbox("Brand tone", ["playful", "premium", "eco", "professional", "inspirational"])

    st.markdown('<div class="sb-div"></div>', unsafe_allow_html=True)
    generate_btn = st.button("Generate Campaign Suite")

    st.markdown('<div class="sb-div"></div>', unsafe_allow_html=True)
    st.markdown("**MODELS**")
    for lbl, mdl in [("📝 Text", TEXT_MODEL), ("🎨 Image", IMAGE_MODEL), ("🎬 Video", VIDEO_MODEL)]:
        st.markdown(
            f'<div style="font-size:0.66rem;color:#3d4558;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:4px;">{lbl}</div>'
            f'<div class="sb-chip">{mdl}</div>',
            unsafe_allow_html=True,
        )
        st.markdown("&nbsp;", unsafe_allow_html=True)

    st.markdown('<div class="sb-div"></div>', unsafe_allow_html=True)
    st.markdown("**PIPELINE**")
    for step in [
        "① Tagline · few-shot",
        "② Blog intro · role-based",
        "③ Social · structured JSON",
        "④ Hero image · Flux.2 Pro",
        "⑤ Video clip · Wan 2.7",
    ]:
        st.markdown(
            f'<div style="font-size:0.76rem;padding:3px 0;color:#2f3548;">{step}</div>',
            unsafe_allow_html=True,
        )

# ── Hero banner ────────────────────────────────────────────────────────────────
st.markdown(
    '<div class="ce-hero">'
    '<div class="ce-hero-title">AI Content Engine</div>'
    '</div>',
    unsafe_allow_html=True,
)


# ── Idle state ─────────────────────────────────────────────────────────────────
if not generate_btn:
    st.markdown(
        '<div class="ce-idle">'
        '<div class="ce-idle-icon">⚡</div>'
        '<div class="ce-idle-title">Ready to generate</div>'
        '<div class="ce-idle-sub">Fill in the product brief on the left<br>then click <strong style="color:#9333ea;">Generate Campaign Suite</strong></div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.stop()

if not product.strip() or not audience.strip():
    st.error("⚠️  Please enter both a **product name** and **target audience** in the sidebar before generating.")
    st.stop()

# ── Pipeline run ───────────────────────────────────────────────────────────────
tagline = blog = social = img_bytes = img_prompt_used = video_bytes = motion_prompt_used = None
t_total_start = time.time()

col_text, col_visual = st.columns([1, 1], gap="large")

# ════════════════════════════════════════════════════════
# TEXT COLUMN
# ════════════════════════════════════════════════════════
with col_text:
    st.markdown('<div class="ce-section">📝 Text Assets</div>', unsafe_allow_html=True)

    # ── Stage 1: Tagline ──────────────────────────────────────────────────────
    with st.status("Generating tagline…", expanded=False) as s:
        t0 = time.time()
        try:
            tagline = generate_tagline(product, audience, tone)
            s.update(label=f"✅ Tagline · {round(time.time()-t0,1)}s", state="complete")
        except Exception as e:
            s.update(label="❌ Tagline failed", state="error")
            st.error(f"Tagline error: {e}")
            st.stop()

    st.markdown(
        '<div class="ce-card">'
        '<div class="ce-card-label">Campaign Tagline <span class="ce-badge">few-shot</span></div>'
        f'<div class="ce-tagline">{tagline}</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # ── Stage 2: Blog ─────────────────────────────────────────────────────────
    with st.status("Writing blog introduction…", expanded=False) as s:
        t0 = time.time()
        try:
            blog = generate_blog(product, audience, tone, tagline)
            s.update(label=f"✅ Blog intro · {round(time.time()-t0,1)}s", state="complete")
        except Exception as e:
            s.update(label="❌ Blog failed", state="error")
            st.error(f"Blog error: {e}")
            st.stop()

    st.markdown(
        '<div class="ce-card">'
        '<div class="ce-card-label">Blog Introduction · ~200 words <span class="ce-badge">role-based</span></div>'
        f'<div class="ce-blog">{blog}</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # ── Stage 3: Social ───────────────────────────────────────────────────────
    with st.status("Crafting social posts…", expanded=False) as s:
        t0 = time.time()
        try:
            social = generate_social(product, audience, tone, tagline)
            s.update(label=f"✅ Social posts · {round(time.time()-t0,1)}s", state="complete")
        except Exception as e:
            s.update(label="❌ Social failed", state="error")
            st.error(f"Social error: {e}")
            st.stop()

    tw = social.get("twitter", "")
    ig = social.get("instagram", "")
    li = social.get("linkedin", "")

    st.markdown(
        '<div class="ce-card">'
        '<div class="ce-card-label">Social Media Posts <span class="ce-badge">structured output</span></div>'
        '<div class="ce-social-label tw">𝕏 Twitter / X</div>'
        f'<div class="ce-social-box">{tw}</div>'
        f'<div class="ce-char">{len(tw)} / 280 chars</div>'
        '<div class="ce-social-label ig">◎ Instagram</div>'
        f'<div class="ce-social-box">{ig}</div>'
        f'<div class="ce-char">{len(ig)} / 2200 chars</div>'
        '<div class="ce-social-label li">in LinkedIn</div>'
        f'<div class="ce-social-box">{li}</div>'
        f'<div class="ce-char">{len(li)} / 700 chars</div>'
        '</div>',
        unsafe_allow_html=True,
    )


# ════════════════════════════════════════════════════════
# VISUAL COLUMN
# ════════════════════════════════════════════════════════
with col_visual:
    st.markdown('<div class="ce-section">🎨 Visual Assets</div>', unsafe_allow_html=True)

    # ── Stage 4: Hero Image (Flux) ────────────────────────────────────────────
    with st.status("Generating hero image with Flux.2 Pro…", expanded=False) as s:
        t0 = time.time()
        try:
            img_bytes, img_prompt_used = generate_image(product, tagline, tone)
            s.update(label=f"✅ Hero image · {round(time.time()-t0,1)}s", state="complete")
        except Exception as e:
            s.update(label="❌ Image generation failed", state="error")
            st.error(f"**Image error:** {e}")
            img_bytes = None

    if img_bytes:
        st.markdown(
            '<div class="ce-card-label" style="margin-bottom:10px;">'
            'Campaign Hero Image <span class="ce-badge ce-badge-flux">Flux.2 Pro</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.image(img_bytes, use_column_width=True)

        with st.expander("🔍 View image prompt"):
            st.markdown(f'<div class="ce-prompt">{img_prompt_used}</div>', unsafe_allow_html=True)

        st.download_button(
            "⬇  Download Hero Image (.png)",
            data=img_bytes,
            file_name=f"{product.replace(' ', '_')}_hero.png",
            mime="image/png",
            use_container_width=True,
        )
    else:
        st.markdown(
            '<div class="ce-card" style="text-align:center;padding:44px 20px;">'
            '<div style="font-size:2.8rem;margin-bottom:12px;">🎨</div>'
            '<div style="color:#2a2f45;font-size:0.84rem;">Image unavailable — check error above</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Stage 5: Video (Wan) ──────────────────────────────────────────────────
    if img_bytes:
        with st.status("Generating video with Wan 2.7… (may take ~2 min)", expanded=False) as s:
            t0 = time.time()
            try:
                video_bytes, motion_prompt_used = generate_video(img_bytes, product, tone)
                s.update(label=f"✅ Video clip · {round(time.time()-t0,1)}s", state="complete")
            except Exception as e:
                s.update(label="❌ Video generation failed", state="error")
                st.error(f"**Video error:** {e}")
                video_bytes = None

        if video_bytes:
            st.markdown(
                '<div class="ce-card-label" style="margin-bottom:10px;">'
                'Promotional Video Clip <span class="ce-badge ce-badge-wan">Wan 2.7</span>'
                '</div>',
                unsafe_allow_html=True,
            )
            st.video(video_bytes)

            with st.expander("🔍 View motion prompt"):
                st.markdown(f'<div class="ce-prompt">{motion_prompt_used}</div>', unsafe_allow_html=True)

            st.download_button(
                "⬇  Download Video Clip (.mp4)",
                data=video_bytes,
                file_name=f"{product.replace(' ', '_')}_clip.mp4",
                mime="video/mp4",
                use_container_width=True,
            )
        else:
            st.markdown(
                '<div class="ce-card" style="text-align:center;padding:44px 20px;">'
                '<div style="font-size:2.8rem;margin-bottom:12px;">🎬</div>'
                '<div style="color:#2a2f45;font-size:0.84rem;">Video unavailable — check error above</div>'
                '</div>',
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<div class="ce-card" style="text-align:center;padding:44px 20px;">'
            '<div style="font-size:2.8rem;margin-bottom:12px;">🎬</div>'
            '<div style="color:#2a2f45;font-size:0.84rem;">Video requires a successful hero image</div>'
            '</div>',
            unsafe_allow_html=True,
        )

# ── Summary bar ────────────────────────────────────────────────────────────────
total_time  = round(time.time() - t_total_start, 1)
assets_done = sum([
    tagline      is not None,
    blog         is not None,
    social       is not None,
    img_bytes    is not None,
    video_bytes  is not None,
])

st.markdown("---")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Time",  f"{total_time}s")
c2.metric("Assets Done", f"{assets_done} / 5")
c3.metric("Product",     product[:16] + ("…" if len(product) > 16 else ""))
c4.metric("Audience",    audience[:16] + ("…" if len(audience) > 16 else ""))
c5.metric("Tone",        tone.capitalize())
