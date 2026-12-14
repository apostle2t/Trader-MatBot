from workflows import Workflow, step
from pydantic import AnyUrl, AfterValidator
from typing import Annotated, TypeAlias
from inputValidator import checkUrl
from video_analysis.video_processor import VideoProcess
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

        return VideoData(data = res)

    # Extract the fields based on the rules
    @step
    async def extractRules(self):
        pass



async def run():

    w = MainFlow()

    res = await w.run(url="https://youtu.be/zhWDdy_5v2w?si=i0BUHLm92DFPuSaF")

    print(res)

asyncio.run(run())
