"""Pillow (raqm/HarfBuzz) + SVG static creative renderer and video PNG overlay builder."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageOps, features

from core.config import Settings, discover_font_path
from services.templates.definitions import ASPECT_DIMENSIONS, build_frame_svg


def _load_font(lang: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    font_path = discover_font_path(lang)
    if font_path:
        layout = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC
        return ImageFont.truetype(font_path, size=size, layout_engine=layout)
    return ImageFont.load_default()


def _wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
) -> list[str]:
    if not text.strip():
        return []
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def render_static_creative(
    settings: Settings,
    *,
    template_id: str,
    aspect_ratio: str,
    slot_values: dict[str, str],
    brand_colors: dict[str, str],
    brand_name: str,
    phone_cta: str,
    source_image_path: Path | None,
    output_path: Path,
) -> tuple[int, int, list[str]]:
    """Render a static creative to output_path without mutating source_image_path."""
    width, height = ASPECT_DIMENSIONS.get(aspect_ratio, (1080, 1080))
    svg_str = build_frame_svg(
        template_id,
        width,
        height,
        bg_cream=brand_colors.get("bg_cream", "#FBF6EC"),
        primary_green=brand_colors.get("primary_green", "#1E4D2B"),
        accent_terracotta=brand_colors.get("accent_terracotta", "#B84A2F"),
        gold=brand_colors.get("gold", "#D4A037"),
    )
    png_bytes = cairosvg.svg2png(bytestring=svg_str.encode("utf-8"))
    canvas = Image.open(BytesIO(png_bytes)).convert("RGBA")

    # Composite immutable source image inside safe central region if provided
    if source_image_path and source_image_path.is_file():
        with Image.open(source_image_path) as src:
            photo = ImageOps.exif_transpose(src).convert("RGBA")
        if template_id == "highlight_cover":
            box = int(min(width, height) * 0.44)
            fitted = ImageOps.fit(photo, (box, box))
            canvas.paste(fitted, ((width - box) // 2, int(height * 0.24)), fitted)
        else:
            box_w = int(width * 0.78)
            box_h = int(height * 0.38)
            fitted = ImageOps.fit(photo, (box_w, box_h))
            canvas.paste(fitted, ((width - box_w) // 2, int(height * 0.22)), fitted)

    draw = ImageDraw.Draw(canvas)
    lang = slot_values.get("language", "gu")
    headline = slot_values.get("headline", brand_name)
    subheadline = slot_values.get("subheadline", "")
    price_label = slot_values.get("price_label", "")
    cta_text = slot_values.get("cta_text", f"Order / WhatsApp: {phone_cta}")

    warnings: list[str] = []
    safe_w = int(width * 0.80)

    # Header text
    h_font = _load_font(lang, 50)
    h_lines = _wrap_text(draw, headline, h_font, safe_w)
    if len(h_lines) > 2:
        warnings.append("Headline wrapped beyond 2 lines; consider shortening.")
    y = 66 if template_id != "highlight_cover" else int(height * 0.74)
    for line in h_lines[:3]:
        bbox = draw.textbbox((0, 0), line, font=h_font)
        tw = bbox[2] - bbox[0]
        draw.text(((width - tw) // 2, y), line, font=h_font, fill="#FFFFFF")
        y += (bbox[3] - bbox[1]) + 10

    # Subheadline & Price in lower body
    if template_id != "highlight_cover":
        body_y = int(height * 0.64)
        if subheadline:
            s_font = _load_font(lang, 36)
            for line in _wrap_text(draw, subheadline, s_font, safe_w)[:3]:
                bbox = draw.textbbox((0, 0), line, font=s_font)
                tw = bbox[2] - bbox[0]
                draw.text(((width - tw) // 2, body_y), line, font=s_font, fill="#2B2118")
                body_y += (bbox[3] - bbox[1]) + 10

        if price_label:
            p_font = _load_font("en", 40)
            p_lines = _wrap_text(draw, price_label, p_font, safe_w)
            for line in p_lines[:2]:
                bbox = draw.textbbox((0, 0), line, font=p_font)
                tw = bbox[2] - bbox[0]
                draw.text(((width - tw) // 2, body_y + 12), line, font=p_font, fill="#B84A2F")
                body_y += (bbox[3] - bbox[1]) + 8

        # Footer CTA
        c_font = _load_font(lang, 34)
        bbox = draw.textbbox((0, 0), cta_text, font=c_font)
        tw = bbox[2] - bbox[0]
        draw.text(
            ((width - tw) // 2, int(height - 36 - height * 0.08)),
            cta_text,
            font=c_font,
            fill="#FBF6EC",
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output_path, format="PNG")
    return width, height, warnings


def render_reel_overlay_png(
    *,
    width: int = 1080,
    height: int = 1920,
    title_top: str = "",
    title_accent: str = "",
    lang: str = "en",
    watermark_text: str = "",
    output_path: Path,
) -> Path:
    """Render a transparent 1080x1920 RGBA overlay for FFmpeg compositing."""
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    safe_w = int(width * 0.84)

    y = int(height * 0.16)
    if title_top.strip():
        top_font = _load_font(lang, 56)
        for line in _wrap_text(draw, title_top, top_font, safe_w)[:2]:
            bbox = draw.textbbox((0, 0), line, font=top_font)
            tw = bbox[2] - bbox[0]
            draw.text(((width - tw) // 2 + 2, y + 2), line, font=top_font, fill=(0, 0, 0, 180))
            draw.text(((width - tw) // 2, y), line, font=top_font, fill=(255, 255, 255, 255))
            y += (bbox[3] - bbox[1]) + 12

    if title_accent.strip():
        acc_font = _load_font(lang, 78)
        for line in _wrap_text(draw, title_accent, acc_font, safe_w)[:2]:
            bbox = draw.textbbox((0, 0), line, font=acc_font)
            tw = bbox[2] - bbox[0]
            draw.text(((width - tw) // 2 + 3, y + 3), line, font=acc_font, fill=(0, 0, 0, 200))
            draw.text(((width - tw) // 2, y), line, font=acc_font, fill=(245, 196, 60, 255))
            y += (bbox[3] - bbox[1]) + 14

    if watermark_text.strip():
        wm_font = _load_font("en", 34)
        bbox = draw.textbbox((0, 0), watermark_text, font=wm_font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        wx = (width - tw) // 2
        wy = int(height * 0.88)
        draw.rounded_rectangle(
            [wx - 24, wy - 12, wx + tw + 24, wy + th + 16],
            radius=20,
            fill=(30, 77, 43, 210),
            outline=(212, 160, 55, 255),
            width=3,
        )
        draw.text((wx, wy), watermark_text, font=wm_font, fill=(251, 246, 236, 255))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    overlay.save(output_path, format="PNG")
    return output_path


def overlay_logo_on_image(
    *,
    base_image_path: Path,
    logo_image_path: Path,
    output_path: Path,
    position: str = "top_left",
) -> tuple[int, int]:
    """Composite a crisp brand PNG logo onto an uploaded banner without mutating originals."""
    with Image.open(base_image_path) as base_src:
        canvas = ImageOps.exif_transpose(base_src).convert("RGBA")
    with Image.open(logo_image_path) as logo_src:
        logo = ImageOps.exif_transpose(logo_src).convert("RGBA")

    w, h = canvas.size
    target_logo_w = max(80, int(w * 0.14))
    ratio = target_logo_w / max(1, logo.width)
    target_logo_h = max(1, int(logo.height * ratio))
    logo_resized = logo.resize((target_logo_w, target_logo_h), Image.Resampling.LANCZOS)

    pad = max(24, int(w * 0.04))
    if position == "top_center":
        x, y = (w - target_logo_w) // 2, pad
    elif position == "top_right":
        x, y = w - target_logo_w - pad, pad
    elif position == "bottom_right":
        x, y = w - target_logo_w - pad, h - target_logo_h - pad
    else:  # top_left
        x, y = pad, pad

    canvas.paste(logo_resized, (x, y), logo_resized)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output_path, format="PNG")
    return w, h
