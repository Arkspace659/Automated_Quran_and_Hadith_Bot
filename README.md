<div align="center">

# هداية يومية • Daily Guidance
### Automated Quran, Hadith, Dua, Misconceptions Q&A & Islamic Calendar Facebook Publisher

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-1080×1350-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-60fps%20MP4-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Gemini TTS](https://img.shields.io/badge/Gemini%203.8%20Flash%20TTS-Makkah%20Reciter-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![Facebook Graph API](https://img.shields.io/badge/Facebook%20Graph-v21.0-1877F2?style=for-the-badge&logo=facebook&logoColor=white)](https://developers.facebook.com/)

*Bilingual (Arabic + English) Islamic cards, Al-Minshawi Quran recitation videos with Tafsir, Makkah-style Gemini TTS Hadith/Dua/Misconception 60fps videos, and Moroccan Hijri Calendar alerts — unified in a serene 5-theme glassmorphic aesthetic.*

<br/>

<img src="docs/showcase_3d.gif" alt="Daily Guidance — Three.js 3D Islamic Showcase" width="760" />

<br/>

[Interactive Three.js 3D Islamic Showcase](docs/index.html) • [Configuration](config.yaml) • [Quick Start](#setup)

</div>

---

## ✨ Features

- **Diversified Bilingual Sources**:
  - **Quran**: Fetches verified Ayahs from AlQuran Cloud (`quran-uthmani` + `en.sahih` + `ar.minshawi` recitation + `ar.muyassar` Arabic Tafsir) plus English *Tafsir Ibn Kathir* from Quran.com v4 API with Eastern Arabic-Indic numerals.
  - **Hadith**: Samples verified, non-stub Sahih/Hasan Hadiths from **4 canonical collections** — `bukhari` (7,471), `muslim` (5,893), `tirmidhi` (2,698), and `abudawud` (3,617) — via `fawazahmed0/hadith-api` with Da'if grade filtering and a pre-filtered local index (`data/valid_hadith_index.json`, 19,679 entries).
  - **Adhkar & Duas**: Curated bilingual morning/evening Adhkar, prophetic Duas, and occasion-specific supplications (`data/adhkar_curated.json`).
  - **Clarifying Misconceptions (الرد على الشبهات)**: **31 curated** bilingual Q&A entries (`data/misconceptions_curated.json`) addressing common Quran & Hadith misconceptions with concrete `quran.com` / `sunnah.com` sources.
  - **Moroccan Islamic Calendar**: Daily Hijri/Gregorian cards with Moroccan prayer times (AlAdhan Method 21 — `Africa/Casablanca` GMT+1), fasting status (White Days, Monday/Thursday, Arafah, Ashura), lunar phase, and smart upcoming holy-day alerts.
  - **Occasion-Aware Posting**: Automatically prioritizes relevant Ayahs, Hadiths, and Duas on **Jumu'ah**, **Ramadan**, **Dhul Hijjah**, **Arafah**, **Ashura**, **Eid**, and **White Days**.
- **Unified Glassmorphic Design & 5 Color Themes**:
  - Rendered at `1080×1350` via Playwright headless Chromium (with shared browser pooling) and local `Amiri` (Arabic) + `Inter` (English) fonts.
  - Rotates seamlessly across **5 cohesive color palettes** (`card.html`, `calendar_card.html`, `misconception_card.html`, `video_card.html`):

| Theme | Palette | Mood |
|---|---|---|
| `night_stars` | Deep Midnight Indigo & Warm Gold | Contemplative night sky |
| `ocean_calm` | Deep Teal Ocean & Soft Aqua/Gold | Serene waters |
| `meadow_dawn` | Deep Forest Emerald & Sage/Gold | Peaceful dawn |
| `golden_desert` | Warm Amber Umber & Gold | Quiet desert horizon |
| `rose_dusk` | Deep Twilight Plum & Champagne Gold | Reflective dusk |

- **50% 60fps MP4 Recitation & Narration Videos**:
  - **Quran**: 50/50 alternation between static PNG cards and 60fps MP4 videos featuring **Sheikh Al-Minshawi** (`ar.minshawi`) recitation, clause-pause-aligned word highlighting, and a gold bottom progress bar.
  - **Hadith, Dua & Misconceptions**: 50/50 alternation with **Gemini 3.8 Flash TTS** (`gemini-3.8-flash-tts`, voice `Charon`) tuned via `SpeechMetadata.style` to a **warm, resonant male Makkah (Masjid al-Haram) Hadith & Dua reciter** cadence, with automatic backup key failover, local WAV caching (`state/tts_cache/`), and sequential question → answer highlighting on Misconception videos.
- **Interactive Three.js Islamic 3D Showcase (`docs/index.html`)**:
  - Procedural 3D **Rub el Hizb** (8-pointed Islamic geometric star), orbiting **Crescent Moon**, and floating light motes switchable across all 5 themes.

---

## 🏗️ Pipeline Architecture

```mermaid
flowchart LR
    A[Occasion & Calendar Check] --> B[Content Selection<br/>Quran / Hadith / Dua / Calendar]
    B --> C{50% Video Turn?}
    C -- Photo --> D[Playwright 1080×1350 PNG<br/>5 Unified Themes]
    C -- Video --> E[Audio Source<br/>Al-Minshawi / Gemini 3.8 Flash TTS]
    E --> F[Word-Highlight Frames + FFmpeg MP4]
    D --> G[Facebook Graph API v21.0]
    F --> G
    G --> H[Persist State & History]
```

---

## 📁 Project Structure

| Path | Purpose |
|---|---|
| `src/main.py` | CLI orchestrator (`occasion check -> fetch -> render -> publish -> persist`) |
| `src/models.py` | Pydantic models & `config.yaml` schema |
| `src/sources/quran_client.py` | AlQuran Cloud & Quran.com v4 Tafsir client (session-pooled) |
| `src/sources/hadith_client.py` | Hadith API client, Da'if grade filter (Tirmidhi/Abu Dawud), chain-stub filter, and fallback loader |
| `src/sources/dua_client.py` | Time-of-day and occasion-aware Adhkar/Dua selector |
| `src/sources/misconception_client.py` | Curated Islamic Misconceptions Q&A selector |
| `src/sources/calendar_scheduler.py` | Hijri/occasion detector (`hijridate`), Moroccan prayer times, and alert scheduler |
| `src/sources/tts_client.py` | Gemini 3.8 Flash TTS client (`Charon`, Makkah style, backup key failover & WAV cache) |
| `src/browser_pool.py` | Shared Playwright Chromium lifecycle manager |
| `src/image_generator.py` | Playwright Chromium `1080×1350` renderer for cards, calendar, and JPEG/PNG video frames |
| `src/video_generator.py` | FFmpeg 60fps MP4 builder (`silencedetect` clause sync + `-preset ultrafast` + progress bar) |
| `src/templates/` | Unified 5-theme templates (`card.html`, `calendar_card.html`, `misconception_card.html`, `video_card.html`) + fonts |
| `src/facebook_client.py` | Facebook Graph API v21.0 photo & video publisher + caption formatter |
| `src/state.py` | Bounded deduplication (`1000` IDs), diversified cycling, video alternation, and theme rotation |
| `docs/index.html` | Interactive Three.js Islamic 3D Showcase across all 5 themes |
| `data/` | `valid_hadith_index.json`, `adhkar_curated.json`, `misconceptions_curated.json`, `fallback_content.json` |
| `scripts/` | `run_local.ps1`, `setup_task_scheduler.ps1`, `build_hadith_index.py` |

---

## 🚀 Setup

1. **Create a virtual environment and install dependencies**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\playwright.exe install chromium
   ```
   *(Ensure `ffmpeg` is installed and available on `PATH` or at `C:\ffmpeg\bin\ffmpeg.exe` for MP4 video generation.)*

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
   - `content.quran_video_mode` / `hadith_video_mode` / `dua_video_mode` / `misconception_video_mode`: `alternate` (50% MP4 / 50% PNG), `always`, `never`
   - `content.video_fps`: `60`
   - `content.enable_tafsir`: `true` (Arabic Al-Muyassar + English Ibn Kathir)
   - `content.quran_reciter`: `ar.minshawi` (default), `ar.alafasy`, `ar.husary`
   - `content.tts_model` / `tts_voice` / `tts_style`: `gemini-3.8-flash-tts`, `Charon`, Makkah Hadith reciter style
   - `content.calendar_city` / `calendar_country` / `calendar_timezone` / `calendar_alert_lead_days`: Moroccan calendar settings
   - `design.theme`: `rotate`, `night_stars`, `ocean_calm`, `meadow_dawn`, `golden_desert`, `rose_dusk`

---

## 💻 Local Usage

| Command | Action |
|---|---|
| `.\scripts\run_local.ps1 -DryRun` | Preview next post (`output/latest_post.png` / `.mp4`) without publishing |
| `.\scripts\run_local.ps1 -DryRun -Type misconception` | Preview a specific type (`quran`, `hadith`, `dua`, `calendar`, `misconception`) |
| `.\scripts\run_local.ps1` | Publish one post immediately to Facebook |
| `.\.venv\Scripts\python.exe -m src.main --dry-run --type dua` | Run directly via Python CLI |
| `.\scripts\setup_task_scheduler.ps1` | Register/update Windows Scheduled Task (4 daily peak slots: `07:30`, `13:15`, `19:00`, `21:30`) |
| `.\.venv\Scripts\python.exe -m pytest` | Run the full unit & integration test suite |
