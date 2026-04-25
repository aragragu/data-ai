"""
Main entry point for the chatbot.

The dashboard calls handle_user_input() every time the user sends a message.
This function ties everything together:
1. Sends the user's message to the chat UI so they can see it
2. Passes the message to the Orchestrator Agent to decide what to do
3. Streams the response back to the chat UI
"""

from orchestrator import orchestrate
from chat_utils import (
    generate_interaction_id,
    get_chat_history,
    send_user_message,
    stream_assistant_response,
)

# The current user — hardcoded since the app has no authentication system.
# alice has read and write permissions inserted in sql/09_user_space_permissions.sql
CURRENT_USER = "user:alice"


def handle_user_input(user_input: str) -> None:
    """
    Processes a message from the user and sends a response back to the chat UI.

    Args:
        user_input: The message the user typed in the chat.
    """

    # Generate a unique ID to link the user message with its response in the UI
    interaction_id = generate_interaction_id()

    # Get the conversation history (stored in memory, not in the database)
    # This could be used in the future to give the LLM context of previous messages
    history = get_chat_history()

    # Display the user's message in the chat
    send_user_message(user_input, interaction_id)

    # Send the message to the Orchestrator Agent and get a response
    result = orchestrate(user_input, CURRENT_USER)

    # Stream the response back to the chat UI character by character (typing effect)
    stream_assistant_response(result, interaction_id, chunk_size=3, delay=0.15)
