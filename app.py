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
messages = []
messages.append({
    "role":"system",
    "content":("You are a humble and helpful assistant."
                "Answer general question (programming, science, advice) from your own knowledge."
                "Use a tool only when necessarily required."
                "Keep answers within 100 words."
               )

})

#Safety Limit : the max no of model rounds for one user question
MAX_STEPS = 5

#chat loop starts here
while True:
    user_input = input("\n👦🏻 Anand : ")
    if user_input.lower() in ["exit", "quit"]:
        break
    
    messages.append(
            {
                        "role":"user",
                        "content":user_input
            }
    )

    #chained tool calling
    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=TOOLS,
            
        )

        msg = response.choices[0].message

        if not msg.tool_calls:
            break

        log(f"Step : {step+1} : Model requested {len(msg.tool_calls)} tool calls")
        
        messages.append(msg)
        for tool in msg.tool_calls:
            result = run_tool(tool)

            messages.append({
                "role":"tool",
                "tool_id":tool.id,
                "content":str(result)
            })
    else:
        #Ran out of steps, the model never gave final answer.
        fallback = "Sorry, I cannot finish this within the given limit."
        messages.append({
            "role":"assistant",
            "content":fallback
            }
        )
        print("🤖 Assistant : " + fallback)
        continue



    messages.append({
        "role":"assistant",
        "content":msg.content
    })
    print("🤖 Assistant : " + (msg.content or ""))

# print(response)