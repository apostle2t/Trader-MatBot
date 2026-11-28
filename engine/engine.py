from workflows import Workflow, step
from pydantic import AnyUrl, AfterValidator
from typing import Annotated, TypeAlias
from inputValidator import checkUrl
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


class MainFlow(Workflow):
    @step
    async def startFlow(self, ev: InputProcess) -> CarryLink:
        return CarryLink(link=ev.url)

    @step
    async def videoProcess(self, ev: CarryLink) -> StopEvent:
        # We want to call the Gemini model to handle the extraction of the info from the link
        return StopEvent(result = ev.link)




async def run():
    w = MainFlow()
    res = await w.run(url="https://youtu.be/vghv2DLGvVg")
    print(res)

asyncio.run(run())
