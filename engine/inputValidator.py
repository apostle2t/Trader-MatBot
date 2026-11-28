
from pydantic import BaseModel, AnyUrl, AfterValidator
from typing import Annotated, TypeAlias


allowed_url = { "youtube.com","www.youtube.com","m.youtube.com","music.youtube.com","youtu.be","youtube-nocookie.com",
    "www.youtube-nocookie.com",
}

def checkUrl(url: AnyUrl):
    if url.host in allowed_url:
        return url
    raise ValueError("The URL is not a valid youtube url")

r8_url: TypeAlias = Annotated[AnyUrl, AfterValidator(checkUrl)]