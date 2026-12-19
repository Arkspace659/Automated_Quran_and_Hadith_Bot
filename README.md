<div align="center">

# هداية يومية • Daily Guidance
### Automated Quran, Hadith, Seerah, Duas, Misconceptions Q&A & Islamic Calendar Facebook Publisher

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-1080×1350-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/)
[![HyperFrames](https://img.shields.io/badge/HyperFrames-9%3A16%20Reels-FFB703?style=for-the-badge)](https://github.com/heygen-com/hyperframes)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-60fps%20MP4-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Gemini TTS](https://img.shields.io/badge/Gemini%203.8%20Flash%20TTS-LRU%20Key%20Pool-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![Facebook Graph API](https://img.shields.io/badge/Facebook%20Graph-v25.0-1877F2?style=for-the-badge&logo=facebook&logoColor=white)](https://developers.facebook.com/)

*Bilingual (Arabic + English) Islamic cards, multi-slide Carousels, 9:16 Stories, Al-Minshawi Quran recitation videos, HyperFrames 9:16 Split-Horizon Reels with an 82-scene keyword director, Gemini 3.8 Flash TTS narration with LRU key rotation & persisted cooldowns, and Moroccan Islamic Calendar alerts — unified in a serene 5-theme glassmorphic aesthetic.*

<br/>

<img src="docs/showcase_3d.gif" alt="Daily Guidance — Three.js 3D Islamic Showcase" width="760" />

<br/>

[3D Showcase](docs/index.html) • [Features](#-features) • [Architecture](#-pipeline-architecture) • [Setup](#-setup) • [Usage](#-usage) • [TTS Key Pool](#-gemini-tts-lru-key-pool--cooldowns) • [Versioning](#-versioning--commits)

</div>

---

## ✨ Features

- **Diversified Bilingual Sources**:
  - **Quran (`quran`)**: Verified Ayahs from AlQuran Cloud (`quran-uthmani` + `en.sahih` + `ar.minshawi` recitation + `ar.muyassar` Arabic Tafsir) plus English *Tafsir Ibn Kathir* from Quran.com v4 API with Eastern Arabic-Indic numerals.
  - **Hadith (`hadith`)**: Samples verified, non-stub Sahih/Hasan Hadiths from **5 canonical collections** in `data/valid_hadith_index.json` (**19,721 entries**) — `bukhari` (7,471), `muslim` (5,893), `tirmidhi` (2,698), `abudawud` (3,617), and `nawawi40` (42) — via `fawazahmed0/hadith-api` with Da'if grade filtering.
  - **Adhkar & Duas (`dua`)**: **74 curated** bilingual morning/evening Adhkar and prophetic Duas (`data/adhkar_curated.json`).
  - **Rabbana Duas (`rabbana_dua`)**: **40 curated** bilingual Quranic supplications (`data/rabbana_duas.json`).
  - **Seerah & Companions (`seerah`)**: **22 curated** bilingual stories from the Prophetic biography and Companions (`data/seerah_curated.json`) with curiosity hooks and verified references.
  - **Clarifying Misconceptions (`misconception`)**: **31 curated** bilingual Q&A entries (`data/misconceptions_curated.json`) addressing common Quran & Hadith misconceptions with concrete `quran.com` / `sunnah.com` sources.
  - **Moroccan Islamic Calendar (`calendar`)**: Daily Hijri/Gregorian cards with Moroccan prayer times (AlAdhan Method 21 — `Africa/Casablanca`), fasting status (White Days, Monday/Thursday, Arafah, Ashura), lunar phase, and smart upcoming holy-day alerts.
  - **Occasion-Aware Posting**: Automatically prioritizes relevant Ayahs, Hadiths, and Duas on **Jumu'ah**, **Ramadan**, **Dhul Hijjah**, **Arafah**, **Ashura**, **Eid**, and **White Days**.

- **Unified Glassmorphic Design & 5 Color Themes**:
  - Rendered at `1080×1350` via Playwright headless Chromium (shared browser pooling) and local `Amiri`, `Inter`, `Cairo`, `Tajawal`, `Reem Kufi`, and `Thmanyah Sans` fonts.
  - Rotates seamlessly across **5 cohesive color palettes**:

| Theme | Palette | Mood |
|---|---|---|
| `night_stars` | Deep Midnight Indigo & Warm Gold | Contemplative night sky |
| `ocean_calm` | Deep Teal Ocean & Soft Aqua/Gold | Serene waters |
| `meadow_dawn` | Deep Forest Emerald & Sage/Gold | Peaceful dawn |
| `golden_desert` | Warm Amber Umber & Gold | Quiet desert horizon |
| `rose_dusk` | Deep Twilight Plum & Champagne Gold | Reflective dusk |

- **Multi-Format Publishing (Photo, Carousel, Story, HyperFrames Reels & FFmpeg Video)**:
  - **Carousels (`1080×1350`)**: Multi-slide breakdowns (`carousel_slide.html`) when `enable_carousels: true`.
  - **9:16 Stories (`1080×1920`)**: Dedicated safe-zone Story cards (`story_card.html`) published alongside feed posts when `enable_stories: true`.
  - **HyperFrames 9:16 Split-Horizon Reels (`1080×1920`, `30 fps`)**:
    - Keyword-directed **82-scene** SVG library across **14 themes** (`src/hyperframes_reel/director.py`) with dual MSA + Uthmani normalization, morphology-aware Arabic proclitic/enclitic matching, refuge-clause dampening, and O(T) inverted-index lookup.
    - Kinetic bilingual captions with selective gold keyword highlights, ambient BGM ducking (`assets/audio/bgm/halal_ambient_pad.wav`), and **8** synchronized SFX cues (`assets/audio/sfx/*.wav`).
    - Audio mastering & Whisper word-timestamp alignment (`src/sources/audio_mastering.py`), with character-weighted fallback and honorific ligature expansion (`ﷺ`, `ﷻ`, `ؑ`, `ؓ`, `ؒ`).
    - Falls back gracefully to FFmpeg `60 fps` MP4 (`src/video_generator.py`) if the HyperFrames CLI is unavailable.
  - **Authentic Audio Sourcing**:
    - **Quran**: Always uses **Sheikh Al-Minshawi** (`ar.minshawi`) recitation (never TTS).
    - **Hadith, Dua, Rabbana Dua, Seerah & Misconception**: Uses **Gemini 3.8 Flash TTS** (`gemini-3.8-flash-tts`, default voice `Enceladus`) with LRU multi-key rotation, persisted cooldowns, and local WAV caching (`state/tts_cache/`).

- **Two-Stage Prepare & Publish Scheduling**:
  - Pre-renders heavy Reels and Stories into `output/staged/` and writes a staging manifest (`state/prepared_post.json`) ahead of posting time, so the scheduled publish job uploads right on time.

- **Interactive Three.js Islamic 3D Showcase (`docs/index.html`)**:
  - Procedural 3D **Rub el Hizb** (8-pointed Islamic geometric star), orbiting **Crescent Moon**, and floating light motes switchable across all 5 themes.

---

## 🏗️ Pipeline Architecture

```mermaid
flowchart LR
    A[Occasion & Calendar Check] --> B[Content Selection<br/>Quran / Hadith / Dua / Rabbana / Seerah / Misconception / Calendar]
    B --> C{Format Turn?}
    C -- Photo / Carousel --> D[Playwright 1080×1350 PNG<br/>+ Optional 9:16 Story]
    C -- Reel / Video --> E[Audio Source<br/>Al-Minshawi / Gemini TTS LRU Pool]
    E --> F[Audio Mastering + Word Sync<br/>HyperFrames 82-Scene Reel / FFmpeg MP4]
    D --> G[Stage / Prepare<br/>state/prepared_post.json]
    F --> G
    G --> H[Facebook Graph API v25.0<br/>Photo / Carousel / Reel / Story]
    H --> I[Persist State & History]
```

---

## 🔑 Gemini TTS LRU Key Pool & Cooldowns

`src/sources/tts_client.py` distributes Gemini TTS calls across all configured API keys (`GEMINI_API_KEY`, `GOOGLE_API_KEY`, and `GEMINI_BACKUP_API_KEYS`) using **least-recently-used ("freshest key first")** ordering with persisted health tracking in `state/tts_key_health.json` (gitignored).

- **Privacy-safe persistence**: Entries are keyed by a 16-char SHA-256 prefix — raw API keys are never written to disk or logged. Writes are atomic (`tempfile` + `fsync` + `os.replace`).
- **Ordering**: Never-used healthy keys first, then oldest `last_used_at`. Keys currently in cooldown move to the tail ordered by soonest `cooldown_until` expiry so they can still act as a last-resort fallback.
- **Recovery**: On success, `last_used_at` is updated and both `cooldown_until` and `last_error_type` are cleared. Missing or corrupt health JSON is ignored gracefully.

| Failure Class | `last_error_type` | Cooldown Applied |
|---|---|---|
| `401` / `403` / invalid key | `auth_error` | **24 hours** |
| Daily quota exhausted (`per day` / `rpd`) | `daily_quota` | **Until next UTC midnight** (**6h** if unclear) |
| `429` / per-minute rate limit | `rate_limit` | **90 seconds** |
| Transient / `5xx` / timeout / empty audio | `transient` | **30 seconds** |

---

## 📁 Project Structure

| Path | Purpose |
|---|---|
| `src/main.py` | CLI orchestrator (`--prepare`, `--dry-run`, `--type`, `--force-rebuild`, `--no-prepared`) |
| `src/models.py` | Pydantic models (`PostContent`, `PreparedPost`, `AppConfig`) & `config.yaml` schema |
| `src/sources/quran_client.py` | AlQuran Cloud & Quran.com v4 Tafsir client (session-pooled) |
| `src/sources/hadith_client.py` | Hadith API client, Da'if grade filter, chain-stub filter, and fallback loader |
| `src/sources/dua_client.py` | Time-of-day and occasion-aware Adhkar, Dua & Rabbana Dua selector |
| `src/sources/seerah_client.py` | Curated Seerah & Companions story selector |
| `src/sources/misconception_client.py` | Curated Islamic Misconceptions Q&A selector |
| `src/sources/calendar_scheduler.py` | Hijri/occasion detector (`hijridate`), Moroccan prayer times, and alert scheduler |
| `src/sources/tts_client.py` | Gemini 3.8 Flash TTS client with LRU key selection, persisted cooldowns (`state/tts_key_health.json`) & WAV cache |
| `src/sources/audio_mastering.py` | Voiceover mastering, ambient pad mixing, Whisper STT alignment & ligature-aware timing fallback |
| `src/reel_generator.py` | HyperFrames CLI integration for 9:16 Reel rendering & visual snapshotting |
| `src/hyperframes_reel/` | Split-Horizon 82-scene SVG engine, keyword director (`director.py`), physics, scenery, SFX, highlights & project builder |
| `src/browser_pool.py` | Shared Playwright Chromium lifecycle manager |
| `src/image_generator.py` | Playwright Chromium renderer for cards (`1080×1350`), carousels, calendar, stories (`1080×1920`), and video frames |
| `src/video_generator.py` | FFmpeg `60 fps` MP4 builder (`silencedetect` clause sync + progress bar, used directly or as fallback) |
| `src/templates/` | Unified 5-theme HTML templates (`card.html`, `calendar_card.html`, `carousel_slide.html`, `misconception_card.html`, `story_card.html`, `video_card.html`) + local fonts |
| `src/facebook_client.py` | Facebook Graph API v25.0 publisher (photo, video, Reel, photo/video Story, carousel) + caption formatter |
| `src/state.py` | Bounded deduplication, diversified cycling, video alternation, prepared-post staging & theme rotation |
| `assets/audio/` | Ambient BGM pad (`bgm/halal_ambient_pad.wav`) and 8 SFX WAV cues (`sfx/*.wav`) |
| `data/` | `valid_hadith_index.json` (19,721), `adhkar_curated.json` (74), `rabbana_duas.json` (40), `seerah_curated.json` (22), `misconceptions_curated.json` (31), `fallback_content.json` (10) |
| `docs/` | `index.html` (Three.js 3D showcase), `showcase_3d.gif`, `antigravity_automation.md`, `guide_interface_antigravity.md` |
| `scripts/` | `run_local.ps1`, `run_local.sh`, `run_cloud_automation.sh`, `setup_task_scheduler.ps1`, `build_hadith_index.py` |
| `tests/` | 12 unit & integration test suites (including `test_tts_client.py` and 82-scene director checks) |
| `.githooks/commit-msg` | Local Git hook enforcing versioned Conventional Commits (Option B) |
| `CONTRIBUTING.md` | Commit message format, SemVer bump rules, and hook setup guide |

---

## 🚀 Setup

### 1. Install Dependencies

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\playwright.exe install chromium
git config core.hooksPath .githooks
```

**Linux / macOS:**
```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/playwright install chromium
git config core.hooksPath .githooks
```

- Ensure `ffmpeg` and `ffprobe` are installed and on `PATH` (or at `C:\ffmpeg\bin\` on Windows).
- **HyperFrames CLI** (`hyperframes`, requires **Node.js >= 22.19.0**) renders 9:16 Split-Horizon Reels; when absent, the pipeline falls back to `src/video_generator.py`.
- **`faster-whisper`** (included in `requirements.txt`) provides word-level caption synchronization; if unavailable at runtime, `audio_mastering.py` falls back to ligature-aware character-weighted timings.

### 2. Configure `.env`

Create a `.env` file in the project root:

| Variable | Required | Description |
|---|---|---|
| `FB_PAGE_ID` | For publishing | Target Facebook Page ID |
| `FB_ACCESS_TOKEN` | For publishing | Long-lived Facebook Page Access Token |
| `GEMINI_API_KEY` | For TTS reels | Primary Google AI Studio API key (also checks `GOOGLE_API_KEY`) |
| `GEMINI_BACKUP_API_KEYS` | Optional | Comma-separated backup API keys added to the LRU rotation pool |
| `DRY_RUN` | Optional | Set `true` to preview locally without posting (`false` by default) |
| `TTS_CACHE_DIR` | Optional | Override `state/tts_cache` (or `off`/`0`/`false`/`none` to disable) |
| `TTS_KEY_HEALTH_PATH` | Optional | Override `state/tts_key_health.json` (or `off`/`0`/`false`/`none` to disable) |

### 3. Customize `config.yaml` (optional)

- `content.mode`: `diversified`, `alternate`, `quran_only`, `hadith_only`, `dua_only`, `calendar_only`, `misconception_only`
- `content.*_video_mode`: `alternate` (50% Reel/MP4, 50% PNG), `always`, `never` (`quran`, `hadith`, `dua`, `rabbana_dua`, `seerah`, `misconception`)
- `content.reel_style` / `reel_fps` / `reel_quality` / `reel_pace`: `split_horizon`, `30`, `high`, `auto`
- `content.reel_min_duration` / `reel_max_duration`: `6.0` / `60.0`
- `content.video_fps`: `60`
- `content.enable_tafsir` / `enable_stories` / `enable_carousels`: `true`
- `content.quran_reciter`: `ar.minshawi` (default), `ar.alafasy`, `ar.husary`
- `content.tts_model` / `tts_voice` / `tts_style`: `gemini-3.8-flash-tts`, `Enceladus`, Classical Arabic scholar cadence
- `content.hadith_collections`: `bukhari`, `muslim`, `tirmidhi`, `abudawud`, `nawawi40` (also supports `riyadussalihin`)
- `content.calendar_city` / `calendar_country` / `calendar_timezone` / `calendar_alert_lead_days`: Moroccan calendar settings
- `design.theme`: `rotate`, `night_stars`, `ocean_calm`, `meadow_dawn`, `golden_desert`, `rose_dusk`
- `facebook.api_version`: `v25.0`

---

## 💻 Usage

| Command | Action |
|---|---|
| `.\scripts\run_local.ps1 -DryRun` | Preview next post (`output/latest_post.png` / `.mp4`) without publishing |
| `.\scripts\run_local.ps1 -DryRun -Type seerah` | Preview a specific type (`quran`, `hadith`, `dua`, `rabbana_dua`, `seerah`, `calendar`, `misconception`) |
| `.\scripts\run_local.ps1 -Prepare -LeadMinutes 15` | Pre-render & stage the upcoming post into `output/staged/` and `state/prepared_post.json` |
| `.\scripts\run_local.ps1 -Prepare -ForceRebuild` | Force re-render of the staged post |
| `.\scripts\run_local.ps1 -NoPrepared` | Bypass any staged post and render/publish immediately |
| `.\scripts\run_local.ps1` | Publish staged (or newly generated) post immediately to Facebook |
| `./scripts/run_local.sh` | Run locally on Linux / macOS |
| `./scripts/run_cloud_automation.sh` | Cloud/headless automation runner |
| `.\.venv\Scripts\python.exe -m src.main --dry-run --type dua` | Run directly via Python CLI |
| `.\scripts\setup_task_scheduler.ps1` | Register/update dual Windows Scheduled Tasks: `FacebookQuranHadithPrepare` (15 min ahead) & `FacebookQuranHadithPublisher` (`08:00`, `13:30`, `20:15`) |
| `.\.venv\Scripts\python.exe -m pytest` | Run all 12 unit & integration test suites |

For additional automation walkthroughs, see [docs/antigravity_automation.md](docs/antigravity_automation.md) and [docs/guide_interface_antigravity.md](docs/guide_interface_antigravity.md).

---

## 🏷️ Versioning & Commits

Every commit message must follow **versioned Conventional Commits** (`vMAJOR.MINOR.PATCH <type>(optional-scope): <summary>`), enforced locally by `.githooks/commit-msg`:

```text
v1.0.0 feat(tts): implement LRU key selection with persisted cooldowns and health tracking
v1.0.1 chore(git): enforce Option B commits and ignore tts_key_health.json
v1.0.2 fix(reels): handle missing audio stream gracefully
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full type list, SemVer bump rules, and optional release-tag commands.
