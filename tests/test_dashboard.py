"""Smoke and interaction tests: every page runs against the processed data."""
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

DASH = Path(__file__).resolve().parents[1] / "dashboard"
PAGES = [DASH / "app.py", DASH / "overview.py"] + sorted((DASH / "pages").glob("*.py"))


def run(path):
    import sys
    sys.path.insert(0, str(DASH))
    return AppTest.from_file(str(path), default_timeout=90).run()


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.stem)
def test_page_renders(page):
    app = run(page)
    assert not app.exception, [e.value for e in app.exception]


def widget(items, label):
    return next(w for w in items if w.label.startswith(label))


def test_farmer_cash_need_forces_sell_now():
    app = run(DASH / "pages" / "5_Farmer_Support.py")
    widget(app.checkbox, "I need the money").check().run()
    assert not app.exception
    assert any("SELL NOW" in s.value for s in app.success)


def test_farmer_msp_and_own_guess():
    app = run(DASH / "pages" / "5_Farmer_Support.py")
    widget(app.radio, "Price view").set_value("My own guess").run()
    widget(app.checkbox, "I have confirmed").check().run()
    assert not app.exception
    assert any(m.label.startswith("MSP route") for m in app.metric)


def test_trader_loss_is_reported():
    app = run(DASH / "pages" / "6_Trader_Support.py")
    widget(app.number_input, "Transport").set_value(5000.0).run()
    assert not app.exception
    assert any("loses money" in e.value for e in app.error)


@pytest.mark.parametrize("name,label", [("8_Model_Performance.py", "Days ahead"), ("7_Price_Forecast.py", "Days ahead")])
def test_horizon_switch(name, label):
    app = run(DASH / "pages" / name)
    radio = widget(app.radio, label)
    radio.set_value(15 if "15" in radio.options else int(radio.options[-1])).run()
    assert not app.exception


def test_loss_from_waiting_is_not_shown_as_gain():
    """Streamlit reads the delta's sign from its first character."""
    app = run(DASH / "pages" / "5_Farmer_Support.py")
    widget(app.radio, "Price view").set_value("My own guess").run()
    widget(app.number_input, "Storage per month").set_value(500.0).run()
    later = next(m for m in app.metric if m.label.startswith("Money if sold after"))
    assert later.delta.startswith("-"), later.delta
