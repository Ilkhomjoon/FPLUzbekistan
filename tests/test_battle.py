"""The Battle x FPLUzbekistan: post matni, havolalar va vaqt."""
from __future__ import annotations

import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

from bot import battle, config, storage
from bot.gw_review import Manager

SELF = 715763


def _m(rank, last, entry, team, gw_pts, total):
    return Manager(entry=entry, team=team, name="-", rank=rank, last_rank=last,
                   total=total, event_total=gw_pts)


ROWS = [_m(1, 1, 1125484, "fanfffchannel", 25, 910),
        _m(2, 2, 2599357, "Benefit Liga", 38, 900),
        _m(3, 4, 7850107, "Zenso team", 39, 860),
        _m(4, 3, SELF, "FPLUzbekistan", 13, 840),
        _m(5, 5, 6649470, "Oliy <Liga>", 10, 665)]


class PostTest(unittest.TestCase):
    def setUp(self):
        p = patch.object(config, "BATTLE_LINKS", "1125484=https://t.me/msafff")
        p.start()
        self.addCleanup(p.stop)
        self.text = battle.battle_post(15, ROWS, SELF, battle.links(),
                                       ("Dekabr", ROWS[2]))

    def test_teams_link_to_their_channels(self):
        self.assertIn('<a href="https://t.me/msafff">fanfffchannel</a>', self.text)
        self.assertIn('🎓 <a href="https://t.me/FPLUzbekistan">FPLUzbekistan</a>', self.text)

    def test_unlinked_teams_are_plain_and_escaped(self):
        self.assertIn("2. Benefit Liga — 900 (+38)", self.text)
        self.assertIn("Oliy &lt;Liga&gt;", self.text)

    def test_the_round_winner_and_the_experts(self):
        self.assertIn("🔥 Tur g'olibi: Zenso team — 39 ochko", self.text)
        self.assertIn("🎓 Ekspertlar: 13 ochko · 4-o'rin (▼1)", self.text)
        self.assertIn("Bu turda 4 jamoadan 3 tasi ekspertlardan ko'proq ochko to'pladi", self.text)

    def test_rank_moves_are_shown(self):
        self.assertIn("3. Zenso team — 860 (+39) ▲1", self.text)
        self.assertIn("1. <a href=\"https://t.me/msafff\">fanfffchannel</a> — 910 (+25)\n",
                      self.text)                      # o'zgarmagan — belgisiz

    def test_month_leader_and_ending(self):
        self.assertIn("📅 Dekabr peshqadami: Zenso team — 860 ochko", self.text)
        self.assertNotIn("kodi", self.text)          # liga yopiq — kod kerak emas
        self.assertEqual(self.text.splitlines()[-5:],
                         [config.tags(config.BATTLE_HASHTAG), ""] + config.footer().splitlines())

    def test_a_tie_names_every_winner(self):
        rows = ROWS + [_m(6, 6, 1, "Abduqayum", 39, 600)]
        text = battle.battle_post(15, rows, SELF, {})
        self.assertIn("Tur g'olibi: Zenso team, Abduqayum — 39 ochko", text)

    def test_experts_on_top_of_the_round(self):
        rows = [_m(1, 1, SELF, "FPLUzbekistan", 80, 900), _m(2, 2, 5, "Boshqa", 40, 850)]
        text = battle.battle_post(15, rows, SELF, {})
        self.assertIn("hech bir jamoa ekspertlardan ko'proq ochko to'play olmadi", text)

    def test_the_post_fits_telegram(self):
        rows = [_m(i, i, i, f"Jamoa nomi juda uzun {i}", 50, 900 - i) for i in range(1, 41)]
        self.assertLess(len(battle.battle_post(15, rows, SELF, battle.links())), 4096)


class MonthTest(unittest.TestCase):
    def test_the_phase_of_the_round_is_used(self):
        bootstrap = {"phases": [{"id": 1, "name": "Overall", "start_event": 1, "stop_event": 38},
                                {"id": 5, "name": "December", "start_event": 14, "stop_event": 18}]}
        with patch.object(battle, "standings_rows", return_value=("x", ROWS)) as rows:
            name, top = battle.month_leader(bootstrap, 15, 503479)
        self.assertEqual(name, "Dekabr")
        self.assertEqual(top.team, "fanfffchannel")
        self.assertEqual(rows.call_args.kwargs["phase"], 5)

    def test_a_failed_request_drops_the_line(self):
        bootstrap = {"phases": [{"id": 5, "name": "December", "start_event": 14, "stop_event": 18}]}
        with patch.object(battle, "standings_rows", side_effect=RuntimeError("x")):
            self.assertIsNone(battle.month_leader(bootstrap, 15, 503479))


def _tashkent(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=ZoneInfo(config.LOCAL_TZ))


class TimingTest(unittest.TestCase):
    def test_eighteen_oclock_after_an_early_review(self):
        moment = battle.post_moment(_tashkent("2026-12-14T15:05"), _tashkent("2026-12-14T17:50"))
        self.assertEqual(moment, _tashkent("2026-12-14T18:00"))

    def test_an_hour_after_a_late_review(self):
        moment = battle.post_moment(_tashkent("2026-12-14T17:40"), _tashkent("2026-12-14T17:50"))
        self.assertEqual(moment, _tashkent("2026-12-14T18:40"))


class RunTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.review = Path(tmp.name) / "gw_review.json"
        for name, value in (("BATTLE_STATE_FILE", Path(tmp.name) / "battle.json"),
                            ("GW_REVIEW_STATE_FILE", self.review),
                            ("BOT_TOKEN", "t"), ("CHANNEL_ID", "@x")):
            p = patch.object(config, name, value)
            p.start()
            self.addCleanup(p.stop)

    def _run(self, now, current=15, review_at="2026-12-14T15:05"):
        if review_at:
            storage.save(self.review, {"event": 15, "posted_at":
                                       _tashkent(review_at).astimezone(timezone.utc).isoformat()})
        bootstrap = {"events": [{"id": current, "is_current": True}], "phases": []}
        with patch.object(battle.fpl_api, "get_bootstrap", return_value=bootstrap), \
             patch.object(battle, "standings_rows", return_value=("The Battle", ROWS)), \
             patch.object(battle.waiter, "now_utc", return_value=_tashkent(now)), \
             patch.object(battle.waiter, "sleep_until", return_value=True) as sleep, \
             patch.object(battle.telegram, "send_message",
                          return_value={"message_id": 9}) as send:
            battle.run()
        return send, sleep

    def test_posts_once_after_the_review(self):
        send, sleep = self._run("2026-12-14T17:50")
        send.assert_called_once()
        self.assertEqual(sleep.call_args.args[0], _tashkent("2026-12-14T18:00"))
        send, _ = self._run("2026-12-14T17:55")
        send.assert_not_called()

    def test_waits_for_the_review(self):
        send, _ = self._run("2026-12-14T17:50", review_at=None)
        send.assert_not_called()

    def test_too_late_means_tomorrow(self):
        send, _ = self._run("2026-12-14T23:30")
        send.assert_not_called()
        self.assertEqual(storage.load(config.BATTLE_STATE_FILE, {}), {})

    def test_skipped_once_the_next_round_started(self):
        send, _ = self._run("2026-12-20T17:50", current=16)
        send.assert_not_called()
        self.assertTrue(storage.load(config.BATTLE_STATE_FILE, {}).get("skipped"))


if __name__ == "__main__":
    unittest.main()
