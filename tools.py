from datetime import datetime
import requests

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H-%M-%S")

def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    return response.text

def get_my_city():
    return "Prayagraj"

TOOLS = [
    {
            "type": "function",
            "function": {
                "name": "get_my_city",
                "description": "Return the city when asked for 'where I live', 'my current location' ",
                "parameters": {
                    "type": "object",
                    "properties": {},
                },
            },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time in the format YYYY-MM-DD HH-MM-SS",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
    {
        "type":"function",
        "function":{
            "name":"get_city_weather",
            "description":"Returns the current weather for the given city.",
            "parameters":{
                "type":"object",
                "properties":{
                    "city":{
                        "type":"string",
                        "description":"City to get the weather for."
                    }
                }
            }
        }
    }
]

FUNCTION_NAME_TO_FUNCTION_MAPPING = {
    "get_current_time" : get_current_time,
    "get_city_weather":get_city_weather,
    "get_my_city":get_my_city
}