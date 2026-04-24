


from db import run_query

def search_elements(keyword: str, user_uri: str) -> str:
	query = """
	SELECT elements.*
	FROM elements
	JOIN user_space_permissions ON elements.space_uri = user_space_permissions.space_uri
	WHERE user_space_permissions.user_uri = %s AND title LIKE %s
	"""

	return run_query(query, [user_uri, f"%{keyword}%"])



def create_element(message: str, user_uri: str) -> None | str:
	query = """
	SELECT space_uri FROM user_space_permissions
	WHERE user_uri = %s AND verb_uri = 'verb:write'
	LIMIT 1
	"""

	permission_Result = run_query(query, [user_uri])
	if not permission_Result:
		return "You don't have permission to create elements"
	else :
		type_Result = run_query("""
		SELECT uri FROM types WHERE space_uri = %s LIMIT 1""", [permission_Result[0]["space_uri"]])
		if not type_Result:
			return "No types available in this space"
		run_query("""
		INSERT INTO elements (title, type_uri, space_uri, author)
		VALUES (%s, %s, %s, %s)""", [message, type_Result[0]["uri"], permission_Result[0]["space_uri"], user_uri])
	return "Element created successfully"



def update_element(old_title: str, new_title: str, user_uri) -> str:
	search_Result = run_query("""
	SELECT elements.* FROM elements
	JOIN user_space_permissions ON elements.space_uri = user_space_permissions.space_uri
	WHERE elements.title = %s
	AND user_space_permissions.user_uri = %s
	AND user_space_permissions.verb_uri = 'verb:write'""", [old_title, user_uri])

	if not search_Result:
		return "Element not found or no permission"
	else :
		run_query("""UPDATE elements SET title = %s WHERE uri = %s""", [new_title, search_Result[0]["uri"]])
	return "Element updated successfully"

