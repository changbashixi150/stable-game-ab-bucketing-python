"""Small Infrai REST client used by the game experiment example."""
import json
import os
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


BASE_URL = "https://api.infrai.cc"


def call(method: str, path: str, payload: dict | None = None) -> dict:
    """Make an authenticated call, validate the envelope, and retry 429s."""
    key = os.environ["INFRAI_API_KEY"]
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {key}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    for attempt in range(4):
        request = Request(f"{BASE_URL}{path}", data=body, headers=headers, method=method)
        try:
            with urlopen(request, timeout=20) as response:
                document = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            if exc.code != 429 or attempt == 3:
                raise RuntimeError(f"Infrai HTTP {exc.code}") from exc
            retry_after = exc.headers.get("Retry-After")
            delay = float(retry_after) if retry_after else 2**attempt
            time.sleep(delay)
            continue
        except URLError as exc:
            raise RuntimeError(f"Infrai request failed: {exc.reason}") from exc

        if not document.get("ok"):
            error = document.get("error") or {}
            raise RuntimeError(json.dumps(error, sort_keys=True))
        return document.get("data") or {}
    raise RuntimeError("request retry limit reached")


class _Flags:
    @staticmethod
    def get_value(key: str, default_value: object) -> dict:
        query = urlencode({"default_value": default_value})
        return call("GET", f"/v1/flags/get_value/{key}?{query}")


class _Infrai:
    flags = _Flags()


infrai = _Infrai()


def request_id() -> str:
    """Return a fresh client id for a write that may be retried."""
    return str(uuid.uuid4())
