from rule.rule import *
from rule.rulePrompt import *
from llama_index.llms.openrouter import OpenRouter
import os
from dotenv import load_dotenv

load_dotenv()

# We have to define an llm which will handle the extraction
llm = OpenRouter(

    model="deepseek/deepseek-v4.1-flash",

    api_key=os.getenv("OPENROUTER_API_KEY"),

    max_tokens=16000,

    context_window=64000,

    additional_kwargs={"extra_body": {"reasoning": {"enabled": False}}}

)


async def returnRules(text : str):

    rules = await llm.astructured_predict(

        StrategyRules, EXTRACTION_PROMPT, video_description=text

    )

    return rules

