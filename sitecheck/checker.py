from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import socket
import ssl
import time
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


@dataclass
class CheckResult:
    url: str
    ok: bool
    status_code: Optional[int]
    latency_ms: float
    ssl_days_remaining: Optional[int]
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return asdict(self)


def check_ssl_days(hostname: str, port: int = 443, timeout: float = 5.0) -> Optional[int]:
    ctx = ssl.create_default_context()
    with socket.create_connection((hostname, port), timeout=timeout) as sock:
        with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
            cert = ssock.getpeercert()
            not_after = cert.get("notAfter")
            if not not_after:
                return None
            expires = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
            delta = expires - datetime.now(timezone.utc)
            return delta.days


def check_url(url: str, timeout: float = 8.0) -> CheckResult:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return CheckResult(
            url=url,
            ok=False,
            status_code=None,
            latency_ms=0.0,
            ssl_days_remaining=None,
            error="URL inválida: debe incluir http:// o https://",
        )

    ssl_days: Optional[int] = None
    if parsed.scheme == "https" and parsed.hostname:
        try:
            ssl_days = check_ssl_days(parsed.hostname, parsed.port or 443, timeout=timeout)
        except Exception:
            ssl_days = None

    req = Request(url, headers={"User-Agent": "sitecheck-cli/1.0"})
    t0 = time.perf_counter()
    try:
        with urlopen(req, timeout=timeout) as resp:
            latency = round((time.perf_counter() - t0) * 1000, 1)
            code = resp.getcode()
            return CheckResult(
                url=url,
                ok=200 <= code < 400,
                status_code=code,
                latency_ms=latency,
                ssl_days_remaining=ssl_days,
            )
    except HTTPError as exc:
        latency = round((time.perf_counter() - t0) * 1000, 1)
        return CheckResult(
            url=url,
            ok=False,
            status_code=exc.code,
            latency_ms=latency,
            ssl_days_remaining=ssl_days,
            error=str(exc.reason),
        )
    except URLError as exc:
        latency = round((time.perf_counter() - t0) * 1000, 1)
        return CheckResult(
            url=url,
            ok=False,
            status_code=None,
            latency_ms=latency,
            ssl_days_remaining=ssl_days,
            error=str(exc.reason),
        )
