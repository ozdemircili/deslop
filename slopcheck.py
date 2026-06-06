#!/usr/bin/env python3
"""
slopcheck — flag the tells that make text read as AI-generated.

Zero dependencies (Python 3.8+ stdlib only). Reads a file or stdin, reports
each tell with its line number and category, and prints a slop score
(weighted hits per 1,000 words). It does NOT rewrite — it points; a human
or model fixes with judgment. Deleting flags blindly produces worse prose
than leaving them in.

Usage:
    python slopcheck.py draft.md
    cat draft.md | python slopcheck.py
    python slopcheck.py draft.md --json
    python slopcheck.py draft.md --min-severity medium
"""

import argparse
import json
import re
import sys

# (category, severity, regex, note)
# severity weights: high=3, medium=2, low=1
TELLS = [
    # --- Dead-giveaway stock phrases (high) ---
    ("filler-opener", "high", r"\bit'?s (?:worth|important) (?:noting|to note|to mention)\b", "Says nothing. Cut it and state the point directly."),
    ("filler-opener", "high", r"\bit (?:is|'s) important to (?:understand|remember|recognize|consider)\b", "Filler throat-clearing. Delete and start with the substance."),
    ("epoch-cliche", "high", r"\bin today'?s (?:fast[- ]paced|ever[- ]changing|digital|modern|rapidly evolving) (?:world|world\.|landscape|era|age)\b", "Generic essay opener. Cut entirely."),
    ("epoch-cliche", "high", r"\bin the (?:ever[- ]evolving|fast[- ]paced|dynamic) (?:world|landscape|realm) of\b", "Cut. Get to the actual subject."),
    ("realm-vocab", "high", r"\bin the realm of\b", "'In the realm of' = 'in'. Replace or delete."),
    ("realm-vocab", "high", r"\b(?:tapestry|treasure trove|beacon of|symphony of|kaleidoscope of)\b", "Purple metaphor. Say the plain thing."),
    ("delve", "high", r"\bdelv(?:e|es|ing|ed)\b", "'Delve' is the single most flagged AI word. Use 'look at', 'dig into', or just cut."),
    ("dive-in", "high", r"\b(?:let'?s|we'?ll|we will) (?:dive|jump) (?:in|into|right in)\b", "Conversational filler before content. Start with the content."),
    ("testament", "high", r"\b(?:a |is a |stands as a )?testament to\b", "Cliche. Describe what it actually shows."),
    ("not-just-x", "high", r"\bnot (?:just|only|merely|simply) (?:about )?[^.,;]{2,40}?(?:,\s*(?:it'?s|but|they'?re)|\s+but\s)", "The 'not just X, it's Y' antithesis is a top tell. Make one clear claim."),
    ("game-changer", "high", r"\bgame[- ]chang(?:er|ing)\b", "Hype cliche. State the specific effect instead."),
    ("sign-off", "high", r"\bi hope this helps\b", "Assistant sign-off. Cut for any non-chat text."),
    ("sign-off", "high", r"\b(?:feel free to|don'?t hesitate to) (?:reach out|ask|let me know|contact)\b", "Assistant boilerplate. Cut."),
    ("sycophancy", "high", r"(?m)^\s*(?:certainly|absolutely|great question|of course|sure thing)[!,.]", "Opening pleasantry. Delete the first line."),

    # --- Overused vocabulary (medium) ---
    ("hype-verb", "medium", r"\b(?:unleash|unlock|supercharge|elevate|harness the power of|revolutionize|empower)\b", "Marketing verb. Use a concrete verb."),
    ("corporate", "medium", r"\b(?:leverage|utilize|facilitate)\b", "Prefer 'use'/'help'. These add length, not meaning."),
    ("seamless", "medium", r"\bseamless(?:ly)?\b", "Almost never literally true. Cut or be specific."),
    ("robust", "medium", r"\brobust\b", "Vague intensifier. Say what makes it sturdy."),
    ("role-cliche", "medium", r"\bplays? a (?:crucial|vital|pivotal|key|significant|critical) role\b", "Replace with what it actually does."),
    ("comprehensive", "medium", r"\b(?:comprehensive guide|deep dive|in[- ]depth look)\b", "Title-padding. Name the topic."),
    ("transition-cliche", "medium", r"\b(?:that being said|at the end of the day|needless to say|when it comes to|the bottom line(?: is)?)\b", "Conversational connective tissue. Tighten."),
    ("summary-tag", "medium", r"(?im)^\s*(?:in conclusion|in summary|to sum up|in essence)\b", "If the reader needs a label to find the conclusion, restructure instead."),
    ("double-edged", "medium", r"\b(?:double[- ]edged sword|delicate balance|fine line between)\b", "Cliche framing. State the specific tradeoff."),
    ("ensure", "medium", r"\bensure(?:s|d|ing)?\b", "Often hides vagueness. Prefer 'make sure' or name the mechanism."),

    # --- Density / structural (low; flagged, then judged in summary) ---
    ("hedge", "low", r"\b(?:arguably|it could be argued that|some might say|it'?s safe to say)\b", "Hedging filler. Commit or cut."),
    ("rule-of-three", "low", r"\bfrom [^.,;]{1,25} to [^.,;]{1,25},", "'From X to Y,' openers cluster in AI text. Vary or cut."),
    ("soft-transition", "low", r"(?im)^\s*(?:furthermore|moreover|additionally|consequently)\b", "Stacked formal transitions read robotic. Use plain connectors."),
    ("emoji-bullet", "low", r"(?m)^\s*[-*•]?\s*[\U0001F300-\U0001FAFF\u2600-\u27BF]\s*\*?\*?\w", "Emoji-led bullets/headers are a strong tell in prose docs."),
]

