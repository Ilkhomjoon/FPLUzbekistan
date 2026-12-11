"""Jamoa yangiliklari kanaldagi oxirgi postdan kamida 1 soat keyin chiqadi."""
from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from bot import channel_feed, config, team_news

UTC = timezone.utc


def _post(num: int, when: str, service: bool = False) -> str:
    klass = "tgme_widget_message js-widget_message" + (" service_message" if service else "")
    return (f'<div class="tgme_widget_message_wrap js-widget_message_wrap">'
            f'<div class="{klass}" data-post="FPLUzbekistan/{num}">'
            f'<div class="tgme_widget_message_text">matn</div>'
            f'<a class="tgme_widget_message_date" href="https://t.me/FPLUzbekistan/{num}">'
            f'<time datetime="{when}" class="time">--:--</time></a></div></div>')


class FeedTest(unittest.TestCase):
    def test_the_newest_post_wins(self):
        html = (_post(1, "2026-12-10T18:00:00+00:00") + _post(2, "2026-12-11T01:00:00+00:00")
                + _post(3, "2026-12-10T22:30:00+00:00"))
        self.assertEqual(channel_feed.latest_post_time(html),
                         datetime(2026, 12, 11, 1, 0, tzinfo=UTC))

    def test_a_pin_notice_is_not_a_post(self):
        html = _post(1, "2026-12-10T18:00:00+00:00") + _post(2, "2026-12-11T06:17:00+00:00", True)
        self.assertEqual(channel_feed.latest_post_time(html),
                         datetime(2026, 12, 10, 18, 0, tzinfo=UTC))

    def test_an_unknown_page_gives_nothing(self):
        self.assertIsNone(channel_feed.latest_post_time("<html>boshqa sahifa</html>"))
        self.assertIsNone(channel_feed.latest_post_time(""))

    def test_the_page_url_comes_from_the_channel_tag(self):
        self.assertEqual(channel_feed.page_url("@FPLUzbekistan"), "https://t.me/s/FPLUzbekistan")


def _bootstrap(deadline: datetime | None) -> dict:
    events = []
    if deadline:
        events = [{"id": 16, "is_next": True,
                   "deadline_time": deadline.isoformat().replace("+00:00", "Z")}]
    return {"events": events, "elements": []}


class GateTest(unittest.TestCase):
    NOW = datetime(2026, 12, 11, 10, 0, tzinfo=UTC)

    def gate(self, last_minutes_ago, deadline_in=None):
        deadline = self.NOW + timedelta(minutes=deadline_in) if deadline_in else None
        last = self.NOW - timedelta(minutes=last_minutes_ago) if last_minutes_ago is not None else None
        return team_news.publish_gate(_bootstrap(deadline), now=self.NOW,
                                      last_post=lambda: last)

    def test_a_recent_post_holds_the_news(self):
        self.assertEqual(self.gate(20), self.NOW + timedelta(minutes=40))

    def test_an_old_post_lets_it_through(self):
        self.assertIsNone(self.gate(61))

    def test_an_unknown_last_post_does_not_block(self):
        self.assertIsNone(self.gate(None))

    def test_the_last_hour_before_the_deadline_is_free(self):
        self.assertIsNone(self.gate(5, deadline_in=45))

    def test_the_hold_ends_when_the_free_hour_starts(self):
        # deadline 100 daqiqadan keyin, oxirgi post 10 daqiqa oldin:
        # oraliq 50 daqiqadan keyin tugardi, erkin oyna esa 40 daqiqadan keyin boshlanadi
        self.assertEqual(self.gate(10, deadline_in=100), self.NOW + timedelta(minutes=40))

    def test_zero_switches_the_rule_off(self):
        with patch.object(config, "NEWS_POST_GAP", 0):
            self.assertIsNone(self.gate(1))


TEAMS = {1: {"short_name": "MCI"}}


def _player(status="a", chance=None, news=""):
    return {"id": 1, "web_name": "Haaland", "team": 1, "selected_by_percent": "54.0",
            "status": status, "chance_of_playing_next_round": chance, "news": news}


def _feed(player):
    return {"elements": [player], "events": [], "teams": [{"id": 1, "short_name": "MCI"}]}


class HoldTest(unittest.TestCase):
    def setUp(self):
        self.sent = []
        p = patch.object(team_news.telegram, "send_message",
                         side_effect=lambda text, **kw: self.sent.append(text) or {})
        p.start()
        self.addCleanup(p.stop)

    def test_held_news_waits_then_goes_out_at_once(self):
        until = datetime(2026, 12, 11, 11, 0, tzinfo=UTC)
        state = team_news.check_once({}, _feed(_player()), TEAMS)
        injured = _feed(_player("i", 0, "Knee injury"))
        state = team_news.check_once(state, injured, TEAMS, gate=lambda: until)
        state = team_news.check_once(state, injured, TEAMS, gate=lambda: until)
        self.assertEqual(self.sent, [])                         # tasdiqlandi, lekin kutyapti
        self.assertEqual(state["hold_until"], until.isoformat())
        self.assertEqual(state["players"]["1"]["status"], "a")  # kanalga hali aytilmagan

        state = team_news.check_once(state, injured, TEAMS, gate=lambda: None)
        self.assertEqual(len(self.sent), 1)                     # ruxsat — darhol chiqdi
        self.assertNotIn("hold_until", state)
        self.assertEqual(state["players"]["1"]["status"], "i")

    def test_the_gate_is_asked_only_when_there_is_news(self):
        asked = []
        state = team_news.check_once({}, _feed(_player()), TEAMS)
        team_news.check_once(state, _feed(_player()), TEAMS,
                             gate=lambda: asked.append(1))
        self.assertEqual(asked, [])                             # sahifa bekorga ochilmaydi


if __name__ == "__main__":
    unittest.main()


class RunLoopTest(unittest.TestCase):
    """Oddiy (deadline uzoq) rejimda jarayon ruxsatni kutib, o'zi chiqaradi."""

    def test_the_same_run_posts_when_the_gap_ends(self):
        until = datetime(2026, 12, 11, 11, 0, tzinfo=UTC)
        states = iter([{"players": {"1": {}}, "hold_until": until.isoformat()},
                       {"players": {"1": {}}}])
        slept = []
        with patch.object(config, "BOT_TOKEN", "t"), \
             patch.object(config, "CHANNEL_ID", "@x"), \
             patch.object(team_news.fpl_api, "get_bootstrap", return_value=_bootstrap(None)), \
             patch.object(team_news.fpl_api, "teams_by_id", return_value=TEAMS), \
             patch.object(team_news.storage, "load", return_value={}), \
             patch.object(team_news.storage, "save"), \
             patch.object(team_news, "round_in_play", return_value=False), \
             patch.object(team_news, "rush_mode", return_value=False), \
             patch.object(team_news.waiter, "in_window", return_value=True), \
             patch.object(team_news, "settle_after_round", side_effect=lambda s, b: s), \
             patch.object(team_news, "check_once", side_effect=lambda *a, **k: next(states)) as check, \
             patch.object(team_news.waiter, "sleep_until",
                          side_effect=lambda t, **k: slept.append(t) or True):
            self.assertEqual(team_news.run(), 0)
        self.assertEqual(check.call_count, 2)
        self.assertEqual(slept, [until])
