"""REST API client demonstrating HTTP requests, JSON parsing, and graceful offline fallback."""

from __future__ import annotations

from typing import Any

import requests

EXCHANGE_API_URL = "https://open.er-api.com/v6/latest/INR"
FALLBACK_RATES: dict[str, Any] = {
    "source": "offline-fallback",
    "base_code": "INR",
    "time_last_update_utc": "2026-12-24 00:00:00 +0000",
    "rates": {
        "USD": 0.0119,
        "EUR": 0.0109,
        "GBP": 0.0094,
        "JPY": 1.82,
        "SGD": 0.0159,
    },
}


def fetch_exchange_rates(
    base_currency: str = "INR",
    timeout: float = 5.0,
    allow_fallback: bool = True,
) -> dict[str, Any]:
    """Fetch live currency conversion rates from a public no-key REST API."""
    url = f"https://open.er-api.com/v6/latest/{base_currency.upper()}"
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        payload = response.json()
        raw_rates = payload.get("rates", {})
        selected = {
            code: round(float(raw_rates[code]), 6)
            for code in ("USD", "EUR", "GBP", "JPY", "SGD")
            if code in raw_rates
        }
        if not selected:
            raise ValueError("API response missing expected currency keys.")
        return {
            "source": "live-api",
            "base_code": payload.get("base_code", base_currency.upper()),
            "time_last_update_utc": payload.get("time_last_update_utc", "unknown"),
            "rates": selected,
        }
    except (requests.RequestException, ValueError, KeyError):
        if not allow_fallback:
            raise
        return dict(FALLBACK_RATES)


def convert_inr_revenue(amount_inr: float, rates_payload: dict[str, Any]) -> dict[str, float]:
    """Convert an INR revenue total into multiple global currencies."""
    rates = rates_payload.get("rates", {})
    return {
        currency: round(float(amount_inr) * float(rate), 2)
        for currency, rate in rates.items()
    }
