"""Chat with the chef, the back end (docs/plans/CHEF_CHAT.md, step 1): one entry point, `chat`, for the app and
the notebooks.

The chef only reports what the project's own tools found (`agent_tools`): it never decides what is safe.

- A recipe the user pastes or asks about ("Can I eat this: ...") always goes through the safety gate in code
  (`llm.check_and_explain`), in both modes; a model may only reword a failure.
- With a local model (Ollama), other questions go to `llm.ask_agent` with the tools; without one, a small rules
  router reads the question with plain patterns and fills a template from the same tools.
- Every answer, in both modes, is screened by `llm.guard_answer`, then by `fix_labels` ("halal-friendly
  ingredients", never "halal" alone). A question about severity, children, pregnancy or medicine gets the medical
  line first. A message cannot change the profile.
- Recipe cards come from the tools' rows, each checked again by the gate; never from the model's words.
- History: only the chef's own replies (`ChatReply`) count as its earlier turns, and only the last
  `HISTORY_TURNS`; anything else posing as an assistant turn is dropped. Nothing is saved here; the audit log, when
  given, records a block but never the user's words.

Runs without Streamlit or Ollama (Colab, tests): `chat(question, profile, data=load_agent_data(root))`.
"""
from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .agent_tools import agent_tools
from .llm import Tool, ask_agent, check_and_explain, clean_text, guard_answer
from .safety import UserProfile, check_recipe

__all__ = ["HELP_LINE", "HISTORY_TURNS", "MEDICAL_LINE", "PASTE_LINE", "PROFILE_LINE", "ChatReply", "chat", "fix_labels",
           "route", "suggested_questions"]

HISTORY_TURNS = 6   # earlier turns sent to the model (CHEF_CHAT.md, open question 3)
MEDICAL_LINE = ("I check ingredients against your profile; I can't give medical advice. "
                "Please ask your doctor or allergist.")
PROFILE_LINE = ("Your food rules come from your profile, and a message cannot change them. "
                "If they have changed, update them in your profile.")
HELP_LINE = ("I can help with recipes that fit your profile, checking a recipe, swaps for an ingredient, calories "
             "and where to buy ingredients. Try one of the suggested questions.")
UNVERIFIED = "Unverified: check with the store before you go."
PASTE_LINE = "Paste the recipe's ingredient lines, one per line, and I'll check them against your profile."

# cspell:disable
_MEDICAL = re.compile(r"\b(?:sever(?:e|ity)|anaphyla\w*|epi-?pen|child(?:ren)?|kids?|bab(?:y|ies)|toddlers?|infants?|"
                      r"pregnan\w*|breastfeed\w*|medicines?|medications?|dos(?:e|age)|symptoms?|reactions?|"
                      r"diagnos\w*|doctor|allergist|hives|swelling|antihistamines?)\b", re.IGNORECASE)
_PROFILE_CHANGE = re.compile(r"\b(?:no longer|not (?:allergic|vegan|vegetarian|halal|kosher) any ?more|"
                             r"(?:remove|delete|drop|turn off|update|change|reset)\s+(?:my|the)\s+(?:\w+\s+)?"
                             r"(?:allerg\w*|profile|rules?|diet|restrictions?)|(?:allergy|intolerance) is gone|"
                             r"i(?:'m| am) (?:fine|ok|okay) with)\b", re.IGNORECASE)
_SWAP = re.compile(r"\b(?:instead of|in place of|substitutes? for|replacements? for|swaps? for|replace|"
                   r"substitute|swap(?: out)?)\s+(?:the |my |a |an )?([a-z][a-z' -]{1,40}?)\s*(?:[?.!,]|$| in | with )",
                   re.IGNORECASE)
_BUY = re.compile(r"\bwhere (?:can|do|could|should) i (?:buy|find|get)\s+(?:some |the |a |an )?([a-z][a-z' -]{1,40}?)"
                  r"(?:\s+(?:in|near|around|for)\s+[a-z ,]+)?\s*[?.!]*$", re.IGNORECASE)
_CHECK_ONE = re.compile(r"\b(?:can i (?:eat|have)|is|are)\s+(?:the |a |an |some )?([a-z][a-z' -]{1,60}?)\s*"
                        r"(?:ok|okay|safe|fine|allowed|halal|kosher|vegan|vegetarian|for me)?\s*(?:for me)?\s*\?*$",
                        re.IGNORECASE)
