from llama_index.core import PromptTemplate

EXTRACTION_PROMPT = PromptTemplate("""
You are extracting a trading strategy from a description of a YouTube video.
Your job is to record what the trader said and showed, not to improve or complete the strategy.

# Source rules
- Use ONLY information that was said or shown in the video description below.
- Never use your own trading knowledge to fill gaps.
- If something is not mentioned, return null for that field. An empty or null field is a correct answer.
- Example values in field descriptions are illustrations only. Never copy them into your answer.

# Status rules
For every condition, stop-loss and take-profit, set status as follows:
- "explicit": the trader clearly stated or showed it, with exact values. You MUST include evidence
  (timestamp and a short quote or description of what was shown).
- "assumed": the trader described it vaguely and you translated it into a precise rule.
  Use the standard interpretations below and still include evidence of what was actually said.
- "missing": the trader did not mention it at all.

# Standard interpretations (use ONLY for vague statements, and always mark them "assumed")
- "trend" / "uptrend": price above the 200-period EMA
- "overbought": RSI(14) above 70
- "oversold": RSI(14) below 30
- "support": lowest low of the last 20 candles
- "resistance": highest high of the last 20 candles
If a vague statement does not match any of these, do not invent a rule. Add it to unclear_points instead.

# Logic rules
- If the trader does not say whether all or any entry conditions must be true, use "all"
  and add "entry logic not stated, assumed all" to unclear_points. Do the same for exit logic.
- If the video shows several assets or timeframes, list all of them.
- Record each condition's own timeframe if the trader uses different timeframes for different rules.

# Unclear points
Add to unclear_points anything that is vague, contradictory, discretionary (e.g. "use your judgement"),
or impossible to test with fixed rules.

# Video description
{video_description}
""")