WEIGHTS = {"high": 3, "medium": 2, "low": 1}
SEV_ORDER = {"low": 0, "medium": 1, "high": 2}


def find_tells(text, min_sev="low"):
    lines = text.splitlines()
    floor = SEV_ORDER[min_sev]
    hits = []
    for i, line in enumerate(lines, 1):
        for cat, sev, pattern, note in TELLS:
            if SEV_ORDER[sev] < floor:
                continue
            for m in re.finditer(pattern, line, re.IGNORECASE):
                hits.append({
                    "line": i,
                    "category": cat,
                    "severity": sev,
                    "match": m.group(0).strip(),
                    "note": note,
                })
    return hits


def em_dash_density(text):
    words = max(len(text.split()), 1)
    dashes = text.count("—") + len(re.findall(r"\S--\S|\S\s--\s\S", text))
    per_1k = dashes / words * 1000
    return dashes, round(per_1k, 1)


def score(text, hits):
    words = max(len(text.split()), 1)
    weighted = sum(WEIGHTS[h["severity"]] for h in hits)
    per_1k = weighted / words * 1000
    return round(per_1k, 1), words, weighted


def verdict(s):
    if s < 3:
        return "clean — reads human"
    if s < 8:
        return "light — a few habits to trim"
    if s < 18:
        return "moderate — noticeably AI-flavored"
    return "heavy — reads unmistakably AI-generated"


def main():
    ap = argparse.ArgumentParser(description="Flag AI writing tells.")
    ap.add_argument("file", nargs="?", help="Text/markdown file (omit to read stdin)")
    ap.add_argument("--json", action="store_true", help="Machine-readable output")
    ap.add_argument("--min-severity", choices=["low", "medium", "high"],
                    default="low", help="Hide tells below this severity")
    args = ap.parse_args()

    text = open(args.file, encoding="utf-8").read() if args.file else sys.stdin.read()
    if not text.strip():
        print("No input.", file=sys.stderr)
        sys.exit(1)

    hits = find_tells(text, args.min_severity)
    s, words, weighted = score(text, hits)
    dash_count, dash_per_1k = em_dash_density(text)

    if args.json:
        print(json.dumps({
            "words": words,
            "slop_score": s,
            "verdict": verdict(s),
            "weighted_hits": weighted,
            "em_dashes": {"count": dash_count, "per_1000_words": dash_per_1k},
            "hits": hits,
        }, indent=2))
        return

    print(f"\n  slopcheck — {words} words")
    print(f"  score {s}/1000w  ·  {verdict(s)}\n")

    if not hits:
        print("  No tells found at this severity level. Nice.\n")
    else:
        by_line = sorted(hits, key=lambda h: (h["line"], -SEV_ORDER[h["severity"]]))
        for h in by_line:
            tag = {"high": "!!", "medium": " !", "low": "  "}[h["severity"]]
            print(f"  L{h['line']:<4} {tag} [{h['category']}] \"{h['match']}\"")
            print(f"           → {h['note']}")
        print()

    if dash_per_1k > 12:
        print(f"  note: {dash_count} em-dashes ({dash_per_1k}/1000w). Em-dashes aren't")
        print("        banned, but this density is itself a tell — vary punctuation.\n")

    print("  Reminder: don't blind-delete. Rewrite the underlying sentence so the")
    print("  point survives. A flag is a question, not a verdict.\n")


if __name__ == "__main__":
    main()