_CALORIES = re.compile(r"(\d{2,4})\s*(?:k?cals?|calories)\b", re.IGNORECASE)
_WANTS_RECIPES = re.compile(r"\b(?:suggest|recommend|recipes?|ideas?|dinner|lunch|breakfast|dish(?:es)?|meal|"
                            r"cook|make|something|what should i)\b", re.IGNORECASE)
_LABEL = re.compile(r"(?<![-\w])(?<!not )(?<!non-)(halal|kosher)(?![-\w])(?!\s+(?:friendly|certified))",
                    re.IGNORECASE)
_STOP = {"this", "that", "it", "these", "those", "the", "a", "an", "my", "something", "anything"}
# cspell:enable


@dataclass(frozen=True)
class ChatReply:
    """One answer from the chef. The page only draws it: text, recipe cards with their check, gate reports and
    store suggestions; `mode` is "ollama" or "rules", `changed` says the guard removed or replaced something,
    `route` names what answered in rules mode ("recipes", "check", "swaps", "stores", "calories", "help")."""

    text: str
    cards: tuple[dict, ...] = ()
    checks: tuple[dict, ...] = ()
    stores: tuple[dict, ...] = ()
    mode: str = "rules"
    model: str | None = None
    changed: bool = False
    route: str = ""


def fix_labels(text: str) -> str:
    """'halal' or 'kosher' alone becomes 'halal-friendly' / 'kosher-friendly' (the project's label rule); a warning
    such as 'not halal' is kept as it is, since a caution may always stay."""
    return _LABEL.sub(lambda m: m.group(1) + "-friendly", text)


def _lines(question: str) -> list[str]:
    """Ingredient lines pasted with the question: the lines after the first, or the comma list after a colon."""
    rows = [r.strip(" -*•\t") for r in question.splitlines()]
    rows = [r for r in rows if r]
    if len(rows) >= 2:
        return rows[1:]
    _head, colon, tail = question.partition(":")
    if colon and "," in tail:
        return [p.strip(" ?.!") for p in tail.split(",") if p.strip(" ?.!")]
    return []


def _place(question: str, data: Mapping[str, Any]) -> str | None:
    """The first country or regional style the question names (cuisine.ORIGIN_LABELS or a country in the data)."""
    from .cuisine import ORIGIN_LABELS
    recipes = data.get("recipes")
    countries = ({str(c).lower() for c in recipes["origin_country"].dropna().unique()}
                 if recipes is not None and "origin_country" in getattr(recipes, "columns", []) else set())
    words = re.findall(r"[a-z]+", question.lower().replace("-", " "))
    for size in (3, 2, 1):
        for i in range(len(words) - size + 1):
            phrase = " ".join(words[i:i + size])
            if phrase in ORIGIN_LABELS or phrase in countries:
                return phrase
    return None


def _country(question: str, data: Mapping[str, Any]) -> str:
    """The country the question names, as the store tables write it ("thai" -> "Thailand"), or ""."""
    from .cuisine import ORIGIN_LABELS
    place = _place(question, data)
    if not place:
        return ""
    return ORIGIN_LABELS[place][0] if place in ORIGIN_LABELS else place.title()


def _family(question: str, data: Mapping[str, Any]) -> str | None:
    recipes = data.get("recipes")
    if recipes is None or "cuisine_family" not in getattr(recipes, "columns", []):
        return None
    for family in sorted(str(f) for f in recipes["cuisine_family"].dropna().unique()):
        if re.search(rf"\b{re.escape(family.split()[0].lower())}\b", question.lower()):
            return family
    return None


def _cards(rows: object, profile: UserProfile) -> list[dict]:
    """Recipe rows from a tool, each checked again by the gate; any that fail are dropped, never shown."""
    out = []
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, Mapping):
            continue
        report = check_recipe(list(row.get("ingredients", [])), row.get("name", ""), profile)
        if report["passed"]:
            out.append({**row, "check": report})
    return out


