"""The Fresh check tab (concept, 2026-11-29): take or upload a photo of a fruit, a vegetable or a fish eye and see
how fresh it looks. Every answer comes from everflavor.freshness_check; this page only shows it. The photo is read
in memory and never saved."""
from __future__ import annotations

from collections.abc import Callable

import streamlit as st

from everflavor import freshness_check as fc

GROUP_NAMES = {"produce": "Fruit or vegetable", "fish": "Fish (photo of the eye)"}
STATE_ICON = {"fresh": "safe", "aging": "alert", "spoiled": "alert", "unsure": "empty", "not checked": "empty"}
STATE_MOOD = {"fresh": "happy", "aging": "thinking", "spoiled": "alert", "unsure": "thinking", "not checked": "thinking"}


def fresh_tab(chef_says: Callable[..., None]) -> None:
    """Draw the tab; `chef_says` is the app's speech-bubble chef."""
    st.write("Take a photo or upload one, and the kitchen's freshness models say how fresh the food **looks**. "
             "They never say it is safe to eat.")
    installed = [g for g in fc.TRAINED_ITEMS if fc.models_for(g)]
    if not installed:
        st.info("The freshness check is not installed on this computer: its models come from notebook 05 "
                "(models/freshness/). The rest of the app works without it.")
        return
    left, right = st.columns([1, 1])
    with left:
        group = st.radio("What is it?", installed, format_func=GROUP_NAMES.get, key="fresh-group", horizontal=True)
        item = st.selectbox("Which one?", fc.TRAINED_ITEMS[group], key="fresh-item",
                            help="The check only knows these. Anything else gets no answer.")
        st.caption(f"How to take the photo: {fc.HOW_TO_SHOOT[group]}")
        how = st.segmented_control("Photo", ["Upload", "Camera"], default="Upload", key="fresh-how")
        if how == "Camera":
            shot = st.camera_input("Take the photo", key="fresh-camera")
        else:
            shot = st.file_uploader("Choose a photo", type=["jpg", "jpeg", "png", "webp"], key="fresh-upload")
    with right:
        if shot is None:
            chef_says(st, "happy", "Show me one piece up close, in good light, and I'll tell you how it looks.")
            return
        from PIL import Image, UnidentifiedImageError
        try:
            image = Image.open(shot)
            image.load()
        except (UnidentifiedImageError, OSError):
            st.warning("That file is not a photo the check can read.")
            return
        st.image(image, caption="Your photo (kept only on this page, never saved)", width="stretch")
        with st.spinner("Looking closely..."):
            result = fc.check_photo(image, group, item)
        chef_says(st, STATE_MOOD[result["state"]], result["text"], icon=STATE_ICON[result["state"]])
        st.caption(result["note"])
        if result.get("subject_checked") is False and "probabilities" in result:
            st.caption("The photo check (CLIP) is not installed here, so nobody checked that the photo shows this food.")
        if "probabilities" in result:
            with st.expander("How sure the models are"):
                p = result["probabilities"]
                st.write(f"Fresh {p['fresh']:.0%} · getting old {p['aging']:.0%} · spoiled {p['spoiled']:.0%}"
                         f" (mean of three models; they {'agree' if result['agree'] else 'do not agree'}).")
                st.caption(f"Tested on the training collections' own photos: {fc.VALIDATION[group]}. Phone photos "
                           "are not tested yet, so treat this as a first look, not a judgment.")
