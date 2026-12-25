import json

import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from gandalf.agent.unattended import lighter
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.push import b64, contact, heading, load, payload, raw, remember, seal, subscribe, unb64, unsubscribe, vapid
from gandalf.push import hkdf
from gandalf.signal_fire import light_due
from gandalf.spellbook import Fire

FLOWERS = Fire(name="flowers", when="2026-12-15 17:00", remind="Buy flowers")


def phone():
    """A made-up phone: a subscription whose private keys the test still holds, so a sealed payload can be opened."""
    private = ec.generate_private_key(ec.SECP256R1())
    auth = b"0123456789abcdef"
    return private, auth, {"endpoint": "https://push.example/sub", "keys": {"p256dh": b64(raw(private.public_key())), "auth": b64(auth)}}


def opened(private, auth, body: bytes) -> bytes:
    salt, rest = body[:16], body[16:]
    public, locked = rest[5:5 + rest[4]], rest[5 + rest[4]:]
    user = raw(private.public_key())
    shared = private.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), public))
    ikm = hkdf(auth, shared, b"WebPush: info\x00" + user + public, 32)
    plain = AESGCM(hkdf(salt, ikm, b"Content-Encoding: aes128gcm\x00", 16)).decrypt(
        hkdf(salt, ikm, b"Content-Encoding: nonce\x00", 12), locked, None)
    assert plain.endswith(b"\x02")
    return plain[:-1]


def test_a_home_keeps_one_pair_of_push_keys(home):
    first = load(home.root)
    assert first["public"] and first["to"] == []
    assert load(home.root) == first
    assert (home.root / "push.json").stat().st_mode & 0o777 == 0o600


def test_a_payload_is_sealed_so_only_that_phone_can_open_it(home):
    private, auth, subscription = phone()
    event = {"type": "fire", "name": "flowers", "text": "Buy flowers", "chat": "abc123abc123"}
    locked = seal(subscription, payload(event))
    assert json.loads(opened(private, auth, locked)) == json.loads(payload(event))
    other, _, _ = phone()
    with pytest.raises(Exception):
        opened(other, auth, locked)


def test_the_vapid_header_names_this_home(home):
    kept = remember(home.root, "gandalf.example")
    headers = vapid(kept, "https://web.push.apple.com/QWER")
    token = headers["Authorization"].split("t=", 1)[1].split(",", 1)[0]
    claims = json.loads(unb64(token.split(".")[1]))
    assert headers["Authorization"].startswith("vapid t=") and kept["public"] in headers["Authorization"]
    assert headers["Content-Encoding"] == "aes128gcm"
    assert claims["sub"] == "https://gandalf.example"
    assert contact("127.0.0.1") == "" and contact("localhost") == ""


def test_a_subscription_is_kept_and_can_be_dropped(home):
    _, _, subscription = phone()
    subscribe(home.root, subscription)
    subscribe(home.root, subscription)  # the same phone again is still one
    assert [one["endpoint"] for one in load(home.root)["to"]] == [subscription["endpoint"]]
    unsubscribe(home.root, subscription["endpoint"])
    assert load(home.root)["to"] == []
    with pytest.raises(ValueError):
        subscribe(home.root, {"endpoint": "http://not-secure", "keys": subscription["keys"]})


def test_a_fire_says_what_it_is_and_where_to_open_it():
    assert heading({"type": "fire", "name": "buy_flowers"}) == "Signal Fire · buy flowers"
    assert heading({"type": "fire", "name": "notice"}) == "Signal Fire"
    body = json.loads(payload({"type": "fire", "name": "flowers", "text": "Buy flowers", "chat": "abc123abc123"}))
    assert body["url"] == "/?chat=abc123abc123" and body["title"].startswith("Signal Fire")


async def test_a_reminder_is_left_for_the_web_app_and_pushed_when_a_phone_asked(home, monkeypatch):
    sent = []

    async def shout(root, event):
        sent.append(event)

    monkeypatch.setattr("gandalf.push.shout", shout)
    home.spellbook.save(FLOWERS)
    light = lighter(home, Doorkeeper(FixedGate(True)), None, {}, {})  # the scheduler: no page
    await light_due(home.spellbook, home.record, light, FLOWERS.at)
    kept = json.loads((home.root / "told.jsonl").read_text())
    assert kept["type"] == "fire" and kept["text"] == "Buy flowers"
    assert sent == [{"type": "fire", "name": "flowers", "text": "Buy flowers", "chat": ""}]
