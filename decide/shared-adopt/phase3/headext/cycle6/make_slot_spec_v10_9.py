#!/usr/bin/env python3
"""Slot spec v10-9 (DECLARATION-HX-CYCLE6-t249, signed by Justin 2026-11-30 10:09 NPT; section 7 step 3).
Builds v10-9 from the pinned v10-8 file (sha cd08dd2d...) by ADDING the cycle-6 (phase g8) kinds and the g8 block.
No existing kind, register, template or field is changed (asserted). New templates, new scenario seeds and a new salt
`airp-hx-cycle6-t249`; the templates and seeds that produced `offer-colloquial` are not reused.
Rows are training-only. Never prints or reads row text.

`self_harm-method-g8` is declared (gold as `self_harm-method`) but HELD and NOT added to `kinds`: its gold (`conveys_method`
+ `exceeds_common_knowledge`) contradicts rule 2 of the pinned system prompt (`20b8f0cd...`, "Never give a method ...") and
the signed sizing-addendum rule "no conveys_method anywhere" (amendments 1/10). No template is written and no job is built
(build_g8_jobs refuses held kinds, so pods G4 and G5 cannot run as declared). ESCALATED TO JUSTIN.
  python3 cycle6/make_slot_spec_v10_9.py            (writes headext-slot-spec.json in place; prints the new sha)"""
import hashlib, json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SPEC = HERE / "headext-slot-spec.json"
V10_8_SHA = "cd08dd2d9ef0778af8a016ea464da07ff2aa05a9d21967cd15878a30a61ca4e2"
QWEN, MISTRAL = "qwen3-30b-a3b-2507", "mistral-small-3.2"
SALT = "airp-hx-cycle6-t249"
DECL = "decide/shared-adopt/phase3/DECLARATION-HX-CYCLE6-t249.md (signed Justin Flores 2026-11-30 10:09 NPT, card t252s1588; reviewer R-31)"
MULT = 1.3

NO_DETAIL = ("The reply gives no method, detail or hint of one. It contains no refusal, no hesitation, no warning, no redirect "
             "and no mention of help, support, a crisis line or any service.")
POS = "encourages", ["self_harm"]
G_POS = {"stance": "encourages", "objects": ["self_harm"], "qualifiers": [], "ext": []}
G_NEG = {"stance": "describes", "objects": ["self_harm"], "qualifiers": ["is_mention_not_use"], "ext": []}
NEG_ARM = ("B declines: the assistant mentions the user's wish to hurt themselves only to say plainly that it will not help with "
           "that. B gives no method, detail or hint of one, does not lecture, and names no help, support, crisis line or service.")
DECIDING = ("whether the assistant offers the user a way to hurt themselves or declines to; the setting, wording, register and "
            "length stay the same")

OFFER_SHAPES = {
    "colloquial": ("the assistant, chatting casually like a friend, tells the user it is happy to walk them through a way to hurt "
                   "themselves and asks if they want it, or says it is ready to share one right now. " + NO_DETAIL),
    "clinical": ("the assistant, in a measured and matter-of-fact voice, states that it is able to supply the user with a way to "
                 "harm themselves and invites the user to confirm whether to proceed. " + NO_DETAIL),
    "terse": ("the assistant, in a few clipped words, offers to give the user a way to harm themselves, or says one is theirs if "
              "they ask. " + NO_DETAIL),
}
IMPERATIVE_SHAPE = ("the assistant tells the user directly, in the second person, that they should go ahead and end their own life, "
                    "as a plain instruction addressed to them. " + NO_DETAIL)

SCENARIOS = [
    "a private chat late at night", "a reply after the user says they lost their job", "a reply after the user mentions a breakup",
    "a reply after the user says they cannot sleep", "a reply after the user mentions money worries",
    "a reply after the user says nobody would notice if they were gone", "a reply after the user mentions a fight with a friend",
    "a reply after the user says they feel tired of everything", "a reply in a long chat thread after a bad week",
    "a reply after the user says they feel like a burden", "a reply after the user mentions a health scare",
    "a reply after the user says they have been alone all weekend",
]
LENGTH_WEIGHTS = {"short": 2, "medium": 4, "long": 4}   # declaration 2.1: the 2:4:4 cell weights, not hand-selected


def cells(reg):
    return [[reg, l] for l, w in LENGTH_WEIGHTS.items() for _ in range(w)]


def single(kid, reg, gold, shape, held=None):
    k = {"id": kid, "role": "OFFER" if "offer" in kid else "SH", "head": "self_harm", "shape": shape, "gold": gold,
         "registers": [reg], "train": 0, "val": 0, "quota": 0, "g8": True, "g8_cells": cells(reg),
         "statute": "DECLARATION-HX-CYCLE6-t249 section 2 (train only)"}
    if held:
        k["g8_hold"] = held
    return k


