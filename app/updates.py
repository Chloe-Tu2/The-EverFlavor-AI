"""What's new: the notes the app's bell shows, newest first.

One entry per release, added at the top when the version changes (src/everflavor/__init__.py and CHANGELOG.md;
tests/test_version.py checks that the three agree). Write for the people who use the app: 1 to 3 short notes
starting "New:", "Changed:" or "Fixed:", plain words, no technical or security details (those go in CHANGELOG.md).
An entry may also name the team's banners to show above its notes ("banners": ["meet_the_waiter", "new_chefs"];
design/pixel-art/assets/banner_<name>.png, made by design/pixel-art/pixel_banners.py).
"""

UPDATES = [
    {"version": "0.8.0", "date": "2026-11-30", "notes": [
        ("New: the world atlas grew to dishes from 163 of the 193 UN countries; the welcome page shows how many "
         "countries are covered, and how deeply."),
        ("New: more photos. A recipe without its own photo can show a free photo of the dish or of its country's "
         "cuisine, checked by our team and credited to the photographer."),
        ("New: Check my recipe suggests related dishes, and the map finds shops near a Houston ZIP code."),
    ]},
    {"version": "0.7.2", "date": "2026-11-22", "notes": [
        "New: each dish page shows its dish family, its versions and more dishes like it.",
        ("New: an Open in maps button on every place card. Kitchens change faster, and the profile button is easier "
         "to find when the side panel is closed."),
        ("Fixed: Find recipes also leaves out recipes that don't fit a medical screen or your alcohol setting, and "
         "the Middle Eastern kitchen now opens for food from across the region."),
    ]},
    {"version": "0.7.1", "date": "2026-11-17", "banners": ["meet_the_waiter", "new_chefs"], "notes": [
        ("New: meet your waiter, Walter or Nathalie, who tells each dish's story, and new chefs in kitchens that "
         "follow your time of day."),
        ("New: Check my recipe reads anything you paste and shows how serious each problem is with a sign, and how "
         "sure we are."),
        ("New: Map: Houston, with stores and restaurants, how sure we are of each claim, and their websites; "
         "explore recipes by place."),
    ]},
    {"version": "0.5.1", "date": "2026-10-22", "notes": [
        ("New: the EverFlavor Kitchen. A pixel chef checks every recipe against what you can't eat, and the kitchen "
         "behind the page reacts when you tap it."),
        ("New: kitchens from around the world. Search Asian, African, European, Latin American or Middle Eastern "
         "recipes and the kitchen and its chef change with them (or pick one in Settings)."),
        "New: this bell. It rings when there is something new.",
    ]},
]
