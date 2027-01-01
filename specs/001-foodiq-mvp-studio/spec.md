# Feature Specification: FoodIQ Content Studio MVP

**Feature Branch**: `001-foodiq-mvp-studio`

**Created**: 2027-01-01

**Status**: Draft

**Input**: User description: "Build the MVP for FoodIQ Content Studio (seeded with Thakar Rasoi's brand, catalog, and trilingual Gujarati/Hindi/English workflow): 1. Product & Context Bible: Manage FoodIQ/Thakar Rasoi brand assets, products/prices, delivery areas, reference photos, characters, and continuity notes. 2. 365-Day Content Calendar & Today's Queue: Plan daily alternating content (static product/offer posts, festival creatives, memes, and short reels) so at least 1 approved post is ready each day. 3. Static Creative Studio (Pillow + SVG): Reusable templates for Thakar Rasoi product/price posters, festival wishes, Story Highlight covers, and review cards with Gujarati/Hindi/English text rendering and non-destructive export. 4. Shot-by-Shot Reel Planner & 5-Member Tracker: Break reel ideas into ~5-second shots with detailed gesture/scene/reference-image prompts, one-click prompt copy for external free AI tools (like Google Flow), drag-and-drop clip import, human approve/reject/regenerate review, and multi-day/5-member assignment tracking. 5. Local FFmpeg Reel Assembler: Merge approved ~5s clips with title/meme overlays, persistent bottom-center logo watermark, background audio, and 1080p vertical (9:16) export without overwriting source media."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Product & Context Bible (Priority: P1)

A family team member opens FoodIQ Content Studio and sees Thakar Rasoi's brand identity, product catalog (Thalis, Bhakhri, Thepla, Farsan, Masala Chhas with prices and selling points), Ahmedabad delivery areas, contact details, and reusable character/scene continuity notes already seeded and editable in one place. They can add new dishes, upload real food reference photos, update prices, and define visual/character notes so every static post and AI video prompt stays accurate and on-brand.

**Why this priority**: All downstream static creatives, captions, and AI video shot prompts depend on accurate, persistent product and brand context. Without a central Context Bible, prompts drift and product details must be re-typed every day.

**Independent Test**: Can be fully tested by launching the application, viewing the pre-seeded Thakar Rasoi brand profile and products, adding a new product with a reference photo and Gujarati/Hindi/English description, and verifying the original uploaded photo remains untouched while the new product is immediately selectable in templates and shot planners.

**Acceptance Scenarios**:

1. **Given** a fresh installation of the studio, **When** a family member opens the Product & Context Bible, **Then** Thakar Rasoi's brand profile (tagline *"ghar se dil tak"*, contact `9265832715`, color palette, delivery areas) and core catalog items (Thali tiers, Kathiyawadi Bhakhri, Kathiyawadi Thepla, Farsan, Masala Chhas) are visible and editable.
2. **Given** a user uploads a real dish photograph to a product entry, **When** the photo is saved, **Then** the original source image is preserved unchanged in local storage and linked to that product as a reusable reference asset.
3. **Given** a user creates a character or scene continuity profile (e.g., home kitchen setting, chef attire, serving style), **When** they create a new reel shot or static post referencing that profile, **Then** the continuity details are automatically available to include without re-typing.

---

### User Story 2 - 365-Day Content Calendar & Today's Queue (Priority: P1)

A family member opens the home screen ("Today's Queue") to immediately see what content is scheduled for today, which items are ready to post, and which items still need review or generation. They can browse a 365-day calendar pre-populated with alternating daily slots (static product/offer posts, festival creatives, meme posts, and multi-day reels) so the family maintains at least one upload every day of the year without guessing what to post next.

**Why this priority**: Consistency (at least one upload per day, 365 days a year) is the core business goal. A clear daily queue prevents missed days and keeps non-technical family members focused on today's actionable tasks.

**Independent Test**: Can be fully tested by opening Today's Queue, viewing today's scheduled slot alongside upcoming festival dates, creating or assigning a content item to a calendar date, marking an item as approved/published, and verifying the calendar reflects daily coverage gaps and readiness status.