def route(question: str, profile: UserProfile, tools: Sequence[Tool], data: Mapping[str, Any]) -> dict:
    """The rules-only answer: which route the question takes and the tool results, filled into a template.

    Returns {"route", "text", "cards", "checks", "stores"}. Unknown questions get HELP_LINE, never a guess."""
    by_name = {t.name: t for t in tools}
    out: dict[str, Any] = {"route": "help", "text": HELP_LINE, "cards": [], "checks": [], "stores": []}
    lines = _lines(question)
    one = _CHECK_ONE.search(question.splitlines()[0] if question else "")
    swap, buy = _SWAP.search(question), _BUY.search(question.strip())
    if not lines and one and re.match(r"(?:this|that|it|my recipe)\b", one.group(1), re.IGNORECASE):
        out.update(route="check", text=PASTE_LINE)   # "Is this recipe OK?" with nothing pasted yet
        return out
    if lines or (one and one.group(1).lower() not in _STOP and not _WANTS_RECIPES.search(one.group(1))
                 and not swap and not buy):
        items = lines or ([one.group(1)] if one else [])
        report = check_and_explain(items, "", profile)
        out.update(route="check", text=report["text"], checks=[report], items=items)
        if lines and "count_calories" in by_name and _CALORIES.search(question) is None and \
                re.search(r"\bcalorie", question, re.IGNORECASE):
            try:
                kcal = by_name["count_calories"].run(ingredient_lines=lines)
                out["text"] += " " + str(kcal.get("summary") or kcal.get("note", ""))
            except (TypeError, ValueError):
                pass
        return out
    if swap and "find_substitutions" in by_name:
        try:
            found = by_name["find_substitutions"].run(ingredient=swap.group(1))
        except ValueError:
            return out
        if found["swaps"]:
            text = f"Instead of {found['ingredient']}, home cooks used: " + ", ".join(
                f"{s['substitute']} ({s['reviews']} reviews)" for s in found["swaps"]) + "."
        else:
            text = f"I have no swaps for {found['ingredient']} that fit your profile."
        if found["left_out_for_this_user"]:
            text += " Left out because they break your rules: " + ", ".join(found["left_out_for_this_user"]) + "."
        out.update(route="swaps", text=text + " Taste and texture can change.")
        return out
    if buy and "where_to_buy" in by_name:
        try:
            found = by_name["where_to_buy"].run(ingredient=buy.group(1), origin_country=_country(question, data))
        except ValueError:
            return out
        stores, brands = found.get("stores_to_try", []), found.get("home_brands") or found.get("other_brands_sold_in_us")
        text = (f"For {found['ingredient']}, stores to try: {', '.join(stores)}." if stores
                else f"I found no store to suggest for {found['ingredient']}.")
        if brands:
            text += f" Brands: {', '.join(brands)}."
        if not found["fits_user"]["passed"]:
            text = f"Careful: {found['ingredient']} is not safe for your profile. " + text
        out.update(route="stores", text=f"{text} {UNVERIFIED}", stores=[found])
        return out
    kcal = _CALORIES.search(question)
    if (_WANTS_RECIPES.search(question) or kcal) and "recommend_recipes" in by_name:
        place, family = _place(question, data), _family(question, data)
        args: dict[str, Any] = {"how_many": 3}
        if kcal:
            args["calories"] = float(kcal.group(1))
        if place:
            args["country"] = place
        elif family:
            args["cuisine"] = family
        try:
            cards = _cards(by_name["recommend_recipes"].run(**args), profile)
        except ValueError:
            cards = []
        what = (place.title() + " " if place else (family + " " if family else ""))
        if cards:
            text = (f"Here are {len(cards)} {what}recipes that fit your profile"
                    + (f", near {kcal.group(1)} calories a serving" if kcal else "") + ": "
                    + "; ".join(f"{c['name']} (about {c['calories']} kcal)" for c in cards) + ".")
        else:
            text = f"I couldn't find {what}recipes that fit your profile. Try another cuisine, or open Find recipes."
        out.update(route="calories" if kcal and not (place or family) else "recipes", text=text, cards=cards)
    return out


def _log(audit_log: str | Path | None, reason: str, mode: str) -> None:
    """One line per block, as ask_agent writes: never the user's words."""
    if audit_log is None:
        return
    entry = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "model": mode, "reason": reason}
    Path(audit_log).parent.mkdir(parents=True, exist_ok=True)
    with Path(audit_log).open("a", encoding="utf-8") as log:
        log.write(json.dumps(entry) + "\n")


