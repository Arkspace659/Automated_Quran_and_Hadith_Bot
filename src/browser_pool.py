"""Shared Playwright Chromium browser lifecycle manager."""

from __future__ import annotations

import atexit

from playwright.sync_api import Browser, Playwright, sync_playwright

_pw: Playwright | None = None
_browser: Browser | None = None


def get_browser() -> Browser:
    """Return a long-lived Chromium instance, launching only once per process."""
    global _pw, _browser
    if _browser is None or not _browser.is_connected():
        _pw = sync_playwright().start()
        _browser = _pw.chromium.launch()
    return _browser


def shutdown_browser() -> None:
    """Close the shared Chromium browser and Playwright driver if active."""
    global _pw, _browser
    if _browser is not None:
        try:
            _browser.close()
        except Exception:
            pass
        _browser = None
    if _pw is not None:
        try:
            _pw.stop()
        except Exception:
            pass
        _pw = None


atexit.register(shutdown_browser)