**Acceptance Scenarios**:

1. **Given** the 365-day calendar is initialized, **When** a user views Today's Queue, **Then** they see today's scheduled content slot, its current status (e.g., Planned, Needs Assets, Pending Review, Ready to Post, Published), and any unfulfilled days in the upcoming 7-day window.
2. **Given** a user plans a week of alternating formats (e.g., Static Product Poster on Day 1, Meme/Review Card on Day 2, Festival Creative on Day 3, Reel on Day 4), **When** they view the calendar, **Then** each day displays its assigned format, target language(s), and responsible family member.
3. **Given** an item has unapproved AI-generated assets, **When** a user attempts to mark the calendar item as Ready to Post, **Then** the system blocks finalization until all required assets are explicitly approved.

---

### User Story 3 - Static Creative Studio (Priority: P2)

A family member selects a reusable visual template (product/price poster, festival wish, Story Highlight cover, or customer review card), picks a Thakar Rasoi product or custom message in Gujarati, Hindi, or English, attaches a real food photo or background image, previews the rendered creative, and exports a crisp social-media-ready image without overwriting any original photos.

**Why this priority**: Static images, banners, and festival posts carry the majority of daily uploads between multi-day reel builds and require fast, zero-AI-credit turnaround for non-technical users.

**Independent Test**: Can be fully tested by selecting a product poster template, choosing "Kathiyawadi Thepla", entering Gujarati and English text, previewing the rendered output with proper Gujarati script shaping, and exporting a new image file while verifying the source food photo is unmodified.

**Acceptance Scenarios**:

1. **Given** a user selects a Product/Price Poster template and picks a seeded product, **When** the template loads, **Then** the product name, price, selling points, Thakar Rasoi branding, and `9265832715` call-to-action populate automatically into editable text slots.
2. **Given** a user enters Gujarati (`નૂતન વર્ષાભિનંદન`, `ફરસાણ`), Hindi/Devanagari, and English text into a template, **When** the creative is rendered for preview and export, **Then** all Indic characters, vowel signs, and conjuncts render accurately without missing glyphs or broken ligatures.
3. **Given** a user generates a Story Highlight cover set or festival banner and exports it, **When** the export completes, **Then** a new derived image file is saved to the exports folder in the requested aspect ratio (e.g., 1:1, 4:5, or 9:16) and the original source photo remains untouched.

---

### User Story 4 - Shot-by-Shot Reel Planner & 5-Member Tracker (Priority: P2)

A family member creates a reel project from an idea or preset formula (such as a 3-clip festival montage, 1-clip looping meme, or real-photo VFX reveal), breaks the script into ~5-second shots with detailed gesture, movement, camera, lighting, and reference-image prompts, and assigns the reel to one of the 5 family members. Each member sees their assigned shot for today, copies the complete context-rich prompt in one click to paste into an external free AI video tool (such as Google Flow), drags and drops the generated ~5-second clip back into the shot slot, and reviews it (Approve, Reject with notes, or Regenerate).

**Why this priority**: Breaking reels into ~5-second context-anchored shots and coordinating 5 family members across daily free-tier credit resets is the core mechanism that enables 4–5 reels per week at zero subscription cost.

**Independent Test**: Can be fully tested by creating a 3-shot reel assigned to Member 1, copying Shot 1's context-enriched prompt, importing a ~5-second video file into Shot 1, rejecting it with a note, importing a replacement clip, approving all 3 shots, and verifying all imported raw clips remain preserved alongside their review states.

**Acceptance Scenarios**:

1. **Given** a user creates a new reel project and adds three ~5-second shots, **When** they link a product, character profile, and reference image from the Context Bible, **Then** each shot's generated prompt automatically includes the continuity details (subject, gesture, movement, camera angle, lighting, and food accuracy notes).
2. **Given** a family member filters Today's Queue by their member profile, **When** they open their assigned reel, **Then** they see the exact shot due next, can copy the full structured prompt and download/view its reference image in one click, and can mark the shot as waiting for the next day's free credit reset.
3. **Given** a user drags and drops a generated ~5-second video clip into a shot slot, **When** the clip is imported, **Then** it enters a Pending Review state where the user can preview it, approve it, or reject it with feedback while keeping the imported clip preserved non-destructively.

