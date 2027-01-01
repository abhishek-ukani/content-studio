"""Replaceable AI provider interfaces (Constitution Principle III)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GenerationBrief:
    """Structured prompt + continuity package sent to any image/video provider."""

    prompt: str
    reference_image_path: Path | None = None
    target_duration_sec: int = 5
    aspect_ratio: str = "9:16"


@dataclass(frozen=True)
class ProviderResult:
    """Outcome of a provider request (either manual handoff or future API output)."""

    mode: str
    ready_prompt: str
    reference_image_path: str | None = None
    output_path: Path | None = None


class ImageProvider(ABC):
    """Abstract interface for AI image generation providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Human-readable provider identifier."""

    @abstractmethod
    def prepare_generation(self, brief: GenerationBrief) -> ProviderResult:
        """Prepare or execute an image generation request."""


class VideoProvider(ABC):
    """Abstract interface for AI video generation providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Human-readable provider identifier."""

    @abstractmethod
    def prepare_generation(self, brief: GenerationBrief) -> ProviderResult:
        """Prepare or execute a video generation request."""
