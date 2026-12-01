"""Channel3 product search client (issues #11, #4).

Docs this file follows (checked 2026-11-03):
  Search API reference:  https://channel3.mintlify.dev/docs/api-reference/v1/search.md
  Auth header example:   https://channel3.mintlify.dev/docs/guides/make-a-search.md
  Search response shape: https://channel3.mintlify.dev/docs/guides/response-overview.md
  Offer:                 https://channel3.mintlify.dev/docs/guides/offer.md
  Pricing (1 credit per /v1/search call): https://channel3.mintlify.dev/docs/pricing.md

    POST https://api.trychannel3.com/v1/search
    x-api-key: <CHANNEL3_API_KEY>
    {"query": "...", "limit": 5, "config": {"country": "US", "currency": "USD"}}
    -> {"products": [Product], "next_page_token": str | null}

Price and buy link live on each offer, not on the product: product.offers[].price.price (the
Price schema in the API reference). The Offer guide's example shows price.amount instead, so the
parser accepts either.

Every call costs a credit, and the project has a fixed budget. So nothing here retries: a failed
call raises and the caller decides. The API key is held privately and never appears in errors,
logs or repr().

Monthly quota. The free tier is 1000 credits a month and anything over is billed, so every search
first checks the account's own usage count (GET /v1/reporting/usage, docs:
https://channel3.mintlify.dev/docs/api-reference/v1/reporting-usage.md) and refuses once
CHANNEL3_CREDIT_LIMIT (default 900, never above 1000) would be passed. The count covers the last
32 days, so whichever day the provider's month resets on, a whole month is always inside it; it
counts every request of the account (every key, the script and the server alike), so nothing is
under-counted. The 100-credit gap under 1000 absorbs the usage count's "near real-time" lag and
two processes spending at once. If usage cannot be read, the search is refused: fail closed.

Uses urllib from the standard library instead of an HTTP package so the API service gains no
dependency; tests inject a fake ``send``.
"""

import json
import logging
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal, InvalidOperation
from typing import Any

log = logging.getLogger(__name__)

API_BASE = "https://api.trychannel3.com"
SEARCH_PATH = "/v1/search"
USAGE_PATH = "/v1/reporting/usage"
ENV_KEY = "CHANNEL3_API_KEY"
ENV_CREDIT_LIMIT = "CHANNEL3_CREDIT_LIMIT"
FREE_CREDITS_PER_MONTH = 1000
DEFAULT_CREDIT_LIMIT = 900
USAGE_WINDOW = timedelta(days=32)
USAGE_TTL = 600.0  # seconds a usage reading is reused; spends in between are counted locally
DEFAULT_TIMEOUT = 20.0  # seconds; search p50 is ~800 ms per trychannel3.com/developers
MAX_LIMIT = 30  # documented maximum for SearchRequest.limit
MAX_PRICE = Decimal("9999999.99")  # the contract Price pattern allows 7 integer digits
USER_AGENT = "builders-marketplace-api/0.1 (+https://github.com/Arnaslie/builders-marketplace)"

# send(request, timeout) -> (status code, response body). HTTP errors are returned, not raised.
Send = Callable[[urllib.request.Request, float], tuple[int, bytes]]


class Channel3Error(RuntimeError):
    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class Channel3AuthError(Channel3Error):
    """401 (missing or bad key) or 402 (out of credits): every further call will fail too."""


class Channel3QuotaError(Channel3AuthError):
    """The monthly credit limit is reached, or usage could not be read. No request was sent."""


@dataclass(frozen=True)
class Offer:
    url: str
    domain: str
    price: Decimal
    currency: str
    availability: str
    condition: str | None


@dataclass(frozen=True)
class Product:
    id: str
    title: str
    image_url: str | None
    offers: tuple[Offer, ...]


def _urllib_send(request: urllib.request.Request, timeout: float) -> tuple[int, bytes]:
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        # str(exc) is the reason ("timed out", DNS failure); it never contains request headers.
        raise Channel3Error(f"network error calling Channel3: {exc}") from None


