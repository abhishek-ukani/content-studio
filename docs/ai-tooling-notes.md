# AI Video & Image Tooling Notes (Zero-Cost Strategy)

> **Purpose:** Practical evaluation of free external AI tools for **FoodIQ Content Studio** (`@thakar_rasoi`), aligned with **Principle I (Zero Mandatory Subscription Cost)** and **Principle XIV (5-Member Daily Credit Strategy)**.

---

## 1. Comparison of User-Considered Video Tools

| Tool | Free Tier Allowance | Watermark? | Fit for FoodIQ (`@thakar_rasoi`) | Notes & Caveats |
| :--- | :--- | :--- | :--- | :--- |
| **Google Veo (via Google Flow)** (`flow.google.com` / `deepmind.google/models/veo/`) | **50 free credits/day** per Google account (refreshes daily, no rollover; ~10 credits/clip on Veo 3.1 Lite) | No forced editor watermark | **Best Primary Video Tool** | Fits 5 family Google accounts cleanly (~5s–8s shots). In India, peak evening hours may occasionally pause free video generation—generate during morning/afternoon slots. |
| **Krea AI** (`krea.ai/features/ai-video-generator`) | **100 free compute units/day** (refreshes daily) | No forced platform watermark | **Better for Keyframe Images than Video** | Video models consume heavy units (100/day is tight for video). **Important:** Krea's free tier is non-commercial under its terms; check licensing before using for business ads. |
| **VEED.io** (`veed.io/tools/ai-video`) | Heavily capped (~50 AI credits/month, 720p export cap) | **Yes — permanent VEED watermark** | **Skip for Free Production** | Watermarked 720p exports hurt brand trust. **FoodIQ Content Studio** handles merging, captions, and overlays locally via **FFmpeg + Pillow/SVG** at 1080p with zero watermark. |
| **Higgsfield AI** (`higgsfield.ai`) | Trial-only (**0 recurring monthly credits**, one-time starter credits) | **Can add Higgsfield watermark on free tier** | **Reference Guide Only** | Useful as a roundup/guide for free image models (*Nano Banana*, *FLUX*), but Higgsfield's own free plan is a one-time trial rather than a sustainable daily free tier. |

---

## 2. Recommended Free Workflow Split

1. **Keyframe / Reference Images & Static Backgrounds:** Generate/prepare in **Google Flow (image tools)** or real smartphone photos of Thakar Rasoi dishes.
2. **~5-Second Video Shots:** Generate shot-by-shot in **Google Flow (Veo)** using 5 family Google accounts (1 reel thread per account across days to preserve context).
3. **Final Assembly, Branding & Captions:** Assemble locally in **FoodIQ Content Studio (FFmpeg + Pillow/SVG)**—zero watermarks, full Gujarati/Hindi/English font control, and exact `@thakar_rasoi` branding.
