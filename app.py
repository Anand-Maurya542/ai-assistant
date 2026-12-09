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

#Safety Limit : the max no of model rounds for one user question
MAX_STEPS = 5

#chat loop starts here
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

        messages.append(msg)
        for tool in msg.tool_calls:
            func_name = tool.function.name
            func_args = {}
            try:
                func_args = json.loads(tool.function.arguments or "{}")
                fn = FUNCTION_NAME_TO_FUNCTION_MAPPING[func_name]
                result = fn(**func_args) #dict converted into arguments
            except Exception as e:
                result = f"Error while running {func_name} : {e}"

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
        print("Assistant : " + fallback)
        continue



    messages.append({
        "role":"assistant",
        "content":msg.content
    })
    print("Assistant : " + msg.content)

# print(response)