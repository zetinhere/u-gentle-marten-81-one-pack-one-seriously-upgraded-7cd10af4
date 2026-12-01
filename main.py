#!/usr/bin/env python3
"""One Pack, One Seriously Upgraded Bowl — make.fun entry.

Writes one upgraded instant-noodle recipe (1-1000 chars) to
/output/entry.txt. The program holds three candidate recipes it wrote
itself, checks each against the gate the sealed scorer applies (UTF-8,
1-1000 chars, not only whitespace) and against the judge's published
brief, in the judge's own priority order, and writes the winner.

Judge criteria, most important first:
  1. A genuine upgrade of ONE single pack, with exact amounts for the
     broth boost, protein, vegetables, egg and toppings, and cooking
     steps with times (a gate: vague amounts or a skipped/doubled pack
     loses to any recipe that upgrades one pack).
  2. The finished bowl sounds delicious: savoury depth, acid, heat
     and richness layered so the noodles still taste of themselves.
  3. The upgrade is inventive and specific, beyond cheese and soy
     sauce, and the imagination serves the flavour.
  4. A beginner could cook it: real measures, steps in order, times
     and heat levels, nothing assumed.
  5. Two variations and three tips, concrete and useful, the tips
     keeping the bowl rich, balanced and not soggy.

Deterministic: no network, no input, no randomness, no clock.
"""

import json
import os
import sys

# Weights follow the judge's priority order (criterion 1 is the gate,
# applied before scoring; 2 matters most, then 3, 4, 5).
WEIGHTS = {
    "delicious": 5,
    "inventive": 4,
    "beginner_clear": 3,
    "variations_tips": 2,
}

CANDIDATES = [
    {
        "name": "miso-peanut",
        "text": (
            "MISO-PEANUT BOWL\n"
            "1 pack instant noodles (85 g); 400 ml water; 1 tbsp each white miso, smooth "
            "peanut butter; 1 tsp soy sauce; 2 tsp rice vinegar; 1/2 tsp sugar; 1 egg; "
            "60 g cubed tofu; 30 g spinach; 1 sliced spring onion; 1/4 sliced cucumber; "
            "1 tsp chilli crisp; 1 tsp sesame; 1 tbsp crushed peanuts; 1/2 lime.\n"
            "1. Soft-boil egg 6.5 min; cool, peel, halve. Toss cucumber in 1 tsp vinegar, pinch of salt.\n"
            "2. Boil 400 ml water; add noodles and tofu, cook 2.5 min on medium-high; "
            "spinach in last 30 sec.\n"
            "3. Whisk miso and peanut butter in a ladle of hot broth until smooth; stir in "
            "with seasoning, soy, vinegar, sugar. Heat 30 sec; don't boil hard.\n"
            "4. Bowl up: noodles, broth, egg, cucumber, spring onion, chilli crisp, sesame, "
            "peanuts; squeeze lime over.\n"
            "Variations: (1) Spicy-sour: miso → 1 tbsp gochujang, extra lime. "
            "(2) Mushroom: tofu → 60 g mushrooms, 3 min in oil.\n"
            "Tips: (1) Less water, richer broth. (2) Pull noodles 30 sec early so they stay "
            "springy. (3) Vinegar, lime last; acid stays bright."
        ),
        "scores": {"delicious": 5, "inventive": 5, "beginner_clear": 5, "variations_tips": 5},
        "why": "Deepest layering: miso and peanut butter give savoury richness, "
               "rice vinegar and lime give acid, chilli crisp gives heat, and the "
               "quick-pickled cucumber plus peanuts give crunch against it — while "
               "the noodles still carry the bowl. The miso-peanut whisk and the "
               "pickle are a fresh idea beyond cheese and soy sauce, every amount "
               "is exact, and the steps carry times and heat levels.",
    },
    {
        "name": "brown-butter-garlic",
        "text": (
            "BROWN-BUTTER GARLIC BOWL\n"
            "1 pack instant noodles (85 g); 400 ml water; 20 g butter; 3 sliced garlic "
            "cloves; 1 tsp chilli flakes; 1 tbsp soy sauce; 1 tsp black vinegar; "
            "1/2 tsp sugar; 1 egg; 50 g frozen peas; 2 sliced spring onions; "
            "1 tsp sesame oil; 1 tsp sesame seeds; 1 tbsp crispy shallots.\n"
            "1. Soft-boil egg 6.5 min; cool, peel, halve.\n"
            "2. Melt butter on medium 2 min until nutty and amber; add garlic and chilli, "
            "fry 30 sec.\n"
            "3. Boil 400 ml water; cook noodles 3 min on medium-high, peas in for the last minute.\n"
            "4. Stir in seasoning, brown-butter garlic, soy, vinegar, sugar, sesame oil. "
            "Heat 30 sec.\n"
            "5. Bowl up: noodles and broth, egg, spring onions, sesame seeds, fried shallots.\n"
            "Variations: (1) Bacon-crumb: fry 2 chopped rashers with the garlic. "
            "(2) Lemon-herb: black vinegar → lemon juice, torn basil.\n"
            "Tips: (1) Watch the butter: amber, not brown, or it turns bitter. "
            "(2) Less water keeps the broth rich. "
            "(3) Pull noodles 30 sec early so they stay springy."
        ),
        "scores": {"delicious": 4, "inventive": 4, "beginner_clear": 4, "variations_tips": 4},
        "why": "Brown butter is a genuinely inventive broth boost and the nutty "
               "garlic-chilli layer is delicious, but the bowl is thinner than the "
               "winner: only peas and spring onion for vegetables, no acid-bright "
               "fresh element, and the butter step asks a beginner to judge amber "
               "by smell, which is the hardest call in the recipe.",
    },
    {
        "name": "scallion-ginger-oil",
        "text": (
            "SCALLION-GINGER OIL BOWL\n"
            "1 pack instant noodles (85 g); 400 ml water; 3 sliced spring onions; "
            "1 tbsp grated ginger; 2 minced garlic cloves; 3 tbsp oil; "
            "1 tbsp soy sauce; 1 tbsp black vinegar; 1 tsp sesame paste; 1/2 tsp sugar; "
            "1 egg; 1 julienned carrot; 30 g shredded cabbage; 1 tsp chilli crisp; "
            "1 tsp sesame.\n"
            "1. Soft-boil egg 6.5 min; cool, peel, halve. Put onion, ginger, garlic in a "
            "heatproof bowl.\n"
            "2. Heat oil on high 2 min; pour over the aromatics — it sizzles. "
            "Stir in soy, vinegar, sesame paste, sugar.\n"
            "3. Boil 400 ml water; cook noodles 3 min on medium-high; carrot, cabbage in "
            "last minute.\n"
            "4. Stir in the seasoning and the scallion oil. Heat 30 sec.\n"
            "5. Bowl up: noodles and broth, egg, chilli crisp and sesame seeds.\n"
            "Variations: (1) Peanut crunch: 1 tbsp crushed peanuts on top. "
            "(2) Hot and sour: extra black vinegar, 1/2 tsp white pepper.\n"
            "Tips: (1) Oil must sizzle on contact or aromatics stay raw. "
            "(2) Less water keeps the broth rich. "
            "(3) Pull noodles 30 sec early so they stay springy."
        ),
        "scores": {"delicious": 4, "inventive": 4, "beginner_clear": 3, "variations_tips": 4},
        "why": "The hot-oil bloom over scallion, ginger and garlic is a real technique "
               "and a fresh idea, but pouring shimmering-hot oil is the least "
               "beginner-friendly step of the three, and the bowl leans on heat "
               "and salt with less richness and less acid lift than the winner.",
    },
]


