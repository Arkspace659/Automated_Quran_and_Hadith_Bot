"""Deterministic selective gold keyword highlighting for bilingual captions."""

from __future__ import annotations

import html
import re

_ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_PUNCT_STRIP_RE = re.compile(r"^[\W_]+|[\W_]+$", re.UNICODE)

# High-signal spiritual/thematic roots & words for selective gold emphasis.
_GOLD_KEYWORDS_AR: frozenset[str] = frozenset(
    {
        "الله",
        "رب",
        "ربنا",
        "الحق",
        "الرحمن",
        "الرحيم",
        "الرحمة",
        "الصبر",
        "صالحا",
        "صالح",
        "حولك",
        "قوتك",
        "حمل",
        "النور",
        "نور",
        "الهداية",
        "هدى",
        "القلب",
        "قلوب",
        "الجنة",
        "الذكر",
        "الدعاء",
        "التقوى",
        "الإيمان",
        "السلام",
        "القرآن",
        "الرسول",
        "محمد",
        "صلى",
        "سلم",
        "مغفرة",
        "غفور",
        "شكور",
        "توكل",
        "يقين",
        "حكمة",
    }
)

_GOLD_KEYWORDS_EN: frozenset[str] = frozenset(
    {
        "allah",
        "lord",
        "truth",
        "power",
        "strength",
        "righteousness",
        "righteous",
        "mercy",
        "merciful",
        "patience",
        "patient",
        "light",
        "guidance",
        "guided",
        "heart",
        "hearts",
        "peace",
        "paradise",
        "prayer",
        "faith",
        "trust",
        "forgive",
        "forgiveness",
        "wisdom",
        "prophet",
        "quran",
        "grateful",
        "gratitude",
        "burden",
        "load",
        "dawn",
        "hope",
    }
)

_STOPWORDS_EN: frozenset[str] = frozenset(
    {
        "about",
        "after",
        "among",
        "because",
        "before",
        "between",
        "could",
        "every",
        "first",
        "great",
        "other",
        "should",
        "their",
        "there",
        "these",
        "those",
        "through",
        "under",
        "where",
        "which",
        "while",
        "would",
    }
)


def _strip_arabic_diacritics(word: str) -> str:
    cleaned = _ARABIC_DIACRITICS_RE.sub("", word)
    return _PUNCT_STRIP_RE.sub("", cleaned)


def _normalize_en(word: str) -> str:
    return _PUNCT_STRIP_RE.sub("", word).lower()


def _select_indices(
    tokens: list[str],
    normalize_fn,
    lexicon: frozenset[str],
    max_highlights: int,
    min_fallback_len: int,
) -> set[int]:
    matched: list[int] = []
    for idx, token in enumerate(tokens):
        norm = normalize_fn(token)
        if norm and norm in lexicon:
            matched.append(idx)
        elif norm and any(norm.startswith(k) and len(k) >= 4 for k in lexicon):
            matched.append(idx)

    if matched:
        return set(matched[:max_highlights])

    # Deterministic fallback: pick up to max_highlights longest meaningful words.
    candidates = [
        (len(normalize_fn(tok)), idx)
        for idx, tok in enumerate(tokens)
        if len(normalize_fn(tok)) >= min_fallback_len
        and normalize_fn(tok) not in _STOPWORDS_EN
    ]
    candidates.sort(key=lambda item: (-item[0], item[1]))
    return {idx for _, idx in candidates[:max_highlights]}


def highlight_keywords_ar(text: str, max_highlights: int = 3) -> str:
    """Return HTML-escaped Arabic text with selective gold-highlighted keywords."""
    raw = (text or "").strip()
    if not raw:
        return ""
    tokens = raw.split()
    selected = _select_indices(
        tokens,
        _strip_arabic_diacritics,
        _GOLD_KEYWORDS_AR,
        max_highlights=max_highlights,
        min_fallback_len=4,
    )
    rendered: list[str] = []
    for idx, token in enumerate(tokens):
        escaped = html.escape(token)
        if idx in selected:
            rendered.append(f'<span class="gold-hl">{escaped}</span>')
        else:
            rendered.append(escaped)
    return " ".join(rendered)


