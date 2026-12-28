
"""
- So define the client.
- We then we pass the url and the prompt to the agent.

* I am stuck between choosing the static or the agentic extraction method.
"""
from google import genai
from pydantic import AnyUrl
import time
from dotenv import load_dotenv
import os
import time
import asyncio
from datetime import timedelta
from storage.storage import descriptionPath, save

load_dotenv()

class VideoProcess:
    def __init__(self, url:str):
        self.url = url

    MODEL = "gemini-3.8-flash"

    # Seconds to wait before each new attempt when Gemini is overloaded
    RETRY_WAITS = [30, 60, 120]

    VIDEO_ANALYSIS_PROMPT = """
You are watching a trading strategy video. Write a faithful, detailed record of what the
trader says AND shows on screen, so that someone who has not seen the video could
reconstruct the exact strategy and find the example trades on a chart themselves.

General rules:
- Record only what is said or shown. Do not interpret, improve, or complete the strategy.
- Include a video timestamp (MM:SS) for every point.
- Quote the trader's exact words for anything that defines a rule or a concept.
- When the trader refers to something on screen ("this line", "here"), describe exactly what
  is visible: indicator names and settings, labels, drawn lines, boxes, highlighted candles.
- If something is unclear, hard to read, or not shown, say so explicitly. Never guess.

Structure your answer with these sections:

1. OVERVIEW
   Name of the strategy (if named), assets and timeframes shown, and whether it is for
   buying, selling short, or both.

2. DEFINITIONS
   Every term the trader uses (e.g. "fair value gap", "old high", "swing failure pattern",
   "liquidity"). For each: the trader's exact explanation with a timestamp, and what was drawn
   on the chart to illustrate it. If a term is used but never explained, write "not explained".

3. CHART SETUP
   Everything visible on the charts: indicators with their settings, timeframe labels,
   asset names, levels or lines drawn, and any on-screen text.

4. ENTRY RULES
   Every condition for entering a trade, in the order explained, with exact quotes and
   timestamps. Note whether conditions must all happen together or whether one is enough,
   if the trader says so. If the trader describes alternative setups, describe each separately.

5. EXIT RULES
   How trades are closed: take-profit, exit signals, invalidation, and stop-loss.
   Include exact placement, or note that none was given.

6. RISK MANAGEMENT
   Position size, risk per trade, risk-reward ratio, or any other risk rules mentioned.

7. EXAMPLE TRADES
   For EVERY trade or setup shown on a chart, report each item below. These will be used to
   find the exact same trade in historical price data, so precision matters more than anything.
   - Video timestamp range where the trade is shown.
   - Asset: the exact symbol as shown on the chart (e.g. "NQ1!"), and the exchange if visible.
   - Chart timeframe as shown on the chart (e.g. "1h", "4h").
   - Direction: long or short.
   - Entry date and time: read it from the chart's date/time axis or the crosshair label.
     Give it in the format YYYY-MM-DD HH:MM where possible, and state the time zone if shown.
   - Entry, stop-loss and target prices: read them from the price scale, from price labels,
     or from the position tool if one is used. Give the exact numbers shown.
   - The levels the trade is based on (e.g. "old high at 21,450"), with their prices.
   - Outcome, if shown: hit target, stopped out, still open, or not shown.
   - Readability: for EACH of date and prices, say "clearly readable", "approximate"
     (e.g. only the week, or a price area), or "not readable". Never estimate a value
     that is not readable; write "not readable" instead.

8. CONDITIONS AND CAVEATS
   When the trader says the strategy works or does not work (market conditions, sessions,
   news, days of the week), and anything described as optional or based on personal judgement.

9. UNCLEAR OR MISSING
   Anything vague, contradictory, unreadable on screen, or never explained.
"""

    async def processVideo(self) -> str:

        # Reuse the saved description if this video was already processed
        path = descriptionPath(self.url, self.VIDEO_ANALYSIS_PROMPT, self.MODEL)

        if path.exists():
            print(f"Using saved video description: {path}")
            return path.read_text(encoding="utf-8")

        client = genai.Client(api_key = os.getenv("GEMINI"))

        # The final None means: no more attempts after this one
        for wait in [*self.RETRY_WAITS, None]:

            interaction = await self.runInteraction(client)

            overloaded = interaction.status == "failed" and any(
                error.code == "UNAVAILABLE" for error in interaction.errors or []
            )

            if not overloaded or wait is None:
                break

            print(f"Gemini is overloaded. Trying again in {wait} seconds")

            await asyncio.sleep(wait)

        # Stop here if the video failed, otherwise the next step would invent a strategy
        if interaction.status != "completed" or not interaction.output_text:
            raise RuntimeError(
                f"Video processing failed (status: {interaction.status}, errors: {interaction.errors})"
            )

        save(path, interaction.output_text)

        return interaction.output_text

    # Sends the video to Gemini once and waits until it is finished
    async def runInteraction(self, client):

        interaction = await client.aio.interactions.create(

            model=self.MODEL,
            input=[
                {"type": "text", "text": self.VIDEO_ANALYSIS_PROMPT},
                {
                    "type": "video",
                    "uri": self.url
                }
            ],

            background = True

        )

        start = time.perf_counter()

        while interaction.status in ("queued", "in_progress"):

            el_time = int(time.perf_counter() - start)

            minute, second = divmod(el_time,60)

            print(f"Processing....Time: {minute:02d}:{second:02d}")

            await asyncio.sleep(3)

            interaction = await client.aio.interactions.get(interaction.id)

        return interaction

#
# test = VideoProcess(url="https://youtu.be/23O3S4K1mGY?si=RSxdOMmecSkoA-y-")
# test.processVideo()