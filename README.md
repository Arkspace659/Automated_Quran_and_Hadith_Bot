<div align="center">

# هداية يومية • Daily Guidance
### Automated Quran, Hadith, Seerah, Duas, Misconceptions Q&A & Islamic Calendar Facebook Publisher

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-1080×1350-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/)
[![HyperFrames](https://img.shields.io/badge/HyperFrames-9%3A16%20Reels-FFB703?style=for-the-badge)](https://github.com/heygen-com/hyperframes)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-60fps%20MP4-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Gemini TTS](https://img.shields.io/badge/Gemini%203.8%20Flash%20TTS-Scholar%20Voice-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![Facebook Graph API](https://img.shields.io/badge/Facebook%20Graph-v25.0-1877F2?style=for-the-badge&logo=facebook&logoColor=white)](https://developers.facebook.com/)

*Bilingual (Arabic + English) Islamic cards, multi-slide Carousels, 9:16 Stories, Al-Minshawi Quran recitation videos, HyperFrames 9:16 Split-Horizon Reels with an 82-scene keyword director, Gemini 3.8 Flash TTS narration videos, and Islamic Calendar alerts — unified in a serene 5-theme glassmorphic aesthetic.*

<br/>

<img src="docs/showcase_3d.gif" alt="Daily Guidance — Three.js 3D Islamic Showcase" width="760" />

<br/>

[Interactive Three.js 3D Islamic Showcase](docs/index.html) • [Configuration](config.yaml) • [Quick Start](#setup)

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
  - Rendered at `1080×1350` via Playwright headless Chromium (with shared browser pooling) and local `Amiri`, `Inter`, `Cairo`, `Tajawal`, `Reem Kufi`, and `Thmanyah Sans` fonts.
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
  - **HyperFrames 9:16 Split-Horizon Reels (`1080×1920`, `30fps`)**:
    - Keyword-directed **82-scene** SVG library across **14 themes** (`src/hyperframes_reel/director.py`) with dual MSA + Uthmani normalization, morphology-aware Arabic proclitic/enclitic matching, refuge-clause dampening, and O(T) inverted-index lookup.
    - Kinetic bilingual captions with selective gold keyword highlights, ambient BGM ducking (`assets/audio/bgm/halal_ambient_pad.wav`), and synchronized SFX (`assets/audio/sfx/*.wav`).
    - Audio mastering & Whisper word-timestamp alignment (`src/sources/audio_mastering.py`), with character-weighted fallback and honorific ligature expansion (`ﷺ`, `ﷻ`, `ؑ`, `ؓ`, `ؒ`).
    - Falls back gracefully to FFmpeg 60fps MP4 (`src/video_generator.py`) if the HyperFrames CLI is unavailable.
  - **Authentic Audio Sourcing**:
    - **Quran**: Always uses **Sheikh Al-Minshawi** (`ar.minshawi`) recitation (never TTS).
    - **Hadith, Dua, Rabbana Dua, Seerah & Misconception**: Uses **Gemini 3.8 Flash TTS** (`gemini-3.8-flash-tts`, default voice `Enceladus` configured in `config.yaml`) with backup key failover and local WAV caching (`state/tts_cache/`).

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
    C -- Reel / Video --> E[Audio Source<br/>Al-Minshawi / Gemini 3.8 Flash TTS]
    E --> F[Audio Mastering + Word Sync<br/>HyperFrames 82-Beat Reel / FFmpeg MP4]
    D --> G[Stage / Prepare<br/>state/prepared_post.json]
    F --> G
    G --> H[Facebook Graph API v25.0<br/>Photo / Carousel / Reel / Story]
    H --> I[Persist State & History]
```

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
| `src/sources/tts_client.py` | Gemini 3.8 Flash TTS client (`Enceladus`, backup key failover & WAV cache) |
| `src/sources/audio_mastering.py` | Voiceover mastering, ambient pad mixing, Whisper STT alignment & ligature-aware timing fallback |
| `src/reel_generator.py` | HyperFrames CLI integration for 9:16 Reel rendering & visual snapshotting |
| `src/hyperframes_reel/` | Split-Horizon 82-beat SVG scene engine, keyword director (`director.py`), physics, scenery, SFX, highlights & project builder |
| `src/browser_pool.py` | Shared Playwright Chromium lifecycle manager |
| `src/image_generator.py` | Playwright Chromium renderer for cards (`1080×1350`), carousels, calendar, stories (`1080×1920`), and video frames |
| `src/video_generator.py` | FFmpeg 60fps MP4 builder (`silencedetect` clause sync + progress bar, used directly or as fallback) |
| `src/templates/` | Unified 5-theme HTML templates (`card.html`, `calendar_card.html`, `carousel_slide.html`, `misconception_card.html`, `story_card.html`, `video_card.html`) + local fonts |
| `src/facebook_client.py` | Facebook Graph API v25.0 publisher (photo, video, Reel, photo/video Story, carousel) + caption formatter |
| `src/state.py` | Bounded deduplication, diversified cycling, video alternation, prepared-post staging & theme rotation |
| `assets/audio/` | Ambient BGM pad (`bgm/halal_ambient_pad.wav`) and 8 SFX WAV cues (`sfx/*.wav`) |
| `data/` | `valid_hadith_index.json` (19,721), `adhkar_curated.json` (74), `rabbana_duas.json` (40), `seerah_curated.json` (22), `misconceptions_curated.json` (31), `fallback_content.json` (10) |
| `docs/` | `index.html` (Three.js 3D showcase), `showcase_3d.gif`, `beat_polish_backlog.md` |
| `scripts/` | `run_local.ps1`, `setup_task_scheduler.ps1`, `build_hadith_index.py` |
| `tests/` | Unit & integration test suite (including 82-scene director/HyperFrames lint checks) |

---

## 🚀 Setup

1. **Create a virtual environment and install dependencies**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\playwright.exe install chromium
   ```
   - Ensure `ffmpeg` / `ffprobe` are installed and available on `PATH` (or at `C:\ffmpeg\bin\`).
   - HyperFrames CLI (`hyperframes`) is used for 9:16 Split-Horizon Reels; when absent, the pipeline falls back to `src/video_generator.py`.
   - `faster-whisper` (included in `requirements.txt`) provides word-level caption synchronization; if unavailable at runtime, `audio_mastering.py` falls back to ligature-aware character-weighted timings.

2. **Configure `.env`** in the project root:
   ```env
   FB_PAGE_ID=your_facebook_page_id
   FB_ACCESS_TOKEN=your_page_access_token
   GEMINI_API_KEY=your_google_ai_studio_api_key
   GEMINI_BACKUP_API_KEYS=optional_comma_separated_backup_keys
   DRY_RUN=false
   ```

3. **Customize `config.yaml`** (optional):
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

## 💻 Local Usage

| Command | Action |
|---|---|
| `.\scripts\run_local.ps1 -DryRun` | Preview next post (`output/latest_post.png` / `.mp4`) without publishing |
| `.\scripts\run_local.ps1 -DryRun -Type seerah` | Preview a specific type (`quran`, `hadith`, `dua`, `rabbana_dua`, `seerah`, `calendar`, `misconception`) |
| `.\scripts\run_local.ps1 -Prepare -LeadMinutes 15` | Pre-render & stage the upcoming post into `output/staged/` and `state/prepared_post.json` |
| `.\scripts\run_local.ps1 -Prepare -ForceRebuild` | Force re-render of the staged post |
| `.\scripts\run_local.ps1 -NoPrepared` | Bypass any staged post and render/publish immediately |
| `.\scripts\run_local.ps1` | Publish staged (or newly generated) post immediately to Facebook |
| `.\.venv\Scripts\python.exe -m src.main --dry-run --type dua` | Run directly via Python CLI |
| `.\scripts\setup_task_scheduler.ps1` | Register/update dual Windows Scheduled Tasks: `FacebookQuranHadithPrepare` (15 min ahead) & `FacebookQuranHadithPublisher` (`08:00`, `13:30`, `20:15`) |
| `.\.venv\Scripts\python.exe -m pytest` | Run the full unit & integration test suite |
