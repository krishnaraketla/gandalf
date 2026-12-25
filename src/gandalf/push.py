"""Web Push: a home's keys and the phones that asked to be told, and a notice sent when a Signal Fire
(or anything else that reports while the user is away) has something to say. Apple, Google and the
other push services carry it; the page does not need to be open."""

import base64
import json
import os
import time
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

GONE = {404, 410}  # the push service no longer knows this subscription
LOCAL = {"localhost", "127.0.0.1"}


def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def raw(key: ec.EllipticCurvePublicKey) -> bytes:
    return key.public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)


def contact(host: str = "") -> str:
    """A VAPID subject Apple will accept: the https name the phone used. localhost is refused."""
    for given in (host, *os.environ.get("GANDALF_HOSTS", "").split(",")):
        name = given.strip().lower().split("/")[0]
        if name.startswith("["):
            continue
        name = name.split(":")[0]
        if name and name not in LOCAL and not name.endswith(".localhost") and not name.endswith(".local"):
            return f"https://{name}"
    return ""


def load(root: Path) -> dict:
    """This home's push keys and subscriptions, made on first use."""
    path = Path(root) / "push.json"
    if path.exists():
        return json.loads(path.read_text())
    private = ec.generate_private_key(ec.SECP256R1())
    kept = {"private": b64(private.private_numbers().private_value.to_bytes(32, "big")),
            "public": b64(raw(private.public_key())), "to": []}
    save(root, kept)
    return kept


def remember(root: Path, host: str = "") -> dict:
    """Keeps the name the phone reached this home by, so a later fire can sign a push Apple will take."""
    kept = load(root)
    if (found := contact(host)) and kept.get("subject") != found:
        kept["subject"] = found
        save(root, kept)
    return kept


def save(root: Path, kept: dict) -> None:
    path = Path(root) / "push.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(kept))
    os.chmod(path, 0o600)


def private_key(kept: dict) -> ec.EllipticCurvePrivateKey:
    return ec.derive_private_key(int.from_bytes(unb64(kept["private"]), "big"), ec.SECP256R1())


def subscribe(root: Path, subscription: dict, host: str = "") -> None:
    """Keeps one phone's subscription. The same endpoint replaces the earlier copy."""
    endpoint, keys = str(subscription.get("endpoint", "")), subscription.get("keys") or {}
    if urlsplit(endpoint).scheme != "https" or not keys.get("p256dh") or not keys.get("auth"):
        raise ValueError("not a push subscription")
    kept = remember(root, host)
    kept["to"] = [one for one in kept["to"] if one.get("endpoint") != endpoint]
    kept["to"].append({"endpoint": endpoint, "keys": {"p256dh": keys["p256dh"], "auth": keys["auth"]}})
    save(root, kept)


def unsubscribe(root: Path, endpoint: str) -> None:
    kept = load(root)
    kept["to"] = [one for one in kept["to"] if one.get("endpoint") != endpoint]
    save(root, kept)


def told(root: Path, event: dict) -> None:
    """A line the web app can pick up, so an open page hears a fire the scheduler lit."""
    path = Path(root) / "told.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as kept:
        kept.write(json.dumps(event) + "\n")


def heading(event: dict) -> str:
    name = str(event.get("name") or "Gandalf")
    if event.get("type") == "fire":
        return "Signal Fire" if name == "notice" else f"Signal Fire · {name.replace('_', ' ')}"
    return name


def payload(event: dict) -> bytes:
    chat = event.get("chat") or ""
    return json.dumps({
        "title": heading(event),
        "text": str(event.get("text") or "")[:180],
        "url": f"/?chat={chat}" if chat else "/?view=fires",
        "tag": "gandalf",
    }).encode()


def hkdf(salt: bytes, ikm: bytes, info: bytes, length: int) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=length, salt=salt, info=info).derive(ikm)


def seal(subscription: dict, body: bytes) -> bytes:
    """The payload, locked for this subscription as RFC 8291 asks (aes128gcm)."""
    user = unb64(subscription["keys"]["p256dh"])
    auth = unb64(subscription["keys"]["auth"])
    local = ec.generate_private_key(ec.SECP256R1())
    public = raw(local.public_key())
    shared = local.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), user))
    ikm = hkdf(auth, shared, b"WebPush: info\x00" + user + public, 32)
    salt = os.urandom(16)
    nonce = hkdf(salt, ikm, b"Content-Encoding: nonce\x00", 12)
    locked = AESGCM(hkdf(salt, ikm, b"Content-Encoding: aes128gcm\x00", 16)).encrypt(nonce, body + b"\x02", None)
    return salt + (4096).to_bytes(4, "big") + bytes([len(public)]) + public + locked


def vapid(kept: dict, endpoint: str) -> dict:
    """The Authorization header that names this home to the push service (RFC 8292)."""
    site = urlsplit(endpoint)
    unsigned = f"{b64(json.dumps({'typ': 'JWT', 'alg': 'ES256'}, separators=(',', ':')).encode())}." \
               f"{b64(json.dumps({'aud': f'{site.scheme}://{site.netloc}', 'exp': int(time.time()) + 12 * 3600, 'sub': kept.get('subject') or contact() or 'https://gandalf.home'}, separators=(',', ':')).encode())}"
    der = private_key(kept).sign(unsigned.encode(), ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der)
    token = f"{unsigned}.{b64(r.to_bytes(32, 'big') + s.to_bytes(32, 'big'))}"
    return {"Authorization": f"vapid t={token}, k={kept['public']}", "TTL": "86400",
            "Urgency": "high", "Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream"}


async def shout(root: Path, event: dict) -> None:
    """Sends this event to every phone that asked. A subscription the service has forgotten is dropped.
    A push that fails never fails the fire."""
    kept = load(root)
    if not kept["to"]:
        return
    body, gone = payload(event), []
    async with httpx.AsyncClient(timeout=10) as client:
        for one in kept["to"]:
            try:
                reply = await client.post(one["endpoint"], content=seal(one, body), headers=vapid(kept, one["endpoint"]))
                if reply.status_code in GONE:
                    gone.append(one["endpoint"])
            except Exception:
                pass
    if gone:
        kept = load(root)
        kept["to"] = [one for one in kept["to"] if one["endpoint"] not in gone]
        save(root, kept)
