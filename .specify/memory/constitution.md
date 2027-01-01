<!--
Sync Impact Report:
- Version change: 1.0.0 -> 1.1.0 (MINOR: added Principles XIII-XIV and expanded context/cadence guidance)
- Modified principles:
  - VII. Modular Architecture (added Product/Context Bible and 365-day cadence planning boundaries)
  - VIII. Reusable Creative Templates (clarified equal priority for static images, banners, festival creatives, and reels)
  - XII. No Premature Complexity (prioritized consistent daily shippable output over cinematic complexity)
- Added principles:
  - XIII. Context-Preserving, Shot-Based Production
  - XIV. Daily Cadence & Multi-Member Asynchronous Collaboration
- Added sections: None
- Removed sections: None
- Follow-up TODOs: None
-->

# FoodIQ Content Studio Constitution

**Project Vision**: Build a sustainable, local-first, AI-assisted content production system for FoodIQ that enables a small family team to maintain a consistent 365-day social media presence—producing daily images, promotional banners, festival creatives, and short shot-based reels at zero mandatory subscription cost.

## Core Principles

### I. Zero Mandatory Subscription Cost

The platform MUST prefer free and open-source software (FOSS) across every layer of the stack. Core workflows MUST NOT depend on paid AI APIs, recurring SaaS subscriptions, or paid generation credits. Any optional paid or cloud-based capability MUST remain strictly opt-in and disabled by default.

*Rationale*: A small family team producing year-round content requires predictable, zero-baseline operating costs so production never stalls due to subscription renewals or credit exhaustion.

### II. Hybrid AI Workflow

The system MUST support three complementary AI generation modes: (1) manual generation via external AI websites with structured prompt copy/export and asset import, (2) optional official provider APIs when configured by the user, and (3) local automation where hardware permits. All three modes MUST feed into the same asset review and project pipeline.

*Rationale*: Combining manual web tools, optional APIs, and local execution maximizes creative flexibility while preserving zero mandatory cost.

### III. Provider Independence

AI image and video generation providers MUST sit behind well-defined, replaceable adapter interfaces. Adding, swapping, or disabling an AI provider MUST NOT require changes to core domain logic, project data schemas, or rendering pipelines.

*Rationale*: The AI tooling landscape evolves rapidly; decoupling providers from core workflows prevents vendor lock-in and protects long-term maintainability.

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

The platform MUST maintain a persistent local Product and Context Bible (product information, brand assets, reference photos, character profiles, scene descriptions, and continuity notes) that feeds both static creatives and video workflows. Video production MUST decompose scripts into discrete short shots (e.g., ~5 seconds each) with keyframe/character reference images and detailed micro-prompts (gestures, movement, camera, lighting) before final local assembly.

*Rationale*: Free AI video tools lose detail and continuity on one-shot full-reel prompts; decomposing reels into context-anchored ~5-second shots preserves visual consistency and enables incremental generation.

### XIV. Daily Cadence & Multi-Member Asynchronous Collaboration

The platform MUST support a 365-day alternating content calendar (interleaving static images, banners, festival creatives, and reels) and lightweight multi-member, multi-day shot tracking for a small family team (~5 members). Each member MUST be able to track their assigned reel/account thread, see today's pending shot or creative, and continue across daily free-tier credit resets without losing context.

*Rationale*: Distributing shot-by-shot generation across family members' free accounts over multiple days yields steady weekly reel output at zero cost while preventing coordination chaos.

## Technical Architecture & Stack Standards

- **Backend**: Python MUST be used for the backend API, media orchestration, prompt/template services, and local file management.
- **Frontend**: React with TypeScript MUST be used for the web UI, with strict type checking enabled (`strict: true`) and clear separation between UI components and API client state.
- **Database**: SQLite MUST be used as the initial relational database for project metadata, product catalog, content calendar, shot states, prompt history, and review states. Schema changes MUST use versioned migrations.
- **Image Processing**: Pillow and SVG MUST be used for programmatic image composition, resizing, and template-based creative rendering, with proper HarfBuzz/Raqm-capable text shaping verified for Gujarati and Hindi fonts.
- **Video Processing**: FFmpeg MUST be used via explicit, bounded subprocess invocations for assembling approved short clips (~5s shots), adding transitions, overlaying multilingual captions/branding, mixing audio, and exporting platform-ready reels.
- **Storage Layout**: Source media, product reference images, generated shot variants, rendered exports, and database files MUST be organized in predictable local workspace directories with relative references stored in SQLite for portability.

## Security, Performance & User Experience Standards

- **Local Security & Privacy**: The backend MUST bind to `localhost` by default and validate all file paths against configured workspace roots to prevent directory traversal. Optional external AI provider API keys MUST be stored in local environment configuration or OS-appropriate secret storage, MUST NEVER be committed to version control, and MUST NEVER be exposed to the frontend bundle or logs.
- **Performance & Resource Guardrails**: Heavy image and video rendering tasks MUST execute asynchronously with bounded worker concurrency (defaulting to sequential or low-parallelism execution suited to 16 GB RAM / 4 GB VRAM) and MUST surface progress and cancellation states to the UI.
- **User Experience**: The UI MUST be clean, modern, and intuitive for non-technical family members, featuring a clear "Today's Queue" view, lightweight member profiles/filters (no heavy enterprise auth), one-click prompt and reference-image packaging for external free AI tools, and simple drag-and-drop import back into shot slots. Destructive actions (such as deleting derived renders or archiving projects) MUST require explicit confirmation.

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
