from google import genai
import os
import json
from elements_agent import search_elements, create_element, update_element



client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def orchestrate(message: str, user_uri: str) -> str:
	
