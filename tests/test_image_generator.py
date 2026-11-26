"""Integration test for Playwright bilingual image card rendering."""

from __future__ import annotations

import struct

from src.image_generator import generate_post_image
from src.models import PostContent


def _read_png_dimensions(path) -> tuple[int, int]:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def test_generate_post_image_renders_exact_dimensions(tmp_path):
    post = PostContent(
        id="hadith:bukhari:1",
        content_type="hadith",
        arabic_text="إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ، وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى",
        english_text="The reward of deeds depends upon the intentions and every person will get the reward according to what he has intended.",
        reference_ar="صحيح البخاري - حديث رقم ١",
        reference_en="Sahih al-Bukhari 1",
    )

    out_path = tmp_path / "test_card.png"
    rendered = generate_post_image(post=post, output_path=out_path, theme="emerald_gold")

    assert rendered.exists()
    assert rendered.stat().st_size > 10_000
    assert _read_png_dimensions(rendered) == (1080, 1350)
