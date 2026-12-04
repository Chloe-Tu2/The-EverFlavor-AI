"""The landing is guest-first (med27-coder, 2026-12-03): three ways in, the guest path first and primary.

Sign in and Sign up only say that accounts come after the beta: no form asks for an email or a password, because
there is no account system yet and the landing promises "No accounts".
"""
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] / "app" / "app.py").read_text(encoding="utf-8")
LANDING = SOURCE[SOURCE.index("def landing() -> None:"):SOURCE.index("# The landing comes first")]
SOON = SOURCE[SOURCE.index("def accounts_soon("):SOURCE.index("def landing() -> None:")]


def test_three_ways_in_with_the_guest_path_first():
    guest = LANDING.index('guest.button("Continue as guest", type="primary", key="start"')
    assert guest < LANDING.index('sign_in.button("Sign in"') < LANDING.index('sign_up.button("Sign up"')
    assert 'kwargs={"started": True}' in LANDING[guest:guest + 200]


def test_sign_in_and_sign_up_collect_nothing():
    for widget in ("st.text_input", "st.form", "password"):
        assert widget not in SOON, widget
    assert "not open yet" in SOON and "Continue as guest" in SOON
    assert "No accounts" in LANDING   # the promise stays true while there are none
