"""Har bir post bir xil tugaydi: hashtag, bot iqtibosi, kanal nomi."""
from __future__ import annotations

import unittest
from unittest.mock import patch

from bot import config
from bot.formatting import price_change_post


class FooterTest(unittest.TestCase):
    def test_the_quote_sits_between_blank_lines(self):
        lines = config.footer().splitlines()
        self.assertEqual(lines, [
            "<blockquote>@FPLUzbekistan_bot — Sizning tahlillaringizga ko'makchi</blockquote>",
            "",
            "@FPLUzbekistan",
        ])

    def test_an_empty_promo_restores_the_old_ending(self):
        with patch.object(config, "BOT_PROMO", ""):
            self.assertEqual(config.footer(), config.CHANNEL_TAG)

    def test_the_promo_is_escaped_for_html(self):
        with patch.object(config, "BOT_PROMO", "a < b & c"):
            self.assertIn("a &lt; b &amp; c", config.footer())

    def test_a_real_post_ends_with_tags_quote_and_channel(self):
        text = price_change_post([{"name": "Saka", "team": "ARS", "old": 95, "new": 96}], "up")
        tail = text.splitlines()[-5:]
        self.assertTrue(tail[0].startswith("#"))           # hashtaglar
        self.assertEqual(tail[1], "")                       # bo'sh qator
        self.assertTrue(tail[2].startswith("<blockquote>"))  # bot iqtibosi
        self.assertEqual(tail[3], "")                       # bo'sh qator
        self.assertEqual(tail[4], config.CHANNEL_TAG)       # kanal nomi


if __name__ == "__main__":
    unittest.main()