---

### User Story 5 - Local Vertical Reel Assembler & Export (Priority: P3)

Once all shots in a reel project are approved, a family member opens the assembler, arranges or confirms the shot sequence, optionally adds a top/center title or meme text overlay (in Gujarati, Hindi, or English), enables the persistent bottom-center brand logo watermark, attaches a background audio track, previews the assembly, and exports a 1080p vertical (9:16) reel locally without overwriting any source clips.

**Why this priority**: Completing the end-to-end reel pipeline removes reliance on watermarked external editors (such as VEED.io's free tier) and delivers clean, branded 1080p reels ready for Instagram Reels, YouTube Shorts, and WhatsApp Status.

**Independent Test**: Can be fully tested by taking a reel project with 3 approved ~5-second clips, adding a two-line festival title overlay, bottom-center logo watermark, and background audio track, triggering local assembly, and verifying a playable 1080x1920 vertical video is exported while all original ~5-second clips remain untouched.

**Acceptance Scenarios**:

1. **Given** a reel project has at least one unapproved or missing shot, **When** a user views the assembler, **Then** final reel export is blocked and the incomplete/unapproved shots are clearly highlighted.
2. **Given** all shots in a reel are approved, **When** the user configures a title/meme overlay (including Gujarati or Hindi text), bottom-center brand watermark, and background audio and starts export, **Then** the system renders a 1080x1920 (9:16) vertical video locally with visible progress and cancellation support.
3. **Given** an assembled reel export completes, **When** the user inspects the workspace, **Then** the exported reel is saved as a new derived file linked to the project and calendar slot, and every original shot clip and audio file remains unmodified.

---

### Edge Cases

- What happens when a user imports an unsupported, corrupted, or zero-byte media file into a shot slot or reference photo library? The system MUST reject the invalid file with a clear, non-technical error message and leave existing project state intact.
- What happens when a family member enters very long Gujarati/Hindi/English text into a static poster or reel title overlay? The system MUST handle wrapping/scaling gracefully or warn the user if text overflows the safe area before export.
- What happens when a rendering or video assembly job is cancelled mid-way or fails due to missing audio/font assets? The system MUST clean up incomplete temporary output files, surface a clear explanation, and never corrupt or overwrite original source media.
- What happens when two family members edit or review different reels on the same workstation across sessions? All changes MUST persist reliably in local storage with clear status indicators and timestamps so no shot progress or prompt history is lost.
- What happens when a user attempts to delete a derived export or archive a project? The system MUST require explicit confirmation before removing derived files and MUST protect original source media from accidental deletion.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST operate 100% locally on the user's workstation without requiring cloud storage, internet connectivity for core editing/rendering, or any paid AI subscriptions or credits.
- **FR-002**: System MUST include a persistent Product & Context Bible pre-seeded with Thakar Rasoi's brand identity, visual palette, delivery areas, contact CTA, and initial product catalog, with full create/read/update support.
- **FR-003**: System MUST treat all original photographs, source videos, audio files, and imported AI-generated clips as immutable; all crops, template renders, and video exports MUST be written as new derived files.
- **FR-004**: System MUST provide a 365-day content calendar and a "Today's Queue" dashboard supporting alternating content types (static product/offer posts, festival creatives, meme posts, and short reels) and readiness tracking.
- **FR-005**: System MUST support reusable, configurable static creative templates for product/price posters, festival wishes, Story Highlight covers, and customer review cards, separating layout/styling from variable content slots.
- **FR-006**: System MUST support Gujarati, Hindi, and English text input and accurate script/ligature rendering across both static creative templates and video title/meme overlays.
- **FR-007**: System MUST allow users to break a reel idea into ordered short shots (~5 seconds each), link each shot to Product & Context Bible entries and reference images, and generate structured prompts capturing gesture, movement, camera, lighting, and continuity details.
- **FR-008**: System MUST support one-click prompt copying and reference-image access for external free AI tools, alongside drag-and-drop import of generated video clips back into the corresponding shot slot.
- **FR-009**: System MUST enforce a human-in-the-loop review workflow (`Pending Review`, `Approved`, `Rejected`, `Waiting Credit`) for AI-generated assets and prevent final export or "Ready to Post" status while required assets remain unapproved.
- **FR-010**: System MUST support lightweight local family member profiles (supporting at least 5 members) to assign reels/shots, filter Today's Queue by member, and track multi-day generation progress across daily free-tier credit resets.
- **FR-011**: System MUST assemble approved short video clips into a 1080x1920 (9:16) vertical video with configurable title/meme overlays, persistent bottom-center brand logo watermark, and background audio, surfacing progress and cancellation controls during rendering.
- **FR-012**: System MUST run within a workstation budget of 16 GB RAM and 4 GB VRAM by bounding concurrent rendering jobs and avoiding mandatory large local AI models.

### Key Entities *(include if feature involves data)*

- **BrandProfile**: Stores brand name, handle, tagline, color palette, logo asset reference, contact CTA, and delivery zones.
- **ProductItem**: Represents a menu item or offer (name, category, price variants, selling points, languages, and linked reference photos).
- **ContextProfile**: Reusable continuity notes for characters, kitchen/dining scenes, props, and visual style rules injected into shot prompts.
- **CalendarEntry**: Represents a scheduled day on the 365-day calendar with date, content format, festival/campaign tag, assigned family member, status, and linked project or static creative.
- **FamilyMember**: Lightweight local profile (name, role/tag, optional external AI account label) used for filtering and shot assignment.
- **StaticCreative**: Represents a templated image project (template type, aspect ratio, multilingual slot values, selected product/media references, review status, and derived export path).
- **ReelProject**: Represents a multi-shot video project (title, reel formula preset, script/idea, assigned member, overlay/watermark/audio settings, status, and final exported reel path).
- **ReelShot**: Represents an individual ~5-second segment within a ReelProject (sequence order, target duration, gesture/camera/lighting notes, generated prompt, reference image, imported clip asset, review status, and rejection notes).
- **MediaAsset**: Tracks immutable original files (photos, imported AI clips, audio) and derived outputs with file paths, type, dimensions/duration, and creation timestamps.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A non-technical family member can generate and export a branded, trilingual (Gujarati/Hindi/English) static product poster or festival banner from a pre-seeded Thakar Rasoi product in under 2 minutes without external design tools.
- **SC-002**: A family member can break a reel idea into 3–5 shots, copy a context-rich prompt with its reference image, and import a generated clip into the assigned shot slot in under 1 minute per shot.
- **SC-003**: 100% of Gujarati, Hindi, and English sample creatives render with readable, properly shaped characters and zero missing-glyph boxes in exported images and video overlays.
- **SC-004**: 100% of original uploaded photos and imported AI clips remain byte-for-byte unmodified after cropping, template rendering, and video assembly operations.
- **SC-005**: Assembling a 15-second vertical (1080x1920) reel from three ~5-second approved clips with title overlay, watermark, and audio completes reliably on a 16 GB RAM / 4 GB VRAM workstation without memory exhaustion or system freezes.
- **SC-006**: The 365-day calendar and Today's Queue clearly surface daily readiness, allowing a 5-member family team to track and sustain at least 1 scheduled post per day.

## Assumptions

- Family members have access to free external AI web tools (such as Google Flow with their individual Google accounts) for generating ~5-second video clips or optional festival/keyframe images, and will manually paste prompts and download/import resulting clips.
- Real food photography for Thakar Rasoi dishes will be captured via smartphone and imported locally as the primary visual source for daily product creatives and Image-to-Video start frames.
- Required open-source system fonts supporting Gujarati, Devanagari (Hindi), and Latin (English) scripts are installed or bundled locally on the workstation.
- The application is operated locally on a single family workstation (or local network) by trusted family members, so heavy enterprise authentication/permissions are not required for the MVP.
- Automated social media publishing (direct Instagram API auto-posting) is out of scope for the MVP; the studio produces ready-to-post exported images, reels, and captions for manual upload.
