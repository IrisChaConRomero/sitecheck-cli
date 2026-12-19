import argparse
import json
import sys
from typing import List

from .checker import CheckResult, check_url


def format_table(results: List[CheckResult]) -> str:
    lines = ["ESTADO | HTTP | LATENCIA   | SSL     | URL", "-" * 72]
    for r in results:
        state = "OK    " if r.ok else "FAIL  "
        code = str(r.status_code) if r.status_code is not None else "---"
        lat = f"{r.latency_ms:.1f} ms".ljust(10)
        ssl = f"{r.ssl_days_remaining}d".ljust(7) if r.ssl_days_remaining is not None else "n/a    "
        suffix = f" ({r.error})" if r.error else ""
        lines.append(f"{state} | {code.ljust(4)} | {lat} | {ssl} | {r.url}{suffix}")
    return "\n".join(lines)


def main(argv: List[str] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="sitecheck",
        description="Comprueba disponibilidad HTTP, latencia y caducidad SSL de una o varias URLs.",
    )
    parser.add_argument("urls", nargs="+", help="URLs a comprobar (ej. https://ejemplo.com)")
    parser.add_argument("--timeout", type=float, default=8.0, help="Timeout en segundos (por defecto: 8)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Salida en formato JSON")

    args = parser.parse_args(argv)
    results = [check_url(u, timeout=args.timeout) for u in args.urls]

    if args.as_json:
        print(json.dumps([r.to_dict() for r in results], indent=2, ensure_ascii=False))
    else:
        print(format_table(results))

    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
