# Automated Quran & Hadith Facebook Publisher (Local Edition)

Publishes a verified bilingual (Arabic + English) Quran Ayah or Sahih Hadith card to a Facebook Page every 3 minutes, running locally on Windows via **Windows Task Scheduler**.

## Project Structure

- `src/main.py` — CLI orchestrator (`fetch -> render -> publish -> persist`)
- `src/sources/` — Quran & Hadith API clients + local fallback loader
- `src/image_generator.py` & `src/templates/card.html` — Playwright Chromium 1080×1350 card renderer
- `src/facebook_client.py` — Facebook Graph API photo publisher
- `src/state.py` & `state/published_history.json` — Deduplication, alternation, and theme rotation state
- `scripts/run_local.ps1` — Local execution wrapper with UTF-8 encoding and rotating `logs/publish.log`
- `scripts/setup_task_scheduler.ps1` — Registers the `FacebookQuranHadithPublisher` Windows Scheduled Task (every 3 minutes)
- `config.yaml` — Content, design theme, and path settings
- `.env` — Local Facebook credentials (`FB_PAGE_ID`, `FB_ACCESS_TOKEN`, gitignored)

## Local Usage

- **Run a dry-run preview** (generates `output/latest_post.png` and `output/latest_caption.txt` without posting):
  ```powershell
  .\scripts\run_local.ps1 -DryRun
  ```
- **Publish one post immediately**:
  ```powershell
  .\scripts\run_local.ps1
  ```
- **Register / update the Windows Scheduled Task (every 3 minutes)**:
  ```powershell
  .\scripts\setup_task_scheduler.ps1
  ```
- **Run tests**:
  ```powershell
  .\.venv\Scripts\python.exe -m pytest
  ```
