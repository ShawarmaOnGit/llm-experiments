from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

SETTINGS = {
    "gpt-4o-mini": {"temperature": 0, "max_tokens": 50},
    "gpt-6-luna":  {"temperature": 0, "reasoning_effort": "none", "max_completion_tokens": 50},
}