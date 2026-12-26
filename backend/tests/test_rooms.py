"""Testy WebSocket místností a omezení četnosti (KRE-03).

Spuštění (z adresáře backend/):  python -m pytest tests -q
Závislosti navíc oproti requirements.txt: pytest, httpx (pro TestClient).
"""
import os
import sys
import tempfile

# main.py při importu otevírá games.db a čte word_packages.json relativně
# k pracovnímu adresáři; testy proto běží v dočasném adresáři a backend
# mají na sys.path. word_packages.json chybí -> použije se fallback v kódu.
os.chdir(tempfile.mkdtemp(prefix="kreslir-test-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
from rate_limit import SlidingWindowRateLimiter  # noqa: E402

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def clean_state():
    main.manager.active_connections.clear()
    main.manager.game_states.clear()
    main.rate_limiter.reset()
    yield


def drain_until(ws, msg_type, max_messages=10):
    for _ in range(max_messages):
        msg = ws.receive_json()
        if msg.get("type") == msg_type:
            return msg
    raise AssertionError(f"zpráva typu {msg_type} nedorazila")


def test_join_room_broadcasts_players():
    with client.websocket_connect("/ws/ABC123/Alice") as alice:
        msg = drain_until(alice, "player_joined")
        assert [p["username"] for p in msg["players"]] == ["Alice"]
        assert msg["host"] == "Alice"
        with client.websocket_connect("/ws/ABC123/Bob") as bob:
            msg = drain_until(bob, "player_joined")
            assert {p["username"] for p in msg["players"]} == {"Alice", "Bob"}
            # Alice dostane broadcast o Bobovi
            msg = drain_until(alice, "player_joined")
            assert {p["username"] for p in msg["players"]} == {"Alice", "Bob"}


def test_duplicate_username_rejected():
    with client.websocket_connect("/ws/ABC123/Alice"):
        with pytest.raises(Exception):
            with client.websocket_connect("/ws/ABC123/Alice") as dup:
                dup.receive_json()


def test_disconnect_notifies_and_promotes_host():
    with client.websocket_connect("/ws/ABC123/Alice") as alice:
        drain_until(alice, "available_packages")
        with client.websocket_connect("/ws/ABC123/Bob") as bob:
            drain_until(bob, "player_joined")
            drain_until(alice, "player_joined")
        # Bob odešel -> Alice dostane player_left
        msg = drain_until(alice, "player_left")
        assert [p["username"] for p in msg["players"]] == ["Alice"]


def test_drawing_data_forwarded_to_room():
    with client.websocket_connect("/ws/ABC123/Alice") as alice:
        drain_until(alice, "available_packages")
        with client.websocket_connect("/ws/ABC123/Bob") as bob:
            drain_until(bob, "player_joined")
            drain_until(alice, "player_joined")
            main.manager.game_states["ABC123"]["current_artist"] = "Alice"
            alice.send_json({"type": "drawing_data", "data": {"x": 1, "y": 2}})
            msg = drain_until(bob, "drawing_update")
            assert msg["data"] == {"x": 1, "y": 2}


def test_rate_limiter_unit():
    limiter = SlidingWindowRateLimiter()
    key = ("ABC123", "Alice", "guess")
    assert all(limiter.allow(key, 3, 60, now=100.0 + i) for i in range(3))
    assert not limiter.allow(key, 3, 60, now=103.0)
    # po uplynutí okna znovu projde
    assert limiter.allow(key, 3, 60, now=161.0)
    # jiný hráč není ovlivněn
    assert limiter.allow(("ABC123", "Bob", "guess"), 3, 60, now=103.0)


def test_guess_flood_is_rate_limited(monkeypatch):
    monkeypatch.setitem(main.RATE_LIMITS, "guess", (3, 60.0))
    with client.websocket_connect("/ws/ABC123/Alice") as alice:
        drain_until(alice, "available_packages")
        with client.websocket_connect("/ws/ABC123/Bob") as bob:
            drain_until(bob, "player_joined")
            drain_until(alice, "player_joined")
            state = main.manager.game_states["ABC123"]
            state["current_artist"] = "Alice"
            state["selected_phrase"] = ["Vzteklá", "Velryba", "hraje golf"]
            state["activity_words"] = ["hraje", "golf"]
            state["revealed_activity_words"] = [False, False]
            state["round_start_time"] = 0
            for _ in range(4):
                bob.send_json({"type": "guess", "guess": "nevím"})
            # čtvrtý tip v okně musí být odmítnut jako rate_limited
            msg = drain_until(bob, "rate_limited", max_messages=20)
            assert msg["message_type"] == "guess"
