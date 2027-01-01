"""Declarative template definitions & SVG frame builders for Static Creative Studio."""

from __future__ import annotations

from dataclasses import dataclass

ASPECT_DIMENSIONS: dict[str, tuple[int, int]] = {
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
    "9:16": (1080, 1920),
}


@dataclass(frozen=True)
class TemplateSpec:
    id: str
    name: str
    description: str
    default_aspect: str
    slots: tuple[str, ...]


TEMPLATES: dict[str, TemplateSpec] = {
    "product_poster": TemplateSpec(
        id="product_poster",
        name="Thakar Rasoi Product / Price Poster",
        description=(
            "Warm cream & forest-green poster with dish photo, "
            "trilingual title, price badge, and order CTA."
        ),
        default_aspect="4:5",
        slots=("headline", "subheadline", "price_label", "cta_text", "language"),
    ),
    "festival_wish": TemplateSpec(
        id="festival_wish",
        name="Festival Greeting Banner",
        description=(
            "Festive terracotta & gold border frame for "
            "Gujarati/Hindi/English festival wishes."
        ),
        default_aspect="1:1",
        slots=("headline", "subheadline", "cta_text", "language"),
    ),
    "highlight_cover": TemplateSpec(
        id="highlight_cover",
        name="Instagram Story Highlight Cover",
        description="Centered circular badge with bold icon/dish focus and short category label.",
        default_aspect="1:1",
        slots=("headline", "language"),
    ),
    "review_card": TemplateSpec(
        id="review_card",
        name="Customer Review / Social Proof Card",
        description="Warm parchment quote card highlighting customer feedback and dish photo.",
        default_aspect="4:5",
        slots=("headline", "subheadline", "cta_text", "language"),
    ),
}


def build_frame_svg(
    template_id: str,
    width: int,
    height: int,
    *,
    bg_cream: str = "#FBF6EC",
    primary_green: str = "#1E4D2B",
    accent_terracotta: str = "#B84A2F",
    gold: str = "#D4A037",
) -> str:
    """Generate an SVG decorative background/border frame for the given template."""
    pad = 36
    if template_id == "highlight_cover":
        cx, cy = width // 2, height // 2
        r = int(min(width, height) * 0.36)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
            f'<rect width="100%" height="100%" fill="{primary_green}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r + 18}" '
            f'fill="none" stroke="{gold}" stroke-width="10"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{bg_cream}"/>'
            f"</svg>"
        )

    header_h = int(height * 0.14)
    footer_h = int(height * 0.11)
    accent = accent_terracotta if template_id == "festival_wish" else primary_green
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
        f'<rect width="100%" height="100%" fill="{bg_cream}"/>'
        f'<rect x="{pad}" y="{pad}" width="{width - 2*pad}" height="{height - 2*pad}" '
        f'rx="28" fill="none" stroke="{gold}" stroke-width="6"/>'
        f'<rect x="{pad}" y="{pad}" width="{width - 2*pad}" height="{header_h}" '
        f'rx="28" fill="{accent}"/>'
        f'<rect x="{pad}" y="{height - pad - footer_h}" '
        f'width="{width - 2 * pad}" height="{footer_h}" '
        f'rx="22" fill="{primary_green}"/>'
        f"</svg>"
    )
