"""Offer timers must not outlive their test or read another test's database (INK-228)."""

import threading
import time

from inkbridge.api import offers as offers_api


def _timers_alive() -> list[threading.Thread]:
    return [t for t in threading.enumerate() if t.name == offers_api._TIMER_NAME]


def test_scan_armed_for_one_database_does_not_open_the_next(monkeypatch, tmp_path):
    monkeypatch.setattr(offers_api, "DETECT_DEBOUNCE_S", 0.05)
    later = tmp_path / "later.db"
    monkeypatch.setenv("INKBRIDGE_DB", str(tmp_path / "armed.db"))
    offers_api.schedule_scan("doc-ink228")
    monkeypatch.setenv("INKBRIDGE_DB", str(later))  # the next test's database
    time.sleep(0.4)
    assert not later.exists()
    offers_api.stop()


def test_stop_cancels_pending_timers(monkeypatch, tmp_path):
    monkeypatch.setattr(offers_api, "DETECT_DEBOUNCE_S", 60)
    monkeypatch.setenv("INKBRIDGE_DB", str(tmp_path / "api.db"))
    offers_api.schedule_scan("doc-ink228")
    assert _timers_alive()
    offers_api.stop()
    assert _timers_alive() == []
    assert offers_api._scans == {}
