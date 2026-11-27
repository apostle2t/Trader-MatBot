from workflows import Workflow, step
from pydantic import BaseModel, AnyUrl, AfterValidator
from typing import Annotated, TypeAlias
from workflows.events import (
    Event,
    StartEvent,
    StopEvent,
)
import asyncio



# The whole program will be fitted in this function
# we will probably also run the rule verification in this file



"""
We define the start of the workflow. We want to be able to process the inputs (to only accept Youtube URL)

1. I should ask myself is there an in built function which allows us to validate the input. 
2. If it is not available, perhaps we can use pydantic or maybe we write the logic ourselves. 

I think we can define the pydantic base class and then make the InputProcess class Inherits it. 
No need for Inheritance. The StartEvent comes with Pydantic already incorporated in it.

- We may want to build our own custom youtube link verifier.
1. We first define a string which holds the youtube url
2. We the user inputs the link, we want to check if the store link forms a sequence with the inputed the link
"""


allowed_url = { "youtube.com","www.youtube.com","m.youtube.com","music.youtube.com","youtu.be","youtube-nocookie.com",
    "www.youtube-nocookie.com",
}
def checkUrl(url: AnyUrl):
    if url.host in allowed_url:
        return url
    raise ValueError("The URL is not a valid youtube url")

r8_url: TypeAlias = Annotated[AnyUrl, AfterValidator(checkUrl)]

class InputProcess(StartEvent):
    url :  r8_url

class InputStartFlow(Workflow):
    @step
    async def startFlow(self, ev: InputProcess) -> StopEvent:
        return StopEvent(result = f"The url is {ev.url}")


async def run():
    w = InputStartFlow()
    res = await w.run(url="https://youtu.be/vghv2DLGvVg")
    print(res)

asyncio.run(run())
