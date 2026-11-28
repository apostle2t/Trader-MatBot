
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

load_dotenv()

class VideoProcess:
    def __init__(self, url:str):
        self.url = url

    def processVideo(self):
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
        while interaction.status == "in_progress":
            print("Processing...")
            time.sleep(3)
            interaction = client.interactions.get(interaction.id)

        print(interaction.output_text)


test = VideoProcess(url="https://youtu.be/23O3S4K1mGY?si=RSxdOMmecSkoA-y-")
test.processVideo()