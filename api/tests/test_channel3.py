"""Channel3 client (app/channel3.py) against a fake transport: no network, no credits."""

import json
import logging
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from app.channel3 import Channel3AuthError, Channel3Client, Channel3Error, Channel3QuotaError, parse_search_response

KEY = "sk-test-not-a-real-key"

# Shaped like the SearchResponse / Product / ProductOffer / Price schemas in
# https://channel3.mintlify.dev/docs/api-reference/v1/search.md
SEARCH_RESPONSE = {
    "products": [
        {
            "id": "p1",
            "title": "Kreg Pocket-Hole Jig 320",
            "images": [
                {"url": "https://img.example.com/side.jpg", "is_main_image": False},
                {"url": "https://img.example.com/main.jpg", "cleaned_url": "https://cdn.example.com/main.png",
                 "is_main_image": True},
            ],
            "offers": [
                {"url": "https://buy.example.com/a", "domain": "www.homedepot.com",
                 "price": {"price": 39.98, "compare_at_price": None, "currency": "USD"},
                 "availability": "InStock", "condition": "new", "max_commission_rate": 0.03},
                {"url": "https://buy.example.com/b", "domain": "lowes.com",
                 "price": {"amount": 41, "currency": "usd"}, "availability": "OutOfStock"},
                {"url": "https://buy.example.com/c", "domain": "broken.com", "price": {"currency": "USD"}},
            ],
        },
        {"id": "", "title": "no id, dropped"},
    ],
    "next_page_token": None,
}


def usage_body(total: int) -> dict:
    return {"endpoints": ["search"], "days": [], "total_requests": total,
            "start_date": "2026-10-30T00:00:00Z", "end_date": "2026-12-01T00:00:00Z", "timezone": "UTC"}


class FakeSend:
    """Answers /v1/search with ``status``/``body`` and /v1/reporting/usage with ``usage``.

    ``requests`` holds only the searches (the calls that cost a credit).
    """

    def __init__(self, status: int = 200, body: object = SEARCH_RESPONSE, usage: int = 0,
                 usage_status: int = 200, usage_raw: bytes | None = None) -> None:
        self.status = status
        self.body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.usage = usage
        self.usage_status = usage_status
        self.usage_raw = usage_raw
        self.requests: list[tuple[urllib.request.Request, float]] = []
        self.usage_requests: list[urllib.request.Request] = []

    def __call__(self, request: urllib.request.Request, timeout: float) -> tuple[int, bytes]:
        if urllib.parse.urlsplit(request.full_url).path == "/v1/reporting/usage":
            self.usage_requests.append(request)
            raw = self.usage_raw if self.usage_raw is not None else json.dumps(usage_body(self.usage)).encode()
            return self.usage_status, raw
        self.requests.append((request, timeout))
        return self.status, self.body


def client(send: FakeSend, limit: int = 900, **kwargs) -> Channel3Client:
    return Channel3Client(KEY, credit_limit=limit, send=send, **kwargs)


def test_search_request_matches_the_docs() -> None:
    send = FakeSend()
    client(send, timeout=7.5).search("Kreg pocket hole jig 320", limit=99)
    (request, timeout), = send.requests
    assert request.full_url == "https://api.trychannel3.com/v1/search"
    assert request.get_method() == "POST"
    assert request.get_header("X-api-key") == KEY  # urllib capitalizes header names
    assert request.get_header("Content-type") == "application/json"
    assert json.loads(request.data) == {
        "query": "Kreg pocket hole jig 320",
        "limit": 30,  # clamped to the documented max
        "config": {"country": "US", "currency": "USD"},
    }
    assert timeout == 7.5


def test_parses_products_offers_and_images() -> None:
    products = client(FakeSend()).search("jig")
    assert [p.id for p in products] == ["p1"]
    product = products[0]
    assert product.image_url == "https://cdn.example.com/main.png"  # main image, cleaned variant
    assert [(o.domain, o.price, o.currency, o.availability) for o in product.offers] == [
        ("www.homedepot.com", Decimal("39.98"), "USD", "InStock"),
        ("lowes.com", Decimal("41"), "USD", "OutOfStock"),  # price.amount variant from the Offer guide
    ]


def test_image_falls_back_to_first_url() -> None:
    [product] = parse_search_response({"products": [{"id": "x", "title": "t", "images": [{"url": "https://a/1.jpg"}]}]})
    assert product.image_url == "https://a/1.jpg"
    [product] = parse_search_response({"products": [{"id": "x", "title": "t"}]})
    assert product.image_url is None and product.offers == ()


@pytest.mark.parametrize("status", [401, 402])
def test_auth_and_credit_errors_stop(status: int) -> None:
    send = FakeSend(status, {"detail": "You have used all of your free credits."})
    with pytest.raises(Channel3AuthError) as exc:
        client(send).search("x")
    assert exc.value.status == status
    assert KEY not in str(exc.value)


def test_other_errors_raise_without_the_key(caplog) -> None:
    caplog.set_level(logging.DEBUG)
    with pytest.raises(Channel3Error) as exc:
        client(FakeSend(500, b"<html>oops</html>")).search("x")
    assert exc.value.status == 500
    assert not isinstance(exc.value, Channel3AuthError)
    assert KEY not in str(exc.value)
    assert KEY not in caplog.text


