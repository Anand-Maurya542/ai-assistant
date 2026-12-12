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
from memory import list_chats, load_chat, save_chat


load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"), #ollama serve
    api_key=os.getenv("API_KEY")
)

SYSTEM_PROMPT = {
    "role":"system",
    "content":("You are a helpful, humble assistant for Zorvex Technologies employees. "
        "Answer general questions (programming, science, advice) from your own knowledge. "
        "Use get_current_time, get_city_weather and get_user_city only for the current time, the weather, or the user's city. "
        "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
        "you MUST first call search_knowledge_base. "
        "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
        "After the answer, cite the source like (leave_policy.txt #3). "
        "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
        "Keep answers under 100 words."
               )

}

messages = [SYSTEM_PROMPT]
chat_file_path = None  # Path to the current chat file, None means a new chat

#Safety Limit : the max no of model rounds for one user question
MAX_STEPS = 5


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


#Before starting the chat, offer the user to resume the last chat
existing_chats = list_chats()
if existing_chats:
    last_chat = existing_chats[0]
    answer = input(f"Do you want to resume the last chat from {last_chat['updated']}? (y/n) : ")
    if answer.lower() == "y":
        data = load_chat(last_chat["path"])
        if data is not None:
            messages = [SYSTEM_PROMPT] + data["messages"]
            chat_file_path = last_chat["path"]
            print(f"Resumed chat titled: {last_chat['title']} with {len(data['messages'])} messages.")


def show_chats(chats):
    print("\nSaved Chats:")
    for i, chat in enumerate(chats, start=1):
        print(f"{i}. {chat['title']} (Last updated: {chat['updated']}, Messages: {chat['count']})")
    

#chat loop starts here
while True:
    user_input = input("\n👦🏻 Anand : ")
    if user_input.lower() in ["exit", "quit"]:
        break

    #now user can also give commands like, /new, /chats, /resume
    command = user_input.strip().lower()
    if command == "/new":
        messages = [SYSTEM_PROMPT]
        chat_file_path = None  # Reset the chat file path for a new chat
        print("Started a new chat. The old one is still saved")
        continue
    elif command == "/chats":
        existing_chats = list_chats()
        if not existing_chats:
            print("No saved chats found.")
            continue
        show_chats(existing_chats)
        continue
    elif command == "/resume":
        chats = list_chats()
        if not chats:
            print("No saved chats found.")
            continue
        show_chats(chats)
        choice = input("Enter the chat number to resume (Press enter to cancel): ")
        choice = choice.strip()

        if not choice:
            print("Resume cancelled.")
            continue

        if not choice.isdigit() or not (1 <= int(choice) <= len(chats)):
            print("Invalid choice. Please enter a valid chat number.")
            continue
        picked_chat = chats[int(choice) - 1]
        data = load_chat(picked_chat["path"])
        if data is not None:
            print("Chat could not be loaded.")
            continue
        messages = [SYSTEM_PROMPT] + data["messages"]
        chat_file_path = picked_chat["path"]
        print(f"Resumed chat titled: {picked_chat['title']} with {len(data['messages'])} messages.")
        continue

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
        chat_file_path = save_chat(chat_file_path, messages[1:]) #save chat except system prompt
        continue

    messages.append({
        "role":"assistant",
        "content":full_response
    })

    chat_file_path = save_chat(chat_file_path, messages[1:])

# print(response)