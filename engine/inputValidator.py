
from pydantic import BaseModel, AnyUrl, AfterValidator
from typing import Annotated, TypeAlias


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

allowed_url = { "youtube.com","www.youtube.com","m.youtube.com","music.youtube.com","youtu.be","youtube-nocookie.com",
    "www.youtube-nocookie.com",
}

def checkUrl(url: AnyUrl):
    if url.host in allowed_url:
        return url
    raise ValueError("The URL is not a valid youtube url")

# r8_url: TypeAlias = Annotated[AnyUrl, AfterValidator(checkUrl)]