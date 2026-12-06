"""Real-browser checks of navigation on desktop and phone widths (Playwright + Chromium).

Starts the app as a guest on a free local port. Skipped automatically when Playwright or its browser is missing."""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

import pytest

sync_api = pytest.importorskip("playwright.sync_api")
ROOT = Path(__file__).resolve().parents[1]
MAIN_TE = ["హోమ్", "రైతు", "వ్యాపారి", "మార్కెట్ ధరలు", "యాప్ & సమాచార మూలాలు", "లాగిన్ / నమోదు"]
MAIN_EN = ["Home", "Farmer", "Trader", "Market Prices", "About & Data Sources", "Login / Register"]


@pytest.fixture(scope="module")
def server():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PVN_", "SUPABASE_"))}
    proc = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "dashboard/app.py", "--server.port", str(port),
                             "--server.headless", "true"], cwd=ROOT, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    for _ in range(60):
        try:
            urlopen(url + "/_stcore/health", timeout=1)
            break
        except OSError:
            time.sleep(0.5)
    else:
        proc.kill()
        pytest.skip("Streamlit server did not start")
    yield url
    proc.terminate()
    proc.wait(10)


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception as exc:          # browser binaries not installed
            pytest.skip(f"Chromium not available: {exc}")
        yield b
        b.close()


def open_page(browser, url, width, height, path=""):
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto(url + "/" + path)
    page.get_by_text("తెలుగు", exact=True).first.wait_for(timeout=30000)
    page.wait_for_timeout(1500)
    return page


def nav_texts(page, testid):
    return [t.strip().splitlines()[-1] for t in page.get_by_test_id(testid).all_inner_texts()]


def test_desktop_top_menu_in_telugu_with_collapsed_advanced(server, browser):
    page = open_page(browser, server, 1280, 900)
    assert nav_texts(page, "stTopNavLink") == MAIN_TE
    assert "పంట విక్రయ నిర్ధారణ" in page.title()
    assert not page.get_by_text("మోడల్ పనితీరు").is_visible()          # Advanced is collapsed
    page.get_by_test_id("stTopNavSection").click()
    page.get_by_text("మోడల్ పనితీరు").wait_for(state="visible")
    page.get_by_text("రూపొందించినవారు: Satyam Computers").first.wait_for(timeout=30000)   # Telugu footer
    assert page.get_by_text("Developed by Satyam Computers").count() == 0                  # no mixing
    page.close()


def test_desktop_english_switch_persists_across_pages(server, browser):
    page = open_page(browser, server, 1280, 900)
    page.get_by_text("English", exact=True).first.click()
    page.get_by_test_id("stTopNavLink").filter(has_text="Farmer").first.wait_for()
    assert nav_texts(page, "stTopNavLink") == MAIN_EN
    page.get_by_test_id("stTopNavLink").filter(has_text="Trader").click()
    page.get_by_role("heading", name="Trader: buy and resell, profit or loss?").wait_for()
    assert "lang=en" in page.url
    page.get_by_text("Developed by Satyam Computers").first.wait_for(timeout=30000)   # footer, drawn last
    page.close()


def test_phone_menu_drawer_and_no_sideways_scrolling(server, browser):
    page = open_page(browser, server, 390, 844)
    assert not page.get_by_test_id("stTopNavLink").first.is_visible()     # top bar folds away on phones
    page.get_by_test_id("stExpandSidebarButton").click()
    links = page.get_by_test_id("stSidebarNavLink")
    links.filter(has_text="రైతు").first.wait_for(state="visible")
    assert [t for t in nav_texts(page, "stSidebarNavLink")][:6] == MAIN_TE
    links.filter(has_text="రైతు").first.click()
    page.get_by_role("heading", name="రైతు: ఇప్పుడే అమ్మాలా, ఆగాలా?").wait_for()
    width = page.evaluate("document.documentElement.scrollWidth")
    assert width <= 391, f"page is {width}px wide on a 390px phone"
    page.close()


def test_developer_toolbar_hidden(server, browser):
    page = open_page(browser, server, 1280, 900)
    assert page.get_by_text("Deploy", exact=True).count() == 0
    page.close()
