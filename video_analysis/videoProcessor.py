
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
from datetime import timedelta

load_dotenv()

class VideoProcess:
    def __init__(self, url:str):
        self.url = url

    async def processVideo(self):

        client = genai.Client(api_key = os.getenv("GEMINI"))

        interaction = client.interactions.create(

            model='gemini-3.8-flash',
            input=[
                {"type": "text", "text": "Please summarize the video in 3 sentences."},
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

            time.sleep(3)

            interaction = client.interactions.get(interaction.id)

        print(interaction.output_text)


test = VideoProcess(url="https://youtu.be/23O3S4K1mGY?si=RSxdOMmecSkoA-y-")
test.processVideo()