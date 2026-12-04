"""The camera is opt-in: the browser may ask for it only after the person turns it on in the Ingredient check.

Streamlit draws every tab when the page loads, so a bare `st.camera_input` made the browser ask for the camera on
the landing page (live site, 2026-12-03). Now it is drawn only after "Turn on the camera", with a note first on why
the camera is used and its limits.
"""
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] / "app" / "app.py").read_text(encoding="utf-8")


def test_the_only_camera_is_inside_the_ingredient_check_after_the_opt_in():
    assert SOURCE.count("st.camera_input(") == 1
    tab = SOURCE.index("with fresh_tab:")
    gate = SOURCE.index('if not st.session_state.get("fresh-camera-on"):', tab)
    turn_on = SOURCE.index('st.button("Turn on the camera"', gate)
    otherwise = SOURCE.index("else:", turn_on)
    camera = SOURCE.index("st.camera_input(")
    assert tab < gate < turn_on < otherwise < camera
    assert SOURCE.index('st.button("Turn off the camera"', camera) > camera


def test_the_note_says_why_and_the_limits_before_the_camera_turns_on():
    note = SOURCE[SOURCE.index("CAMERA_NOTE = ("):SOURCE.index("DEFAULT_CHEF = ")]
    for words in ("judge how fresh", "only after you press", "only here", "only while it is turned on",
                  "not saved, recorded or shared", "turn it off at any time", "upload a photo instead"):
        assert words in note, words
    gate = SOURCE.index('if not st.session_state.get("fresh-camera-on"):')
    assert gate < SOURCE.index("st.markdown(CAMERA_NOTE)") < SOURCE.index("st.camera_input(")