def _detail(body: bytes) -> str:
    """Channel3's error body is {"detail": str | list}; keep it short for logs."""
    try:
        detail: Any = json.loads(body).get("detail", "")
    except (ValueError, AttributeError):
        detail = body[:200].decode("utf-8", "replace")
    return str(detail)[:300]


def _parse_offer(raw: dict[str, Any]) -> Offer | None:
    price = raw.get("price") or {}
    amount = price.get("price", price.get("amount"))
    if amount is None or not raw.get("url") or not price.get("currency"):
        return None
    try:
        value = Decimal(str(amount))
    except InvalidOperation:
        return None
    return Offer(
        url=raw["url"],
        domain=raw.get("domain") or "",
        price=value,
        currency=str(price["currency"]).upper(),
        availability=raw.get("availability") or "InStock",  # docs: no data counts as InStock
        condition=raw.get("condition"),
    )


def _image_url(images: list[dict[str, Any]]) -> str | None:
    """Main image first; cleaned_url (square, background removed) is the docs' pick for grids."""
    if not images:
        return None
    main = next((img for img in images if img.get("is_main_image")), images[0])
    return main.get("cleaned_url") or main.get("url")


def parse_search_response(payload: dict[str, Any]) -> list[Product]:
    products = []
    for raw in payload.get("products") or []:
        if not raw.get("id") or not raw.get("title"):
            continue
        offers = tuple(o for o in (_parse_offer(r) for r in raw.get("offers") or []) if o is not None)
        products.append(
            Product(id=raw["id"], title=raw["title"], image_url=_image_url(raw.get("images") or []), offers=offers)
        )
    return products


def pick_best(products: Iterable[Product], currency: str) -> tuple[Product, Offer] | None:
    """The highest-ranked product with a usable offer, and that product's cheapest such offer.

    Channel3 ranks by relevance, so relevance wins over price across products. "Usable" means in
    stock, new or unknown condition, the requested currency, a plausible price, and an http(s)
    link. Shared by scripts/price_cache.py and the live request-path pricer (app/drafts.py) so a
    draft is priced exactly the way the committed cache was built.
    """
    for product in products:
        usable = [
            offer
            for offer in product.offers
            if offer.currency == currency
            and offer.availability == "InStock"
            and offer.condition in (None, "new")
            and Decimal("0") < offer.price <= MAX_PRICE
            and offer.url.lower().startswith(("https://", "http://"))
        ]
        if usable:
            return product, min(usable, key=lambda o: (o.price, o.domain))
    return None


def retailer_name(domain: str) -> str:
    """An offer's retailer as a bare domain (no www.), for grid display."""
    domain = domain.strip().lower()
    return domain.removeprefix("www.") or "unknown retailer"


def credit_limit_from_env() -> int:
    raw = os.environ.get(ENV_CREDIT_LIMIT, "").strip()
    if not raw:
        return DEFAULT_CREDIT_LIMIT
    try:
        limit = int(raw)
    except ValueError:
        raise Channel3Error(f"{ENV_CREDIT_LIMIT} must be a whole number, got {raw!r}") from None
    if not 0 <= limit <= FREE_CREDITS_PER_MONTH:
        raise Channel3Error(f"{ENV_CREDIT_LIMIT} must be between 0 and {FREE_CREDITS_PER_MONTH}, got {limit}")
    return limit


