<!--
Sync Impact Report:
- Version change: 1.1.0 -> 2.0.0 (MAJOR: shifted to Chat-First Creative Direction + Local Media Assembly; removed React frontend and online LLM API integration)
- Modified principles:
  - II. Hybrid AI Workflow -> Chat-First Creative Direction & External Free Tools (no in-app LLM API keys)
  - III. Provider Independence -> External Tool Independence
  - VII. Modular Architecture -> Simplified local Python media/bible services without frontend or LLM client
  - XIII. Context-Preserving, Shot-Based Production -> Emphasized Idea/Script -> Character -> Scene Reference Images -> Detailed Shot Prompts (movement, gestures, background, camera motion)
- Removed: React/TypeScript frontend, online LLM API key configuration, multi-page web UI requirements
-->

# FoodIQ Content Studio Constitution

**Project Vision**: Build a sustainable, local-first, chat-directed content production system for FoodIQ (`@thakar_rasoi`) that pairs interactive AI creative direction in chat (idea, script, character sheets, scene start-frames, and detailed shot prompts) with local Python/Pillow/FFmpeg media assembly at zero mandatory subscription cost.

## Core Principles

### I. Zero Mandatory Subscription Cost

The platform MUST prefer free and open-source software (FOSS) across every layer of the stack. Core workflows MUST NOT depend on paid AI APIs, recurring SaaS subscriptions, or paid generation credits. Any optional paid or cloud-based capability MUST remain strictly opt-in and disabled by default.

*Rationale*: A small family team producing year-round content requires predictable, zero-baseline operating costs so production never stalls due to subscription renewals or credit exhaustion.

### II. Chat-First Creative Direction & External Free Tools

Creative ideation, viral reel breakdown, script writing, character design, scene start-frame prompts, and detailed ~5-second shot prompts (body movement, gestures, background, and camera motion) MUST happen interactively in chat rather than through in-app LLM API integrations or web forms. External free AI image/video tools (such as Google Flow / Veo) generate the raw media, which then feeds into the local rendering and FFmpeg assembly pipeline.

*Rationale*: Direct chat collaboration produces sharper, script-driven, non-generic prompts with zero API key setup or LLM costs.

### III. External Tool Independence

Generated media assets and local rendering pipelines (Pillow/SVG and FFmpeg) MUST remain decoupled from any specific external AI generator. Swapping Google Flow for another image/video generator MUST NOT require changes to local storage, overlays, or FFmpeg assembly.

*Rationale*: The AI tooling landscape evolves rapidly; decoupling external generators from local assembly protects long-term maintainability.

### IV. Human-in-the-Loop

All AI-generated assets MUST enter a pending review state before use in final creatives or exports. Users MUST be able to inspect, approve, reject, annotate, and trigger regeneration of AI-generated assets. Automated pipelines MUST NOT publish or finalize unapproved AI outputs.

*Rationale*: Family brand quality, food accuracy, and cultural appropriateness require human editorial judgment at every creative step.

### V. Local-First Architecture

All media assets, project metadata, templates, rendered outputs, and databases MUST reside and operate locally on the user's workstation without requiring cloud storage, remote databases, or internet connectivity for core editing and rendering.

*Rationale*: Local-first execution guarantees data ownership, privacy, offline reliability, and zero cloud hosting fees.

### VI. Resource Efficiency

The application MUST run reliably on a workstation with 16 GB system RAM and an NVIDIA GPU with 4 GB VRAM. The core platform MUST NOT require large local AI models to start or operate. Background rendering and media processing jobs MUST bound memory and concurrency to prevent system starvation.

*Rationale*: Hardware constraints on the target family workstation are fixed; respecting strict memory and VRAM budgets keeps the tool responsive during daily use.

### VII. Modular Architecture

The codebase MUST maintain clear module boundaries separating: content planning (365-day cadence), product and context management, asset management, prompt management, image generation, shot-based video generation, template rendering, and export. Modules MUST communicate through explicit contracts or service interfaces rather than shared mutable global state.

*Rationale*: Strict separation of concerns allows each subsystem to be tested, replaced, or upgraded independently without cascading regressions.

### VIII. Reusable Creative Templates

Static creatives (product photos, promotional banners, festival posts) and short video formats MUST receive equal first-class support through declarative, configurable templates. Templates MUST separate layout, styling, and variable content slots (product details, offers, multilingual copy) so family members can produce consistent daily creatives rapidly without manual redesign.

*Rationale*: Reusable templates make daily static posts fast and effortless, sustaining the 365-day publishing rhythm between multi-day reel builds.

### IX. Multilingual Support

The platform MUST provide first-class support for Gujarati, Hindi, and English across content planning, template text slots, UI inputs, and media rendering. Image and video rendering pipelines MUST use UTF-8 text handling and shaping-capable font rendering so Indic scripts (Gujarati and Devanagari) render without missing glyphs or broken ligatures.

*Rationale*: FoodIQ serves diverse regional audiences; accurate Gujarati, Hindi, and English typography is a core product requirement, not an afterthought.

### X. Media Preservation

Original photographs, source videos, and raw AI-generated assets MUST be treated as immutable. Editing, cropping, compositing, transcoding, and rendering operations MUST write new derived files or non-destructive project instructions and MUST NEVER overwrite original source media.

*Rationale*: Source photography and approved generations are irreplaceable creative assets; non-destructive workflows eliminate accidental data loss.

