#standard library
import os
import json

#third-party library
from openai import OpenAI
from dotenv import load_dotenv

#local-moduels
from tools import TOOLS, run_tool
from utilities.utility import log

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"), #ollama serve
    api_key=os.getenv("API_KEY")
)

stream = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {
                    "role":"user",
                    "content":"Explain what an API is in 100 words."
                }
            ],
            stream=True
            
)

for chunk in stream:
    piece = chunk.choices[0].delta.content
    if piece:
        print(piece, end="", flush=True)