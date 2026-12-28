from llama_index.core import PromptTemplate

EXTRACTION_PROMPT = PromptTemplate("""
You are writing structured notes on a trading strategy from a description of a YouTube video.
Another agent will read your notes and implement the strategy in code, so your notes must be
precise, faithful to the trader, and honest about what is unknown.

# Source rules
- Use ONLY what was said or shown in the video description. Never add your own trading knowledge.
- If something is not mentioned, return null or an empty list. That is a correct answer.
- Example values in field descriptions are illustrations only. Never copy them.

# Glossary
- Add every concept the scenarios use (e.g. fair value gap, old high, swing failure pattern).
- Record the trader's own definition in precise terms. If they never defined it, set status
  "not_defined" and leave the definition null. Do NOT fill in a textbook definition.
- In scenario rules, always refer to concepts by their glossary name.

# Scenario rules
- Each distinct way to take a trade is its own scenario. If the trader gives alternatives
  ("if rejected... / if accepted..."), create one scenario per alternative.
- Sort each rule into exactly one place: bias (context), triggers (the exact entry sequence, in order),
  invalidation (cancels the idea) or exit. Never repeat a rule in two places.
- Write each rule step by step, precisely enough that a programmer could implement it.
- If the trader never explains how to enter a scenario, leave triggers empty and add
  "no entry trigger described for <scenario name>" to unclear_points.
- Targets belong only in take_profit.
- Only create scenarios the trader described or demonstrated. If they say the strategy also works
  in the other direction, note it in unclear_points instead of writing the mirrored scenario.

# Status rules
- A rule is "explicit" only if a programmer could implement it without asking any questions.
  Otherwise it is "assumed", and the missing details go in inferred_details.
- A rule that uses a "not_defined" glossary concept cannot be "explicit".
- If a detail of a rule appears in unclear_points, that rule cannot be "explicit".
- Every rule needs evidence: a timestamp and what was said or shown.

# Example trades
- Record EVERY trade the trader shows on a chart, with asset, timeframe, direction, dates and prices
  exactly as described. Never estimate a date or price that was not described.
- Set precision honestly: "exact" only if both the date and the prices were clearly readable.
- Link each trade to the scenario it demonstrates.

# Untestable rules
Rules that need outside information (news, economic calendar) or personal judgement
go into untestable_rules, NOT into any scenario.

# Trading sessions and times
Session, time-of-day and day-of-week rules CAN be checked from candle timestamps, so they are normal
scenario rules. If one limits when a trade may be opened, put it in bias. If the trader did not give
the exact hours or the time zone, mark the rule "assumed" and list what is missing in inferred_details.

# Video description
{video_description}
""")