### XI. Quality and Testing

All modules MUST follow maintainable coding practices, enforce clear module boundaries, include automated tests for core logic and rendering pipelines, and maintain documented workflows. Breaking changes to internal contracts or schemas MUST include corresponding test updates and migration notes.

*Rationale*: Disciplined engineering practices keep a solo or small-team codebase safe to evolve over years of seasonal campaigns.

### XII. No Premature Complexity

The team MUST deliver a working Minimum Viable Product (MVP) prioritizing consistent, shippable daily content over cinematic perfection or complex editing suites. Core planning, product context, image/banner templating, shot-based prompt workflows, and local export MUST work reliably before introducing advanced automation or optional local AI model orchestration.

*Rationale*: Consistent daily presence and iterative audience learning matter more than over-engineered features; shipping a reliable core early delivers immediate value.

### XIII. Context-Preserving, Shot-Based Production

The platform MUST maintain a persistent local Product and Context Bible (product information, brand assets, reference photos, character profiles, scene descriptions, and continuity notes). Every reel MUST follow a structured four-stage workflow: (1) discuss viral/Instagram reference & lock the script, (2) generate consistent character reference(s), (3) generate scene start-frame images, and (4) craft detailed ~5-second shot prompts specifying body movement, gestures, facial expressions, background details, lighting, and camera angles/motion before local FFmpeg assembly.

*Rationale*: Generic one-line prompts fail to capture story and continuity; locking script, character, and scene frames first yields consistent, high-retention reels.

### XIV. Daily Cadence & Multi-Member Asynchronous Collaboration

The platform MUST support a 365-day alternating content calendar (interleaving static images, banners, festival creatives, and reels) and lightweight multi-member, multi-day shot tracking for a small family team (~5 members). Each member MUST be able to track their assigned reel/account thread, see today's pending shot or creative, and continue across daily free-tier credit resets without losing context.

*Rationale*: Distributing shot-by-shot generation across family members' free accounts over multiple days yields steady weekly reel output at zero cost while preventing coordination chaos.

## Technical Architecture & Stack Standards

- **Backend & Local Tooling**: Python MUST be used for the local media orchestration, Product/Context Bible, Pillow/SVG template rendering, and FFmpeg reel assembly. No web frontend or online LLM API client is required.
- **Database**: SQLite MUST be used for local project metadata, product catalog, content calendar, shot states, and review states. Schema changes MUST use versioned migrations.
- **Image Processing**: Pillow and SVG MUST be used for programmatic image composition, resizing, and template-based creative rendering, with proper HarfBuzz/Raqm-capable text shaping verified for Gujarati and Hindi fonts.
- **Video Processing**: FFmpeg MUST be used via explicit, bounded subprocess invocations for assembling approved short clips (~5s shots), overlaying multilingual titles/watermarks, mixing audio, and exporting 1080x1920 vertical reels.
- **Storage Layout**: Source media, product reference images, generated shot variants, rendered exports, and database files MUST be organized in predictable local workspace directories with relative references stored in SQLite for portability.

## Security, Performance & User Experience Standards

- **Local Security & Privacy**: All file paths MUST be validated against configured workspace roots to prevent directory traversal. No third-party LLM API keys are required or stored in `.env`.
- **Performance & Resource Guardrails**: Heavy image and video rendering tasks MUST execute with bounded worker concurrency (defaulting to sequential execution suited to 16 GB RAM / 4 GB VRAM).
- **Workflow Experience**: Creative direction, script refinement, and detailed prompt crafting happen directly in chat with the AI assistant; local scripts/services handle deterministic branding, Gujarati/Hindi/English text rendering, and watermark-free `.mp4` export.

## Development Workflow & Quality Gates

- **Testing Discipline**: Backend services, provider adapters, template renderers, shot assembly pipelines, and media preservation invariants MUST have automated unit and integration tests (`pytest`). Frontend state logic and critical UI flows MUST have automated tests.
- **Code Quality Gates**: Python code MUST pass formatting, linting, and static type checks before merge; TypeScript code MUST pass `tsc` type-checking and linting without errors.
- **Incremental Delivery**: Every feature MUST be scoped to preserve a working local application at the end of each milestone, prioritizing MVP completeness over speculative abstractions.
- **Documentation**: Setup steps, system dependencies (such as FFmpeg and required Gujarati/Hindi/English fonts), and family user workflows MUST be documented alongside the codebase.

## Governance

This Constitution supersedes all ad-hoc technical decisions, implementation shortcuts, and conflicting project practices within **FoodIQ Content Studio**.

- **Amendment Procedure**: Any change to Core Principles, stack standards, or non-negotiable constraints MUST be proposed as a documented amendment explaining the motivation, affected modules, and migration impact, and MUST be approved by the project maintainers before implementation.
- **Versioning Policy**: Constitution versions follow semantic versioning (`MAJOR.MINOR.PATCH`):
  - `MAJOR`: Backward-incompatible principle removals, redefinitions, or stack replacements.
  - `MINOR`: New principles, new governance sections, or materially expanded requirements.
  - `PATCH`: Clarifications, wording refinements, or non-semantic fixes.
- **Compliance Review**: All feature specifications, implementation plans, and pull requests MUST verify compliance with this Constitution; any intentional exception MUST be explicitly documented and justified in the corresponding plan.

**Version**: 1.1.0 | **Ratified**: 2027-01-01 | **Last Amended**: 2027-01-01
