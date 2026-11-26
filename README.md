# Automated Quran & Hadith Facebook Publisher (Local Edition)

Publishes a verified bilingual (Arabic + English) Quran Ayah or Sahih Hadith card to a Facebook Page on a schedule, running locally on Windows via **Windows Task Scheduler**.

## Features

- **Verified Bilingual Sources**:
  - **Quran**: Fetches random Ayahs from the AlQuran Cloud API (`quran-uthmani` Arabic + `en.sahih` Sahih International English) with Eastern Arabic-Indic numerals and Quran.com links.
  - **Hadith**: Samples verified, non-stub Sahih Hadiths from `bukhari` and `muslim` via `fawazahmed0/hadith-api`, backed by a pre-filtered local index (`data/valid_hadith_index.json`) and canonical Sunnah.com references.
  - **Offline Fallback**: Falls back to `data/fallback_content.json` if primary APIs are unreachable.
- **High-Resolution Card Renderer**: Uses Playwright headless Chromium (`1080×1350`) with local Arabic (`Amiri`) and English (`Inter`) fonts, dynamic font scaling, and 3 rotating themes (`emerald_gold`, `obsidian_gold`, `parchment_ink`).
- **Deduplication & State Persistence**: Tracks published IDs, content alternation, and theme rotation in `state/published_history.json`.
- **Facebook Graph API v21.0**: Uploads generated PNG cards with formatted bilingual captions, source URLs, and hashtags.

## Project Structure

- `src/main.py` — CLI orchestrator (`fetch -> render -> publish -> persist`)
- `src/models.py` — Pydantic data models and `config.yaml` schema
- `src/sources/quran_client.py` — AlQuran Cloud API client
- `src/sources/hadith_client.py` — Hadith API client, chain-stub filter, and fallback loader
- `src/image_generator.py` & `src/templates/card.html` — Playwright Chromium `1080×1350` card renderer
- `src/facebook_client.py` — Facebook Graph API v21.0 photo publisher & caption formatter
- `src/state.py` & `state/published_history.json` — Deduplication, alternation, and theme rotation state
- `data/valid_hadith_index.json` — Pre-filtered index of valid Bukhari & Muslim entries
- `data/fallback_content.json` — Curated offline fallback verses and hadiths
- `scripts/build_hadith_index.py` — Rebuilds `data/valid_hadith_index.json` from upstream editions
- `scripts/run_local.ps1` — Local execution wrapper with UTF-8 encoding and rotating `logs/publish.log`
- `scripts/setup_task_scheduler.ps1` — Registers the `FacebookQuranHadithPublisher` Windows Scheduled Task (default: every 60 minutes)
- `config.yaml` — Content, design theme, and path settings
- `.env` — Local Facebook credentials (`FB_PAGE_ID`, `FB_ACCESS_TOKEN`, optional `DRY_RUN`, gitignored)

## Setup

1. **Create a virtual environment and install dependencies**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\playwright.exe install chromium
   ```

2. **Configure `.env`** in the project root:
   ```env
   FB_PAGE_ID=your_facebook_page_id
   FB_ACCESS_TOKEN=your_page_access_token
   DRY_RUN=false
   ```

3. **Customize `config.yaml`** (optional):
   - `content.mode`: `alternate`, `quran_only`, or `hadith_only`
   - `content.hadith_collections`: `bukhari`, `muslim`
   - `content.max_card_chars_ar` / `max_card_chars_en`: Character limits for card legibility (full text is always kept in the caption)
   - `design.theme`: `rotate`, `emerald_gold`, `obsidian_gold`, or `parchment_ink`
   - `design.page_branding`: Header branding text rendered on each card

## Local Usage

- **Run a dry-run preview** (generates `output/latest_post.png` and `output/latest_caption.txt` without posting):
  ```powershell
  .\scripts\run_local.ps1 -DryRun
  ```
- **Force a specific content type** (`quran` or `hadith`):
  ```powershell
  .\scripts\run_local.ps1 -DryRun -Type quran
  ```
- **Publish one post immediately**:
  ```powershell
  .\scripts\run_local.ps1
  ```
- **Run directly via Python CLI**:
  ```powershell
  .\.venv\Scripts\python.exe -m src.main --dry-run --type hadith
  ```
- **Register / update the Windows Scheduled Task (every 1 hour)**:
  ```powershell
  .\scripts\setup_task_scheduler.ps1
  ```
- **Rebuild the local Hadith index** (if updating upstream collections):
  ```powershell
  .\.venv\Scripts\python.exe -m scripts.build_hadith_index
  ```
- **Run tests**:
  ```powershell
  .\.venv\Scripts\python.exe -m pytest
  ```
