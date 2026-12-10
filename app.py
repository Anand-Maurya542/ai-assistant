#standard library
import os
import json
from types import SimpleNamespace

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

def stream_chat(history):
    stream = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=history,
            tools=TOOLS,
            stream=True
            
        )
    full_response = ""
    calls = {}
    label_printed = False

    #straming started
    try:
        for chunk in stream:
            if not chunk.choices:
                    continue
            
            delta = chunk.choices[0].delta

            #do we have content from LLM
            if delta.content:
                if not label_printed:
                    print("🤖 Assistant : " , end="", flush=True)
                    label_printed=True
                print(delta.content, end="", flush=True)
                full_response += delta.content

            #tool calls
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(id = None, function = SimpleNamespace(name="", arguments=""))
                )
                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments
    except KeyboardInterrupt:
        print("\n Stopped by you.")
        calls={}

    if label_printed:
        print() #new line after assistant response
    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])

    return full_response, calls_list


def build_tool_calls_payload(tool_calls):
    """Converts our tool calls into dict format
    that the API expects inside an assistant message."""
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id":tool_call.id,
            "type":"function",
            "function":{
                "name":tool_call.function.name,
                "arguments":tool_call.function.arguments
            }

        }
        payload.append(tool_call_dict)
    return payload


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
        full_response, tool_calls = stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step : {step+1} : Model requested {len(tool_calls)} tool calls")

        messages.append({
            "role":"assistant",
            "content":full_response,
            "tool_calls":build_tool_calls_payload(tool_calls)        
        })

        for tool in tool_calls:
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
        "content":full_response
    })

# print(response)