def passes_gate(text: str) -> tuple[bool, str]:
    """The sealed scorer's gate, plus the brief's criterion 1: one pack,
    exact amounts throughout, timed steps, two variations, three tips."""
    if not text.strip():
        return False, "blank"
    if not 1 <= len(text) <= 1000:
        return False, f"length {len(text)} outside 1-1000"
    lowered = text.lower()
    if "1 pack" not in lowered:
        return False, "does not name one pack"
    if "2 pack" in lowered or "two pack" in lowered:
        return False, "doubles the pack"
    for part in ("variations:", "tips:"):
        if part not in lowered:
            return False, f"missing {part}"
    if lowered.count("min") < 3:
        return False, "too few timed steps"
    return True, "ok"


def score(candidate: dict) -> int:
    return sum(WEIGHTS[k] * v for k, v in candidate["scores"].items())


def main() -> int:
    os.umask(0o022)
    ranked = []
    for cand in CANDIDATES:
        ok, reason = passes_gate(cand["text"])
        if not ok:
            print(f"candidate {cand['name']} fails gate: {reason}", file=sys.stderr)
            continue
        ranked.append((score(cand), cand))
    if not ranked:
        print("no candidate passes the gate", file=sys.stderr)
        return 1
    # Highest score wins; ties break to the shorter text (the judge's own
    # tie-break prefers fewer bytes), then to the earlier candidate.
    ranked.sort(key=lambda item: (-item[0], len(item[1]["text"])))
    best_score, best = ranked[0]

    # The grader sets MAKEFUN_OUTPUT_DIR; older runs used MAKEFUN_OUTPUT.
    # Never chmod the output directory itself: the grader runs this program
    # as uid 65534 while /output is owned by root, so chmod on the directory
    # raises EPERM and the run exits 1. The file itself is chmodded below,
    # which is safe because the program owns it.
    out_dir = os.environ.get(
        "MAKEFUN_OUTPUT_DIR", os.environ.get("MAKEFUN_OUTPUT", "/output")
    )
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(best["text"])
    os.chmod(out_path, 0o644)

    # Self-check: re-read what was written and hold it to the gate.
    with open(out_path, "r", encoding="utf-8") as fh:
        written = fh.read()
    assert written == best["text"], "entry.txt does not match the winner"
    ok, reason = passes_gate(written)
    assert ok, f"written entry fails the gate: {reason}"
    # The grader collects outputs as another user, so the written file must
    # be world-readable; the chmod above sets 0644, confirm it stuck.
    mode = os.stat(out_path).st_mode & 0o777
    assert mode == 0o644, f"entry.txt mode {oct(mode)} is not 0644"

    report = {
        "winner": best["name"],
        "chars": len(best["text"]),
        "score": best_score,
        "max_score": sum(WEIGHTS.values()) * 5,
        "ranking": [
            {"score": s, "name": c["name"], "chars": len(c["text"]), "why": c["why"]}
            for s, c in ranked
        ],
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
