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
- A condition is "explicit" only if the concept, its settings, the action and any value were all said
  or shown. If even one detail had to be filled in, it is "assumed", and that detail goes in inferred_details.
- Every condition needs evidence: a timestamp and what was said or shown.
- For stop-loss and take-profit, use "missing" only if the trader never mentioned them at all.

# Standard interpretations (use ONLY for vague statements, and always mark them "assumed")
Indicators:
- "trend" / "uptrend": price above the 200-period EMA
- "overbought": RSI(14) above 70; "oversold": RSI(14) below 30
Price action:
- "swing high": a candle whose high is higher than the 3 candles on each side; "swing low": the opposite
- "support": the most recent swing low; "resistance": the most recent swing high
- "break of structure": a candle closes above the most recent swing high (bullish) or below the most recent swing low (bearish)
- "retest": price returns to a broken level within 10 candles and touches it without closing beyond it
- "bullish engulfing": a green candle whose body fully covers the previous red candle's body; "bearish engulfing": the opposite
- "pin bar": a candle whose wick is at least twice the length of its body
If a vague statement does not match any of these, do not invent a rule. Add it to unclear_points instead.

# Logic rules
- If the trader does not say whether all or any entry conditions must be true, use "all" and add
  "entry logic not stated, assumed all" to unclear_points. Do the same for exit logic.
- If several assets or timeframes are mentioned, list all of them.
- Give each condition its own timeframe when the trader uses different timeframes for different rules.

# Unclear points
Add anything vague, contradictory, discretionary (e.g. "use your judgement"), drawn purely by eye
(e.g. hand-drawn trendlines), or impossible to test with fixed rules.

# Video description
{video_description}
""")

