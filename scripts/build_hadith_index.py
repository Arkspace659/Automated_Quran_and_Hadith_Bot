"""Build a compact pre-filtered index of verified, non-stub Sahih Hadiths."""

from __future__ import annotations

import json
from pathlib import Path

import requests

from src.sources.hadith_client import (
    DEFAULT_HADITH_INDEX_PATH,
    HADITH_CDN_BASE,
    _has_authentic_grade,
    _is_chain_stub,
    parse_sunnah_reference,
)


def build_index(output_path: Path = DEFAULT_HADITH_INDEX_PATH) -> dict[str, list[dict]]:
    """Download Bukhari, Muslim, Tirmidhi & Abu Dawud and index verified, authentic non-stub entries."""
    index: dict[str, list[dict]] = {}

    for collection in ("bukhari", "muslim", "tirmidhi", "abudawud"):
        ar_resp = requests.get(f"{HADITH_CDN_BASE}/ara-{collection}.min.json", timeout=60)
        ar_resp.raise_for_status()
        en_resp = requests.get(f"{HADITH_CDN_BASE}/eng-{collection}.min.json", timeout=60)
        en_resp.raise_for_status()

        ar_map = {h["hadithnumber"]: h for h in ar_resp.json().get("hadiths", [])}
        en_map = {h["hadithnumber"]: h for h in en_resp.json().get("hadiths", [])}

        entries: list[dict] = []
        for hadith_num in sorted(k for k in ar_map if isinstance(k, int) and k in en_map):
            ar_entry = ar_map[hadith_num]
            en_entry = en_map[hadith_num]

            ar_num = ar_entry.get("arabicnumber")
            en_num = en_entry.get("arabicnumber")
            if ar_num is None or str(ar_num) != str(en_num):
                continue

            if ar_entry.get("reference") != en_entry.get("reference"):
                continue

            parsed = parse_sunnah_reference(ar_num)
            if parsed is None:
                continue
            _, sunnah_slug = parsed

            ar_text = (ar_entry.get("text") or "").strip()
            en_text = (en_entry.get("text") or "").strip()
            if not ar_text or not en_text:
                continue

            if _is_chain_stub(ar_text, en_text):
                continue

            if not _has_authentic_grade(collection, en_entry):
                continue

            entries.append(
                {
                    "n": hadith_num,
                    "slug": sunnah_slug,
                    "ar_len": len(ar_text),
                    "en_len": len(en_text),
                }
            )

        index[collection] = entries
        print(f"[OK] {collection}: indexed {len(entries)} verified non-stub hadiths")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"[OK] Wrote index to {output_path} ({output_path.stat().st_size / 1024:.1f} KB)")
    return index


if __name__ == "__main__":
    build_index()