def highlight_keywords_en(text: str, max_highlights: int = 3) -> str:
    """Return HTML-escaped English text with selective gold-highlighted keywords."""
    raw = (text or "").strip()
    if not raw:
        return ""
    tokens = raw.split()
    selected = _select_indices(
        tokens,
        _normalize_en,
        _GOLD_KEYWORDS_EN,
        max_highlights=max_highlights,
        min_fallback_len=6,
    )
    rendered: list[str] = []
    for idx, token in enumerate(tokens):
        escaped = html.escape(token)
        if idx in selected:
            rendered.append(f'<span class="gold-hl">{escaped}</span>')
        else:
            rendered.append(escaped)
    return " ".join(rendered)


# Arabic calligraphic Kashida (tatweel) rules for authentic Andalusi "long words" style.
_AR_DUAL_JOINERS: frozenset[str] = frozenset("بتثجحخسشصضطظعغفقكلمنهيئ")
_AR_PREFERRED_STRETCHERS: frozenset[str] = frozenset("سشصضبتثنفقكعغم")
_AR_ALEF_SET: frozenset[str] = frozenset("اأإآٱ")
_AR_BASE_LETTER_RE = re.compile(r"[\u0621-\u063A\u0641-\u064A]")
_AR_DIACRITIC_SET: frozenset[str] = frozenset(
    chr(c) for c in (*range(0x064B, 0x0660), 0x0670, *range(0x06D6, 0x06EE))
)
_NO_ELONGATE_WORDS: frozenset[str] = frozenset(
    {"الله", "لله", "بالله", "والله", "تالله", "فالله", "للّه", "اللهم"}
)


def elongate_andalusi_word(word: str, *, stretch: int = 2) -> str:
    """Insert tasteful calligraphic Kashida (ـ) into an eligible Arabic word.

    Preserves all diacritics attached to their host letters, never breaks lam-alef
    ligatures, and leaves sacred names (Allah / ﷺ) and short particles untouched.
    """
    raw = word or ""
    if not raw or "\uFDFA" in raw or "\u0640" in raw:
        return raw
    norm = _strip_arabic_diacritics(raw)
    if len(norm) < 4 or norm in _NO_ELONGATE_WORDS:
        return raw

    # Parse into (base_char, trailing_marks) clusters so diacritics stay attached.
    clusters: list[tuple[str, str]] = []
    i = 0
    while i < len(raw):
        ch = raw[i]
        j = i + 1
        while j < len(raw) and raw[j] in _AR_DIACRITIC_SET:
            j += 1
        clusters.append((ch, raw[i + 1 : j]))
        i = j

    # Identify eligible joining positions between cluster k and cluster k+1.
    preferred_pos: list[int] = []
    fallback_pos: list[int] = []
    for k in range(len(clusters) - 1):
        cur_ch = clusters[k][0]
        nxt_ch = clusters[k + 1][0]
        if cur_ch not in _AR_DUAL_JOINERS:
            continue
        if not _AR_BASE_LETTER_RE.match(nxt_ch):
            continue
        if cur_ch == "ل" and nxt_ch in _AR_ALEF_SET:
            continue
        if cur_ch in _AR_PREFERRED_STRETCHERS and k >= 1:
            preferred_pos.append(k)
        elif k >= 1:
            fallback_pos.append(k)

    candidates = preferred_pos or fallback_pos
    if not candidates:
        return raw

    chosen_k = candidates[-1] if len(candidates) <= 2 else candidates[len(candidates) // 2]
    kashida = "\u0640" * (max(1, stretch) if len(norm) >= 5 else 1)

    out_parts: list[str] = []
    for k, (ch, marks) in enumerate(clusters):
        out_parts.append(ch + marks)
        if k == chosen_k:
            out_parts.append(kashida)
    return "".join(out_parts)


def elongate_andalusi_phrase(text: str, *, stretch: int = 2) -> str:
    """Apply tasteful Andalusi calligraphic Kashida elongation across an Arabic phrase."""
    if not text or not text.strip():
        return text
    return " ".join(elongate_andalusi_word(tok, stretch=stretch) for tok in text.split())