def test_non_json_200_is_an_error() -> None:
    with pytest.raises(Channel3Error):
        client(FakeSend(200, b"not json")).search("x")


def test_key_never_in_repr() -> None:
    assert KEY not in repr(client(FakeSend()))


def test_from_env(monkeypatch) -> None:
    monkeypatch.delenv("CHANNEL3_API_KEY", raising=False)
    with pytest.raises(Channel3Error, match="CHANNEL3_API_KEY is not set"):
        Channel3Client.from_env()
    monkeypatch.setenv("CHANNEL3_API_KEY", f"  {KEY}\n")
    send = FakeSend()
    Channel3Client.from_env(send=send).search("x")
    assert send.requests[0][0].get_header("X-api-key") == KEY


# --- monthly credit quota -------------------------------------------------------------------


class Clock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t


def test_search_under_the_limit_reads_usage_then_searches() -> None:
    send = FakeSend(usage=899)
    client(send, limit=900).search("x")
    assert len(send.usage_requests) == 1 and len(send.requests) == 1


def test_at_the_limit_nothing_is_sent() -> None:
    send = FakeSend(usage=900)
    with pytest.raises(Channel3QuotaError, match="limit reached"):
        client(send, limit=900).search("x")
    assert send.requests == []


def test_quota_error_stops_callers_like_an_out_of_credits_error() -> None:
    assert issubclass(Channel3QuotaError, Channel3AuthError)


def test_searches_between_usage_readings_are_counted_locally() -> None:
    send = FakeSend(usage=1)
    c = client(send, limit=3)
    c.search("a")
    c.search("b")
    with pytest.raises(Channel3QuotaError):
        c.search("c")
    assert len(send.requests) == 2 and len(send.usage_requests) == 1


def test_a_failed_search_still_counts() -> None:
    send = FakeSend(500, b"oops", usage=0)
    c = client(send, limit=1)
    with pytest.raises(Channel3Error):
        c.search("a")
    with pytest.raises(Channel3QuotaError):
        c.search("b")
    assert len(send.requests) == 1


def test_a_lagging_usage_reading_never_lowers_the_count() -> None:
    clock = Clock()
    send = FakeSend(usage=1)
    c = client(send, limit=3, clock=clock)
    c.search("a")
    c.search("b")
    clock.t += 3600  # reading expires; the provider still reports 1 (it hasn't seen our 2 yet)
    with pytest.raises(Channel3QuotaError):
        c.search("c")
    assert len(send.usage_requests) == 2 and len(send.requests) == 2


def test_a_fresh_reading_sees_other_spenders() -> None:
    clock = Clock()
    send = FakeSend(usage=0)
    c = client(send, limit=10, clock=clock)
    assert c.remaining_credits() == 10
    send.usage = 9  # the price script spent elsewhere on the same account
    assert c.remaining_credits() == 10  # reading still fresh
    clock.t += 3600
    assert c.remaining_credits() == 1


@pytest.mark.parametrize("fake", [
    FakeSend(usage_status=500),
    FakeSend(usage_status=401),
    FakeSend(usage_status=402),
    FakeSend(usage_raw=b"not json"),
    FakeSend(usage_raw=b'{"total_requests": "12"}'),
    FakeSend(usage_raw=b'{"days": []}'),
])
def test_unreadable_usage_fails_closed(fake: FakeSend) -> None:
    with pytest.raises(Channel3QuotaError, match="refusing"):
        client(fake).search("x")
    assert fake.requests == []


def test_usage_network_error_fails_closed() -> None:
    def send(request, timeout):
        if "reporting" in request.full_url:
            raise Channel3Error("network error calling Channel3: timed out")
        raise AssertionError("search must not be sent")
    with pytest.raises(Channel3QuotaError):
        Channel3Client(KEY, credit_limit=900, send=send).search("x")


def test_usage_window_covers_32_days_ending_now_in_utc() -> None:
    now = datetime(2026, 12, 1, 15, 30, tzinfo=UTC)
    send = FakeSend()
    client(send, now=lambda: now).search("x")
    [usage] = send.usage_requests
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(usage.full_url).query)
    assert usage.get_method() == "GET" and usage.get_header("X-api-key") == KEY
    assert datetime.fromisoformat(query["end_date"][0]) == now
    assert now - datetime.fromisoformat(query["start_date"][0]) == timedelta(days=32)
    assert query["timezone"] == ["UTC"]


@pytest.mark.parametrize("limit", [-1, 1001])
def test_limit_can_never_exceed_the_free_tier(limit: int) -> None:
    with pytest.raises(ValueError):
        client(FakeSend(), limit=limit)


def test_limit_from_env(monkeypatch) -> None:
    monkeypatch.setenv("CHANNEL3_API_KEY", KEY)
    monkeypatch.delenv("CHANNEL3_CREDIT_LIMIT", raising=False)
    assert "credit_limit=900" in repr(Channel3Client.from_env())
    monkeypatch.setenv("CHANNEL3_CREDIT_LIMIT", "250")
    assert "credit_limit=250" in repr(Channel3Client.from_env())
    for bad in ("1001", "lots", "-5"):
        monkeypatch.setenv("CHANNEL3_CREDIT_LIMIT", bad)
        with pytest.raises(Channel3Error, match="CHANNEL3_CREDIT_LIMIT"):
            Channel3Client.from_env()
