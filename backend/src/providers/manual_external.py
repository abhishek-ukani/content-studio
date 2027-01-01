"""Default zero-cost manual external AI workflow provider."""

from __future__ import annotations

from providers.base import GenerationBrief, ImageProvider, ProviderResult, VideoProvider


class ManualExternalProvider(ImageProvider, VideoProvider):
    """Packages structured prompts & reference images for external free AI web tools."""

    @property
    def provider_name(self) -> str:
        return "manual_external"

    def prepare_generation(self, brief: GenerationBrief) -> ProviderResult:
        ref = str(brief.reference_image_path) if brief.reference_image_path else None
        return ProviderResult(
            mode="manual_external",
            ready_prompt=brief.prompt,
            reference_image_path=ref,
            output_path=None,
        )
