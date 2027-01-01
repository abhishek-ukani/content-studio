"""Prompt compiler injecting Product & Context Bible continuity into ~5s shot prompts."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from providers.base import GenerationBrief
from providers.manual_external import ManualExternalProvider
from services import bible_service


def compile_shot_prompt(
    conn: sqlite3.Connection,
    *,
    target_duration_sec: int,
    action_gesture_notes: str,
    product_id: str | None = None,
    context_profile_id: str | None = None,
    reference_image_path: Path | None = None,
) -> str:
    """Compile a detailed, continuity-rich prompt for external free AI video tools."""
    brand = bible_service.get_brand(conn)
    parts: list[str] = [
        f"[{target_duration_sec}-second vertical 9:16 video shot "
        f"for {brand['name']} ({brand['tagline']})]",
        f"Action, Gesture & Camera: {action_gesture_notes.strip()}",
    ]

    if product_id:
        prod = bible_service.get_product(conn, product_id)
        parts.append(
            f"Product Accuracy: {prod['name']} ({prod['price_label']}). {prod['description_en']}"
        )

    if context_profile_id:
        row = conn.execute(
            "SELECT title, profile_type, continuity_notes FROM context_profiles WHERE id = ?",
            (context_profile_id,),
        ).fetchone()
        if row:
            parts.append(
                f"Continuity ({row['profile_type']} — {row['title']}): {row['continuity_notes']}"
            )

    parts.append(
        "Quality Rules: Natural food texture, smooth realistic human hand/body movement, "
        "consistent lighting, no garbled text on food packaging."
    )
    compiled = "\n".join(parts)

    provider = ManualExternalProvider()
    result = provider.prepare_generation(
        GenerationBrief(
            prompt=compiled,
            reference_image_path=reference_image_path,
            target_duration_sec=target_duration_sec,
            aspect_ratio="9:16",
        )
    )
    return result.ready_prompt


def compile_brand_project_guide(conn: sqlite3.Connection) -> str:
    """Build a ready-to-paste Brand Project Setup Pack for Gemini Gems / ChatGPT / Claude."""
    brand = bible_service.get_brand(conn)
    colors = dict(brand.get("colors", {}))  # type: ignore[arg-type]
    products = bible_service.list_products(conn)
    contexts = bible_service.list_context_profiles(conn)

    lines: list[str] = [
        f"# {brand['name']} ({brand['handle']}) — Visual & Brand Guidelines",
        "",
        "You are the dedicated social media designer for **Thakar Rasoi**.",
        f"- Brand Name: {brand['name']}",
        f"- Tagline: {brand['tagline']}",
        f"- Location: {brand['location']}",
        f"- Order / WhatsApp CTA: {brand['phone_cta']}",
        (
            f"- Brand Palette (use as subtle accents only): "
            f"Cream {colors.get('bg_cream', '#FBF6EC')}, "
            f"Forest Green {colors.get('primary_green', '#1E4D2B')}, "
            f"Terracotta {colors.get('accent_terracotta', '#B84A2F')}, "
            f"Gold {colors.get('gold', '#D4A037')}"
        ),
        "",
        "## Design Rules (CRITICAL — Follow Every Time)",
        "1. **Modern & Minimalist**: Always leave 35-40% clean empty/negative space.",
        "2. **Never Overcrowd**: Do NOT add unrequested food platters, heavy borders, "
        "marigolds, or extra badges. Only include elements requested in the prompt.",
        "3. **Brand Logo**: Use the uploaded Brand Logo file in this Project faithfully without "
        "distorting or redrawing its text. Give it clean breathing room.",
        "4. **Typography**: Keep text minimal (max 1-2 short lines), crisp, and high-contrast.",
        "",
        "## Product Catalog Reference",
    ]
    for p in products:
        lines.append(f"- **{p['name']}** ({p['price_label']}): {p['description_en']}")

    if contexts:
        lines.extend(["", "## Continuity Contexts"])
        for c in contexts:
            lines.append(f"- **{c['title']}** ({c['profile_type']}): {c['continuity_notes']}")

    return "\n".join(lines)
