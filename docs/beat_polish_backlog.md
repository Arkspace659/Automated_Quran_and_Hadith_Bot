# Split-Horizon Beat Polish Backlog

Tracks remaining non-tree Split-Horizon reel beats (`≤45` lines) waiting for one-by-one visual craft, lighting, shadow, and physics upgrades.

> **Excluded (Tree / Botanical Beats — Leave Untouched):**
> `olive_tree`, `crescent_oasis`, `rain_garden`, `flowing_rivers`, `autumn_dusk`, `spring_meadow`, `cedar_forest`, `uhud_valley`, `good_tree_roots`, `seed_seven_ears`, `bee_meadow`, `salam_meadow`, `pomegranate_orchard`

> **Already Upgraded & Visually Verified (58 beats):**
> - **Trees (user-approved):** `olive_tree` (Beat 5), `autumn_dusk` (Beat 17), `good_tree_roots` (Beat 63)
> - **Boats & Sea:** `ship_sailing_calm` (Beat 72), `dawn_fisherman` (Beat 50, + resolved duplicate `sh-b50-shadow` ID), `ark_waves` (Beat 40), `two_seas_barrier` (Beat 67), `whales_depth` (Beat 39), plus upgraded `build_layered_dhow_svg`
> - **Phase 3 Thin Beats:** `tawbah_rain_window` (Beat 73), `dhikr_dawn_birds` (Beat 75), `barren_rock_rain` (Beat 65), `mountain_humility` (Beat 68), `ant_valley` (Beat 70)
> - **Sequential Polish Pass (+ cane removed on `parted_sea`):** `kawthar_basin` (Beat 81, + upgraded `build_marble_fountain_svg`), `iron_anvil_sparks` (Beat 71), `parted_sea` (Beat 38), `niche_lamp` (Beat 64), `candle_darkness` (Beat 51)
> - **Auto-improved via shared helper:** `tasbih_courtyard` (Beat 28, now uses upgraded `build_marble_fountain_svg`)
> - **Priority 1 Standalone Bare Beats (7):** `caravan_hijrah` (Beat 34), `open_gates` (Beat 35), `starlit_dunes` (Beat 12), `ocean_horizon` (Beat 10), `compass_qiblah` (Beat 49, + sealed gimbal-to-pillar saddle joint), `night_ascension` (Beat 44), `desert_blossom` (Beat 46)
> - **Priority 2 Shared Helper Upgrades (7 beats via `scenery.py`):** `well_zamzam` (Beat 43), `sadaqah_well` (Beat 74, + moved ground terrace before well in `beats_heart_virtues.py`), `book_of_deeds` (Beat 80, + seated rahl on grounded stone plinth in `beats_heart_virtues.py`), `mushaf_light` (Beat 23), `forgiving_bridge` (Beat 78), `bridge_crossing` (Beat 37), `shared_lantern` (Beat 30)
> - **Priority 3 Sacred & Architectural Beats (20):** `laylatul_qadr` (Beat 56), `safa_marwa` (Beat 54), `muzdalifah_night` (Beat 58), `ramadan_hilal` (Beat 55), `quba_courtyard` (Beat 60), `eid_dawn` (Beat 57), `arafat_plain` (Beat 53, + broadened granite massif & grounded pillar), `badr_horizon` (Beat 61), `hira_summit` (Beat 59), `madinah_dome` (Beat 26), `lantern_archway` (Beat 27), `sujood_sanctuary` (Beat 25), `kaaba_dawn` (Beat 22), `minaret_adhan` (Beat 29), `mount_sinai` (Beat 41), `aqsa_dome` (Beat 42), `cave_spiderweb` (Beat 45), `parents_shelter` (Beat 32), `charity_hand` (Beat 31), `orphan_shelter` (Beat 76)
> - **Priority 4 Atmospheric & Nature Beats (6):** `humble_prostration` (Beat 77), `eternal_horizon` (Beat 52), `snow_peaks_silence` (Beat 48), `rainbow_horizon` (Beat 21), `cloud_summits` (Beat 16), `waterfall_sanctuary` (Beat 19, + continuous full-height canyon walls)

---

## Known Minor Follow-ups (Non-Blocking)

- [ ] **Global background ridges** (`#sh-hills-back` / `#sh-hills-front`): straight faceted triangle peaks slightly compete with soft curved desert dunes on `caravan_hijrah`.
- [ ] **Bilingual caption chunking** (`src/hyperframes_reel/split_horizon.py`): English chunking splits mid-phrase by word count on long narrations (observed on `seerah:22`).

---

## Quality, Performance & Determinism Checklist (Apply to Every Beat)

- **Single key-light rule:** Rim-lights, glows, reflections, and cast shadows all align to one primary light source.
- **Zero floating elements:** Figures, props, lanterns, chalices, and furniture sit flush on ground/plinths/ledges with `#sh-shadow-ao` contact shadows.
- **Shared lightweight gradients (zero new heavy `feGaussianBlur`):** Reuse `#sh-ray-soft-gold`, `#sh-ray-soft-teal`, `#sh-shadow-ao`, `#sh-reflection-fade`, `#sh-sea-sapphire`, `#sh-sea-emerald`, and `#sh-barzakh-veil`. All sky/underwater beams start at `y=0` with feathered `0% -> 0.0` top opacity.
- **Shared physics helpers (`src/hyperframes_reel/physics.py`):** Reuse `build_vessel_buoyancy_tweens`, `build_rain_sheet_tweens`, `build_spray_burst_tweens`, `build_shadow_pulse_tweens`, `build_pendulum_lantern_tweens`, and `capped_cycle`.
- **Determinism invariants:**
  - Zero `repeat: -1` (always `capped_cycle` / `finite_repeat`)
  - Zero unseeded `random` / `Math.random()`
  - Always `immediateRender: false` on `tl.fromTo(...)`
  - Zero inline `transform=` on GSAP-animated elements (wrap in static `<g transform="...">`)
  - Zero raw `px` `transformOrigin` strings (use `shLocalOrigin` or `%`)
  - Every tween target ID exists in markup
- **Audio invariant:** Never use Gemini TTS for `content_type == "quran"` — Quran reels always use authentic **Sheikh Al-Minshawi (`ar.minshawi`)** recitation.

## Standard Verification Commands

```powershell
# 1. Fast visual snapshot check (one beat at a time, pair with olive_tree so SKY_SEGS >= 1)
#    Use PRODUCER_BROWSER_GPU_MODE="software" and PRODUCER_LOW_MEMORY_MODE="true"

# 2. Full 82-scene HyperFrames lint + pivot/ID audit
$env:PYTHONPATH = "."; .\.venv\Scripts\python.exe -m pytest tests\test_scene_director.py -v

# 3. Optional showcase MP4 (run_check=False for faster iteration)
#    Use snapshot_hyperframes_reel(...) first before rendering full MP4s.
```
