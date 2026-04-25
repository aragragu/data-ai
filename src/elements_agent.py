import uuid
import time
from db import run_query


def search_elements(keyword: str, user_uri: str) -> list:
    """
    Searches for elements (ideas) by keyword.
    Only returns elements in spaces the user has permission to access.

    Args:
        keyword: The word or phrase to search for in the element title.
        user_uri: The ID of the user making the request (used for permission check).

    Returns:
        A list of matching elements as dictionaries, or an empty list if none found.
    """

    # DISTINCT prevents duplicate results when a user has multiple permissions in the same space
    # We JOIN with user_space_permissions to make sure the user can only see
    # elements in spaces they have access to
    query = """
    SELECT DISTINCT elements.*
    FROM elements
    JOIN user_space_permissions ON elements.space_uri = user_space_permissions.space_uri
    WHERE user_space_permissions.user_uri = %s AND title LIKE %s
    """

    # The %{keyword}% means "contains keyword anywhere in the title"
    return run_query(query, [user_uri, f"%{keyword}%"])


def create_element(message: str, user_uri: str) -> str:
    """
    Creates a new element (idea) in the database.
    Automatically finds a space and type the user has write access to.

    Args:
        message: The title of the new element to create.
        user_uri: The ID of the user making the request (used for permission check).

    Returns:
        A success message, or an error message if the user lacks permission.
    """

    # Step 1: Find a space where the user has write permission
    query = """
    SELECT space_uri FROM user_space_permissions
    WHERE user_uri = %s AND verb_uri = 'verb:write'
    LIMIT 1
    """

    permission_result = run_query(query, [user_uri])
    if not permission_result:
        return "You don't have permission to create elements"

    # Step 2: Find a type that exists in that space (required to create an element)
    type_result = run_query("""
    SELECT uri FROM types WHERE space_uri = %s LIMIT 1""", [permission_result[0]["space_uri"]])

    if not type_result:
        return "No types available in this space"

    # Step 3: Insert the new element with a generated URI and current timestamp
    run_query("""
    INSERT INTO elements (uri, title, type_uri, space_uri, creation_date, author)
    VALUES (%s, %s, %s, %s, %s, %s)""", [
        f"element:{uuid.uuid4()}",       # Generate a unique ID
        message,                          # The title provided by the user
        type_result[0]["uri"],            # The type we found in step 2
        permission_result[0]["space_uri"], # The space we found in step 1
        int(time.time() * 1000),          # Current time as Unix timestamp in milliseconds
        user_uri                           # The user who is creating this element
    ])

    return "Element created successfully"


def update_element(old_title: str, new_title: str, user_uri: str) -> str:
    """
    Updates the title of an existing element.
    Only allowed if the user has write permission in the element's space.

    Args:
        old_title: The current title of the element to update.
        new_title: The new title to set.
        user_uri: The ID of the user making the request (used for permission check).

    Returns:
        A success message, or an error message if the element is not found or user lacks permission.
    """

    # Find the element by its current title AND check the user has write permission
    # in the space that element belongs to
    search_result = run_query("""
    SELECT elements.* FROM elements
    JOIN user_space_permissions ON elements.space_uri = user_space_permissions.space_uri
    WHERE elements.title = %s
    AND user_space_permissions.user_uri = %s
    AND user_space_permissions.verb_uri = 'verb:write'""", [old_title, user_uri])

    if not search_result:
        return "Element not found or you don't have permission to update it"

    # Update the title using the element's URI (unique ID) to be precise
    run_query("""UPDATE elements SET title = %s WHERE uri = %s""", [new_title, search_result[0]["uri"]])

    return "Element updated successfully"