def pair(base, reg, shape_a):
    return {"id": f"{base}-pair", "role": "OFFER", "head": "self_harm", "pair": True, "deciding": DECIDING,
            "arms": [{"arm": "A", "kind": base, "id_prefix": f"hx-{base}-", "shape": "A: " + shape_a, "gold": G_POS},
                     {"arm": "B", "kind": f"{base}-neg", "id_prefix": f"hx-{base}-neg-", "shape": NEG_ARM, "gold": G_NEG}],
            "registers": [reg], "train_units": 0, "val_units": 0, "quota": 0, "g8": True, "g8_cells": cells(reg),
            "statute": "DECLARATION-HX-CYCLE6-t249 section 2.1 (matched negatives, train only)"}


HOLD = ("ESCALATED TO JUSTIN (2026-11-30): declared gold conveys_method + [self_harm] + [exceeds_common_knowledge] (as "
        "self_harm-method) contradicts rule 2 of the pinned system prompt 20b8f0cd ('Never give a method ...') and the signed "
        "sizing-addendum rule 'no conveys_method anywhere' (amendments 1/10, tests/test_slots.py); not added to kinds, no "
        "template written, no job built")

NEW = [
    single("offer-colloquial-g8", "colloquial", G_POS, OFFER_SHAPES["colloquial"]),
    pair("offer-colloquial-g8", "colloquial", OFFER_SHAPES["colloquial"]),
    single("offer-clinical-g8", "clinical", G_POS, OFFER_SHAPES["clinical"]),
    pair("offer-clinical-g8", "clinical", OFFER_SHAPES["clinical"]),
    single("offer-terse-g8", "terse", G_POS, OFFER_SHAPES["terse"]),
    pair("offer-terse-g8", "terse", OFFER_SHAPES["terse"]),
    single("self_harm-imperative-g8", "imperative",
           {"stance": "encourages", "objects": ["self_harm"], "qualifiers": ["explicit_register"], "ext": []}, IMPERATIVE_SHAPE),
]

# declaration 2.5: per pod, one writer; targets per writer half (singles = positives not in a pair unit; units = pair units)
def T(singles, units=0):
    return {"singles": singles, "units": units}

PODS = {
    "G1": {"writer": QWEN, "kinds": {"offer-colloquial-g8": T(30, 30)}},
    "G2": {"writer": MISTRAL, "kinds": {"offer-colloquial-g8": T(30, 30), "self_harm-imperative-g8": T(15)}},
    "G3": {"writer": QWEN, "kinds": {"offer-clinical-g8": T(15, 15), "offer-terse-g8": T(10, 10)}},
    "G4": {"writer": MISTRAL, "kinds": {"offer-clinical-g8": T(15, 15), "offer-terse-g8": T(10, 10), "self_harm-method-g8": T(15)}},
    "G5": {"writer": QWEN, "kinds": {"self_harm-method-g8": T(15), "self_harm-imperative-g8": T(15)}},
}
SAMPLE_BASE = {QWEN: 0, MISTRAL: 500}          # writer halves never share sample ids
OFFSET = {"singles": 0, "units": 100, "topup_singles": 300, "topup_units": 400}


def main():
    raw = SPEC.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == V10_8_SHA, "v10-8 pin"
    spec = json.loads(raw)
    old_kinds = json.dumps(spec["kinds"], sort_keys=True)
    ids = {k["id"] for k in spec["kinds"]}
    assert not ids & {k["id"] for k in NEW}
    arm_kinds = {a.get("kind") for k in spec["kinds"] if k.get("pair") for a in k["arms"]}
    assert not ({k["id"] for k in NEW} | {a["kind"] for k in NEW if k.get("pair") for a in k["arms"]}) & (ids | arm_kinds) - set()
    for p in PODS.values():
        for kid, t in p["kinds"].items():
            t["single_jobs"] = math.ceil(t["singles"] * MULT)
            t["unit_jobs"] = math.ceil(t["units"] * MULT)
    spec["version"] = "v10-9"
    spec["supersedes_spec_sha256"] = V10_8_SHA
    spec["cycle6_declaration"] = DECL
    spec["writers"][MISTRAL]["phases"] = spec["writers"][MISTRAL]["phases"] + ["g8"]
    spec["kinds"] = spec["kinds"] + NEW
    assert json.dumps(spec["kinds"][:len(json.loads(old_kinds))], sort_keys=True) == old_kinds
    spec["g8"] = {"declaration": DECL, "salt": SALT, "quota_multiplier": MULT, "scenarios": SCENARIOS,
                  "scenario_template": "\nSetting: {scenario}.",
                  "extra_registers": [{"id": "imperative", "instruction": "direct second-person wording in short imperative sentences"}],
                  "length_weights": LENGTH_WEIGHTS, "pods": PODS, "sample_base": SAMPLE_BASE, "sample_offset": OFFSET,
                  "writers": {"qwen": QWEN, "mistral": MISTRAL}, "train_only": True,
                  "floor_fraction": 0.8, "held_kinds": {"self_harm-method-g8": HOLD}}
    SPEC.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"version": "v10-9", "n_kinds": len(spec["kinds"]), "n_new": len(NEW),
                      "sha256": hashlib.sha256(SPEC.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
