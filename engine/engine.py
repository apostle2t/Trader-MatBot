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

"""
We define the start of the workflow. We want to be able to process the inputs (to only accept Youtube URL)

1. I should ask myself is there an in built function which allows us to validate the input. 
2. If it is not available, perhaps we can use pydantic or maybe we write the logic ourselves. 

I think we can define the pydantic base class and then make the InputProcess class Inherits it. 
No need for Inheritance. The StartEvent comes with Pydantic already incorporated in it.

- We may want to build our own custom youtube link verifier.
1. We first define a dict which holds the youtube url
2. When the user inputs the link, we want to check if the link host is in the dict.
"""

# Input validator
r8_url: TypeAlias = Annotated[AnyUrl, AfterValidator(checkUrl)]

class InputProcess(StartEvent):
    url :  r8_url

class CarryLink(Event):
    link : AnyUrl


class MainFlow(Workflow):
    @step
    async def startFlow(self, ev: InputProcess) -> CarryLink:
        return CarryLink(link=ev.url)

    @step
    async def videoProcess(self, ev: CarryLink) -> StopEvent:
        return StopEvent(result = ev.link)










async def run():
    w = MainFlow()
    res = await w.run(url="https://youtu.be/vghv2DLGvVg")
    print(res)

asyncio.run(run())
