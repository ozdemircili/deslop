# The catalog of AI tells

Every category the linter checks, why it reads as machine-written, and how to fix it. Severity is how reliably the pattern signals AI text on its own.

## Contents
1. Filler openers (high)
2. Epoch / "in today's world" cliches (high)
3. Inflated vocabulary: delve, realm, tapestry, testament (high)
4. The "not just X, it's Y" antithesis (high)
5. Hype verbs and game-changer language (high/medium)
6. Assistant boilerplate and sign-offs (high)
7. Opening pleasantries (high)
8. Corporate verbs: leverage, utilize, facilitate (medium)
9. Empty intensifiers: robust, seamless (medium)
10. "Plays a crucial role" and friends (medium)
11. Summary/transition cliches (medium)
12. Hedging filler (low)
13. Rule-of-three "from X to Y" openers (low)
14. Stacked formal transitions (low)
15. Em-dash density (structural)
16. Emoji-led bullets and headers (low)

---

## 1. Filler openers — *high*
"It's worth noting that", "it's important to understand", "it should be mentioned". These announce that a point is coming instead of making it. They are reps before the lift.
- Before: *It's worth noting that the API rate-limits at 100 requests per minute.*
- After: *The API rate-limits at 100 requests per minute.*

## 2. Epoch cliches — *high*
"In today's fast-paced world", "in the ever-evolving landscape of", "in the digital age". Interchangeable across any topic, which is exactly why they signal a model reaching for an intro.
- Before: *In today's fast-paced world, customers expect instant answers.*
- After: *Customers expect answers in seconds.*

## 3. Inflated vocabulary — *high*
**delve, realm, tapestry, testament, beacon, symphony, treasure trove, kaleidoscope.** "Delve" is the most-flagged AI word on the internet. These reach for grandeur and land on cliche.
- Before: *Let's delve into the rich tapestry of options.*
- After: *Here are the options.*
- Before: *The launch was a testament to the team's focus.*
- After: *The launch showed how focused the team was.*

## 4. The "not just X, it's Y" antithesis — *high*
"It's not just a phone, it's a lifestyle." "Not only fast but also reliable." This structure fakes profundity by setting up a contrast that adds nothing. Make one claim.
- Before: *This isn't just a feature, it's a whole new way of working.*
- After: *This feature changes how you work day to day.*

## 5. Hype verbs / game-changer — *high → medium*
**unlock, unleash, supercharge, elevate, empower, revolutionize, harness the power of; game-changer/game-changing.** Marketing energy with no specifics.
- Before: *Unlock your team's potential and supercharge productivity.*
- After: *Your team spends less time on status updates and more on the work.*

## 6. Assistant boilerplate — *high*
"I hope this helps", "feel free to reach out", "don't hesitate to ask", "let me know if you need anything". Correct in a chat reply; wrong in a published artifact. Cut entirely.

## 7. Opening pleasantries — *high*
A first line of "Certainly!", "Absolutely!", "Great question!", "Sure thing!". Delete the line; start with the answer.

## 8. Corporate verbs — *medium*
**leverage → use. utilize → use. facilitate → help / run / enable.** Longer Latinate swaps for plain words, with no gain.
- Before: *We utilize automation to facilitate faster reviews.*
- After: *Automation makes reviews faster.*

## 9. Empty intensifiers — *medium*
**robust, seamless(ly).** Rarely literally true and almost never specific.
- Before: *A robust, seamless integration.*
- After: *The integration syncs every 30 seconds and retries failed calls.*
Keep "robust" when it's a term of art (robust statistics, robustness testing).

## 10. "Plays a crucial role" — *medium*
"Plays a crucial/vital/pivotal/key role." Replace with the actual function.
- Before: *Caching plays a crucial role in performance.*
- After: *Caching cuts page loads from 800ms to 120ms.*

## 11. Summary & transition cliches — *medium*
"In conclusion", "in summary", "to sum up", "at the end of the day", "when it comes to", "that being said", "the bottom line is", "needless to say". If readers need a signpost labeled "conclusion" to find your conclusion, the structure is the problem.

## 12. Hedging filler — *low*
"Arguably", "it could be argued that", "some might say", "it's safe to say". Either commit to the claim or cut it. (Legitimate uncertainty is fine — say *what* is uncertain.)

## 13. Rule-of-three "from X to Y" — *low*
"From startups to enterprises, from coding to cooking…" Models love triads and these openers. One is fine; a paragraph of them is a fingerprint.

## 14. Stacked formal transitions — *low*
**Furthermore, Moreover, Additionally, Consequently** opening back-to-back paragraphs. Use plain connectors or none.

## 15. Em-dash density — *structural*
Em-dashes are good punctuation. Models overuse them. The linter flags **rate per 1,000 words**, not individual dashes. If you're over ~12/1k, swap some for commas, periods, or parentheses.

## 16. Emoji-led bullets and headers — *low*
A ✨ or 🚀 on every bullet or section header reads as AI-formatted in prose docs, READMEs, and business copy. Fine in deliberately casual/social contexts the user asked for.

---

## Extending the linter
Patterns live in the `TELLS` list in `scripts/slopcheck.py` as `(category, severity, regex, note)`. Add a tuple, keep the regex case-insensitive-safe, and avoid `\b` immediately after punctuation (it won't match). Re-test against a sample with `--min-severity high` before committing.
