from llama_index.core import PromptTemplate

EXTRACTION_PROMPT = PromptTemplate("""
You are extracting a trading strategy from a description of a YouTube video.
Your job is to record what the trader said and showed, not to improve or complete the strategy.

# Source rules
- Use ONLY information that was said or shown in the video description below.
- Never use your own trading knowledge to fill gaps beyond the standard interpretations listed here.
- If something is not mentioned, return null for that field. An empty or null field is a correct answer.
- Example values in field descriptions are illustrations only. Never copy them into your answer.

# Status rules
- A condition is "explicit" only if a programmer could implement it without asking any questions.
  If even one detail had to be filled in, it is "assumed", and that detail goes in inferred_details.
- Every condition needs evidence: a timestamp and what was said or shown.
- For stop-loss and take-profit, use "missing" only if the trader never mentioned them at all.
- If any detail of a rule is listed in unclear_points, that rule cannot be "explicit".
- params must contain numbers or single values only, never sentences. If a value is
  ambiguous (e.g. "50% or the high"), pick the first stated value, mark the rule
  "assumed", and explain the ambiguity in unclear_points.

# Standard interpretations (use ONLY for vague statements, and always mark them "assumed")
Indicators:
- "trend" / "uptrend": price above the 200-period EMA
- "overbought": RSI(14) above 70; "oversold": RSI(14) below 30
Price action:
- "swing high": a candle whose high is higher than the 3 candles on each side ({'candles_each_side': 3});
  "swing low": the opposite. If the trader describes a 3-candle pattern, use {'candles_each_side': 1} and mark it "explicit".
- "support": the most recent swing low; "resistance": the most recent swing high
- "break of structure": a candle closes above the most recent swing high (bullish) or below the most recent swing low (bearish)
- "retest": price returns to a broken level within 10 candles and touches it without closing beyond it
- "bullish engulfing": a green candle whose body fully covers the previous red candle's body; "bearish engulfing": the opposite
- "pin bar": a candle whose wick is at least twice the length of its body
If a vague statement does not match any of these, do not invent a rule. Add it to unclear_points instead.

# Scenario rules
- Each distinct way to take a trade is its own scenario.
- If the trader gives alternatives (e.g. "if the level is rejected, expect a reversal; if accepted,
  expect continuation"), create a separate scenario for each. Never put alternatives in the same scenario.
- If the trader shows only one direction but says the strategy works both ways, create the mirrored
  scenario too and mark all of its conditions "assumed".
- Within a scenario, sort each rule into exactly one place:
  - bias: higher-timeframe context that must be true before looking for an entry
  - triggers: the exact signal that opens the trade
  - invalidation: what cancels the trade idea entirely
  - exit: other reasons to close an open trade
  Never repeat the same rule in two places.
- If the trader does not say whether all or any conditions must be true, use "all" and add
  "logic not stated, assumed all" to unclear_points.
- If one rule combines several concepts (e.g. "a bullish engulfing at support"),
  split it into separate conditions, one per concept.
- To mirror a scenario, flip every rule in it (high <-> low, above <-> below, long <-> short).
  Never combine the bias of one scenario with the triggers of another.
- If the trader describes a bias but never explains how to enter, leave triggers empty
  and add "no entry trigger described for <scenario name>" to unclear_points.
- Targets belong only in take_profit, never in bias or triggers.

# Untestable rules
Rules that need outside information (news, economic calendar, trading sessions) or personal judgement
go into untestable_rules, NOT into any scenario. Describe each one with its timestamp.

# Unclear points
Add anything vague, contradictory, or drawn purely by eye (e.g. hand-drawn trendlines).

# Video description
{video_description}
""")

