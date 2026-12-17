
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

load_dotenv()

class VideoProcess:
    def __init__(self, url:str):
        self.url = url

    VIDEO_ANALYSIS_PROMPT = """
    You are watching a trading strategy video. Write a faithful, detailed record of what the
    trader says AND shows on screen, so that someone who has not seen the video could
    reconstruct the exact strategy.

    Rules:
    - Record only what is said or shown. Do not interpret, improve, or complete the strategy.
    - Include a timestamp (MM:SS) for every point.
    - Quote the trader's exact words for anything that defines a rule.
    - When the trader refers to something on screen ("this line", "here"), describe exactly
      what is visible: indicator names and settings, labels, drawn lines, highlighted candles.
    - If something is unclear, hard to read, or not shown, say so. Never guess.

    Structure your answer with these sections:

    1. OVERVIEW
       What the strategy is called (if named), the assets and timeframes shown, and whether
       it is for buying, selling short, or both.

    2. CHART SETUP
       Everything visible on the charts: indicators with their settings (e.g. "EMA 21",
       "RSI 14"), timeframe labels, asset names, levels or lines drawn, and any on-screen text.

    3. ENTRY RULES
       Every condition the trader gives for entering a trade, in the order explained, with
       exact quotes and timestamps. Note whether conditions must all happen together or
       whether one is enough, if the trader says so.

    4. EXIT RULES
       How trades are closed: take-profit, exit signals, and stop-loss. Include exact values,
       or note that none were given.

    5. RISK MANAGEMENT
       Position size, risk per trade, risk-reward ratio, or any other risk rules mentioned.

    6. EXAMPLE TRADES
       For each example trade shown: timestamp, asset, timeframe, where the entry, stop-loss
       and exit were placed, and why the trader says they were placed there.

    7. CONDITIONS AND CAVEATS
       When the trader says the strategy works or does not work (market conditions, sessions,
       news), and anything described as optional or based on personal judgement.

    8. UNCLEAR OR MISSING
       Anything vague, contradictory, unreadable on screen, or never explained.
    """

    async def processVideo(self):

        client = genai.Client(api_key = os.getenv("GEMINI"))

        interaction = await client.aio.interactions.create(

            model='gemini-3.8-flash',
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

        while interaction.status == "in_progress":

            el_time = int(time.perf_counter() - start)

            minute, second = divmod(el_time,60)

            print(f"Processing....Time: {minute:02d}:{second:02d}")

            await asyncio.sleep(3)

            interaction = await client.aio.interactions.get(interaction.id)

        return interaction.output_text

#
# test = VideoProcess(url="https://youtu.be/23O3S4K1mGY?si=RSxdOMmecSkoA-y-")
# test.processVideo()