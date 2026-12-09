from openai import OpenAI
from dotenv import load_dotenv
import os
import json
from tools import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAPPING

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"), #ollama serve
    api_key=os.getenv("API_KEY")
)
messages = []
messages.append({
    "role":"system",
    "content":"Act as a humble agent and response within 20 words."

})

while True:
    user_input = input("\nAnand : ")
    if user_input.lower() in ["exit", "quit"]:
        break
    
    messages.append(
            {
                        "role":"user",
                        "content":user_input
            }
    )

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages,
        tools=TOOLS,
        
    )

    msg = response.choices[0].message

    if msg.tool_calls:
        messages.append(msg)
        for tool in msg.tool_calls:
            func_name = tool.function.name
            func_args = json.loads(tool.function.arguments or "{}")
            fn = FUNCTION_NAME_TO_FUNCTION_MAPPING[func_name]
            result = fn(**func_args) #dict converted into arguments
            messages.append({
                "role":"tool",
                "tool_id":tool.id,
                "content":str(result)
            })
        #second call to LLM API
        response = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                
        )
        msg = response.choices[0].message



    messages.append({
        "role":"assistant",
        "content":msg.content
    })
    print("Assistant : " + msg.content)

# print(response)