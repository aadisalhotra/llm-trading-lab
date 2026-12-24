"""The bundled VADER lexicon: identical to NLTK's, scores with no network, alerts if it can't load (H-OPS-242)."""
import hashlib
import json
import socket
from pathlib import Path

import nltk
import pytest

from src.alerts import events
from src.data import sentiment

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "third_party" / "nltk_data"
FIXTURE = ROOT / "tests" / "fixtures" / "vader_recorded_2026-12-23.json"


@pytest.fixture
def lexicon(monkeypatch):
    """Fresh analyzers, no network and only the given data folder. Returns (alerts, download calls)."""
    alerts, downloads = [], []

    def _blocked(*a, **k):
        raise OSError("network blocked")

    def _download(*a, **k):
        downloads.append(a)
        return False                                    # what nltk returns on an HTTP 503

    def _use(folder):
        nltk.data.clear_cache()                         # nltk keeps loaded files in memory
        monkeypatch.setattr(sentiment, "_analyzer", None)
        monkeypatch.setattr(sentiment, "_macro_analyzer", None)
        monkeypatch.setattr(sentiment, "_load_alerted", False)
        monkeypatch.setattr(nltk.data, "path", [str(folder)])
        monkeypatch.setattr(nltk, "download", _download)
        monkeypatch.setattr(socket, "create_connection", _blocked)
        monkeypatch.setattr(socket.socket, "connect", _blocked)
        monkeypatch.setattr(events, "dispatch_event", lambda *a, **k: alerts.append((a, k)))
        return alerts, downloads
    return _use


def test_the_file_is_nltks():
    data = (BUNDLE / "sentiment" / "vader_lexicon.zip").read_bytes()
    sha = "8adba4294eef3964d820bf655e37e61bdc3a341994356af59b74fb3b4a36ce5c"
    assert (len(data), hashlib.sha256(data).hexdigest()) == (90486, sha)
    readme = (BUNDLE / "README.md").read_text(encoding="utf-8")
    assert sha in readme and "MIT" in readme and (BUNDLE / "LICENSE_vaderSentiment.txt").exists()


def test_scores_with_the_network_blocked(lexicon):
    alerts, downloads = lexicon(BUNDLE)
    assert sentiment.score_headline("Shares surge on excellent profit") > 0.5
    assert sentiment.score_macro_headline("Missiles hit the capital as war begins") < -0.5
    assert (alerts, downloads) == ([], [])


def test_a_recorded_ticks_scores_are_unchanged(lexicon):
    """The headlines and the scores every model was shown, 2026-12-23 09:30 tick."""
    lexicon(BUNDLE)
    day = json.loads(FIXTURE.read_text(encoding="utf-8"))
    got = sentiment.compute_sentiment_dict(day["headlines"])
    assert got.keys() == day["news_sentiment"].keys() and len(got) >= 60
    for ticker, score in day["news_sentiment"].items():
        assert got[ticker] == pytest.approx(score, abs=1e-12), ticker


@pytest.mark.parametrize("score", [sentiment.score_headline, sentiment.score_macro_headline])
def test_a_failed_load_alerts_once_and_still_returns(lexicon, tmp_path, score):
    alerts, downloads = lexicon(tmp_path)
    assert [score("Shares surge on excellent profit") for _ in range(3)] == [0.0] * 3
    assert len(downloads) == 3                          # each headline tries again, as before
    (args, kwargs), = alerts
    assert args[:2] == ("sentiment_lexicon", "CRITICAL") and "0.00" in args[3]


def test_an_alert_that_fails_does_not_stop_the_tick(lexicon, tmp_path, monkeypatch):
    lexicon(tmp_path)
    monkeypatch.setattr(events, "dispatch_event", lambda *a, **k: 1 / 0)
    assert sentiment.score_headline("Shares surge") == 0.0


@pytest.mark.parametrize("name", ["intraday.yml", "tests.yml"])
def test_the_workflows_point_at_the_file(name):
    text = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
    assert "\nenv:\n  NLTK_DATA: third_party/nltk_data\n" in text
    assert "working-directory" not in text              # the path is relative to the repo root