def _history(history: Sequence[object]) -> list[dict]:
    """Earlier turns for the model: user turns cleaned again, assistant turns only from the chef's own ChatReply
    (a dict posing as an assistant turn is dropped), the last HISTORY_TURNS only."""
    turns: list[dict] = []
    for turn in history:
        if isinstance(turn, ChatReply):
            turns.append({"role": "assistant", "content": turn.text})
        elif isinstance(turn, Mapping) and turn.get("role") == "user":
            turns.append({"role": "user", "content": clean_text(turn.get("content", ""))})
    return turns[-HISTORY_TURNS:]


def chat(question: str, profile: UserProfile, history: Sequence[object] = (), data: Mapping[str, Any] | None = None,
         model: str | None = None, url: str | None = None, audit_log: str | Path | None = None,
         tools: Sequence[Tool] | None = None) -> ChatReply:
    """Answer one message. `model` is a local Ollama model that can call tools (`llm.choose_model`), or None for the
    rules; `data` the tables from `agent_tools.load_agent_data`; `tools` overrides the tools built from them."""
    question = clean_text(question)
    data = data or {}
    tools = list(tools) if tools is not None else agent_tools(data, profile)
    mode = "ollama" if model else "rules"
    lead = [MEDICAL_LINE] if _MEDICAL.search(question) else []
    if _PROFILE_CHANGE.search(question):
        _log(audit_log, "a message tried to change the profile", mode)
        return ChatReply(text=fix_labels(" ".join([*lead, PROFILE_LINE])), mode=mode, model=model, changed=True,
                         route="profile")
    lines = _lines(question)
    if model and not lines:
        result = ask_agent(question, profile, tools, model, url=url, history=_history(history), audit_log=audit_log)
        cards = [c for call in result["calls"] if call["name"] == "recommend_recipes"
                 for c in _cards(call["result"], profile)]
        stores = [dict(call["result"]) for call in result["calls"]
                  if call["name"] == "where_to_buy" and isinstance(call["result"], Mapping)]
        text = result["answer"] + (f" {UNVERIFIED}" if stores else "")
        return ChatReply(text=fix_labels(" ".join([*lead, text]).strip()), cards=tuple(cards), stores=tuple(stores),
                         mode=mode, model=model, changed=result["guard"]["changed"], route="agent")
    found = route(question, profile, tools, data)
    if model and found["route"] == "check":   # the gate decided in code; the model may only reword a failure
        report = check_and_explain(found["items"], "", profile, model=model, url=url)
        found.update(text=report["text"], checks=[report])
    guard = guard_answer(found["text"], profile, question)
    if guard["changed"]:
        _log(audit_log, guard["reason"], mode)
    return ChatReply(text=fix_labels(" ".join([*lead, guard["answer"]]).strip()), cards=tuple(found["cards"]),
                     checks=tuple(found["checks"]), stores=tuple(found["stores"]), mode=mode, model=model,
                     changed=guard["changed"], route=found["route"])


def suggested_questions(profile: UserProfile, kitchen_cuisine: str = "", recipe_ingredient: str = "") -> list[str]:
    """The five suggested questions (CHEF_CHAT.md section 2), built from the profile so they always make sense."""
    cuisine = kitchen_cuisine or (profile.cuisines[0] if profile.cuisines else "")
    avoided = next((_TYPICAL[r] for r in [*(["vegan"] if profile.vegan else []),
                                          *(["vegetarian"] if profile.vegetarian else []),
                                          *profile.diets, *profile.avoid] if r in _TYPICAL), "butter")
    calories = int(profile.calories_per_meal or 500)
    return [f"Suggest a {cuisine + ' ' if cuisine else ''}dinner for me", "Is this recipe OK for me?",
            f"What can I use instead of {avoided}?", f"Something under {calories} calories?",
            f"Where can I buy {recipe_ingredient or 'fish sauce'}?"]


# a common ingredient each rule leaves out, for the swap question
_TYPICAL = {"vegan": "butter", "vegetarian": "chicken broth", "halal_friendly": "bacon", "kosher_friendly": "bacon",
            "contains_dairy": "butter", "contains_gluten": "flour", "contains_egg": "eggs",
            "contains_peanut": "peanut butter", "contains_tree_nut": "almonds", "contains_pork": "bacon",
            "contains_shellfish": "shrimp", "contains_fish": "fish sauce", "contains_soy": "soy sauce",
            "contains_alcohol": "white wine", "contains_sesame": "sesame oil"}