class Channel3Client:
    def __init__(
        self,
        api_key: str,
        *,
        credit_limit: int,
        base_url: str = API_BASE,
        timeout: float = DEFAULT_TIMEOUT,
        send: Send = _urllib_send,
        clock: Callable[[], float] = time.monotonic,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        if not api_key:
            raise ValueError("api_key is empty")
        if not 0 <= credit_limit <= FREE_CREDITS_PER_MONTH:
            raise ValueError(f"credit_limit must be between 0 and {FREE_CREDITS_PER_MONTH}")
        self._api_key = api_key
        self._credit_limit = credit_limit
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._send = send
        self._clock = clock
        self._now = now
        self._lock = threading.Lock()
        self._used: int | None = None  # account requests in the window at the last usage reading
        self._read_at = 0.0
        self._spent = 0  # searches this client started since that reading

    @classmethod
    def from_env(cls, **kwargs: Any) -> "Channel3Client":
        key = os.environ.get(ENV_KEY, "").strip()
        if not key:
            raise Channel3Error(f"{ENV_KEY} is not set")
        return cls(key, credit_limit=credit_limit_from_env(), **kwargs)

    def __repr__(self) -> str:
        return f"Channel3Client(base_url={self._base_url!r}, timeout={self._timeout}, credit_limit={self._credit_limit})"

    def remaining_credits(self) -> int:
        """Searches still allowed under the limit. Raises Channel3QuotaError if usage can't be read."""
        with self._lock:
            return self._remaining()

    def _remaining(self) -> int:
        if self._used is None or self._clock() - self._read_at >= USAGE_TTL:
            reported = self._read_usage()
            # The reading may lag our own latest searches, so never count fewer than we know of.
            known = (self._used or 0) + self._spent
            self._used, self._spent, self._read_at = max(reported, known), 0, self._clock()
        return max(0, self._credit_limit - self._used - self._spent)

    def _read_usage(self) -> int:
        end = self._now().astimezone(UTC).replace(microsecond=0)
        params = urllib.parse.urlencode({
            "start_date": (end - USAGE_WINDOW).isoformat(),
            "end_date": end.isoformat(),
            "timezone": "UTC",
        })
        request = urllib.request.Request(
            f"{self._base_url}{USAGE_PATH}?{params}",
            method="GET",
            headers={"x-api-key": self._api_key, "Accept": "application/json", "User-Agent": USER_AGENT},
        )
        try:
            status, raw = self._send(request, self._timeout)
        except Channel3Error as exc:
            raise Channel3QuotaError(f"Channel3 usage unavailable, refusing to search: {exc}") from None
        if status != 200:
            raise Channel3QuotaError(f"Channel3 usage {status}, refusing to search: {_detail(raw)}", status)
        try:
            total = json.loads(raw)["total_requests"]
        except (ValueError, KeyError, TypeError):
            raise Channel3QuotaError("Channel3 usage response unreadable, refusing to search") from None
        if not isinstance(total, int) or total < 0:
            raise Channel3QuotaError("Channel3 usage response unreadable, refusing to search")
        log.info("channel3 usage: %s request(s) in the last %s days, limit %s", total, USAGE_WINDOW.days, self._credit_limit)
        return total

    def search(self, query: str, *, limit: int = 5, country: str = "US", currency: str = "USD") -> list[Product]:
        """One /v1/search call (1 credit). Returns products in Channel3's ranking order.

        Refuses with Channel3QuotaError, before sending anything, once the monthly credit limit is
        reached. The credit is counted when the call starts, so a failed call still counts.
        Default filters are left on: new condition and in-stock offers only.
        """
        with self._lock:
            if self._remaining() < 1:
                raise Channel3QuotaError(
                    f"Channel3 monthly credit limit reached ({self._credit_limit}); search not sent"
                )
            self._spent += 1
        body = {
            "query": query,
            "limit": max(1, min(limit, MAX_LIMIT)),
            "config": {"country": country, "currency": currency},
        }
        request = urllib.request.Request(
            self._base_url + SEARCH_PATH,
            data=json.dumps(body).encode("utf-8"),
            method="POST",
            headers={
                "x-api-key": self._api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": USER_AGENT,
            },
        )
        status, raw = self._send(request, self._timeout)
        log.info("channel3 search status=%s query=%r", status, query)
        if status in (401, 402):
            raise Channel3AuthError(f"Channel3 {status}: {_detail(raw)}", status)
        if status != 200:
            raise Channel3Error(f"Channel3 {status}: {_detail(raw)}", status)
        try:
            payload = json.loads(raw)
        except ValueError as exc:
            raise Channel3Error("Channel3 returned a non-JSON body", status) from exc
        return parse_search_response(payload)
