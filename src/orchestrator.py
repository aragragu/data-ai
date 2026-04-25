from openai import OpenAI
import os
import json
from elements_agent import search_elements, create_element, update_element

# Initialize the OpenRouter client
# OpenRouter gives us access to many free AI models using the same OpenAI-compatible API
client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


def orchestrate(user_message: str, user_uri: str) -> str:
    """
    The Orchestrator Agent — the "manager" of the system.

    Receives the user's message, sends it to an LLM to decide what action to take,
    then calls the appropriate function in the Elements Agent.

    Args:
        user_message: The raw message typed by the user in the chat.
        user_uri: The ID of the current user (passed to elements agent for permission checks).

    Returns:
        A string response to display back to the user in the chat.
    """

    # Build the prompt that tells the LLM what to do
    # We ask it to return a JSON object so we can easily parse the action and parameters
    # The {{ and }} are escaped curly braces — in Python f-strings, {{ means a literal {
    prompt = f"""
    You are an assistant that manages ideas. Analyse the user message and return a JSON object.

    Rules:
    - If the user wants to search: return {{"action": "search", "message": "<the search keyword>"}}
    - If the user wants to create: return {{"action": "create", "message": "<the title of the new idea>"}}
    - If the user wants to update: return {{"action": "update", "old_idea": "<current title>", "new_idea": "<new title>"}}

    Return ONLY the JSON object, nothing else. No explanation, no markdown, no code blocks.

    User message: {user_message}
    """

    # Send the prompt to the LLM and get a response
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[{"role": "user", "content": prompt}]
    )

    # Extract the text content from the response
    content = response.choices[0].message.content

    # Sometimes free models return an empty response — handle that gracefully
    if not content:
        return "I could not understand your request"

    # Parse the JSON string into a Python dictionary
    result = json.loads(content)

    # Route to the correct Elements Agent function based on the action the LLM chose
    if result:
        if result["action"] == "search":
            search_result = search_elements(result["message"], user_uri)
            if not search_result:
                return "No elements found"
            # Format the list of elements as a readable string for the chat
            response_text = ""
            for item in search_result:
                response_text += f"- {item['title']}\n"
            return response_text

        elif result["action"] == "create":
            return create_element(result["message"], user_uri)

        elif result["action"] == "update":
            return update_element(result["old_idea"], result["new_idea"], user_uri)

    return "I could not understand your request"
