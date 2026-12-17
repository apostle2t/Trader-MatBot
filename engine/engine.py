from workflows import Workflow, step
from pydantic import AnyUrl, AfterValidator
from typing import Annotated, TypeAlias
from inputValidator import checkUrl
from video_analysis.videoProcessor import VideoProcess
from rule.ruleEngine import returnRules
from workflows.events import (
    Event,
    StartEvent,
    StopEvent,
)
import asyncio

# The whole program will be fitted in this function
# we will probably also run the rule verification in this fill


# Input validator
r8_url: TypeAlias = Annotated[AnyUrl, AfterValidator(checkUrl)]

# Custom Input Validator
class InputProcess(StartEvent):

    url :  r8_url

# Passes the link to the Video Processor Step
class CarryLink(Event):

    link : AnyUrl

# We define an even which will help us move data from the video process to the rule extraction step
class VideoData(Event):

    data : str

class MainFlow(Workflow):

    # We extract the link and validate it
    @step
    async def startFlow(self, ev: InputProcess) -> CarryLink:

        return CarryLink(link=ev.url)

    # Pass the validated link to the video processing step
    @step
    async def videoProcess(self, ev: CarryLink) -> VideoData:

        res = VideoProcess(url=str(ev.link))

        res = await res.processVideo()
        #print(res)
        return VideoData(data = str(res))

    # Extract the fields based on the rules
    @step
    async def extractRules(self, ev: VideoData) -> StopEvent:

        data = str(ev.data)

        extracted_rules = await returnRules(data)

        print(extracted_rules.model_dump_json(indent = 2))

        return StopEvent(result = f"The returned rules are:\n{extracted_rules}")




async def run():

    w = MainFlow(timeout = 600)

    res = await w.run(url="https://youtu.be/OW_4IeQmuqU?si=LgHLWJXAhaliuZM9")

    print(res)

asyncio.run(run())
