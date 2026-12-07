from flask import request

def check_basic_auth(username: str, password: str, exempt_routes: list[str] = []):
    """Basic auth implementation"""

    if request.path in exempt_routes:
        return True

    auth = request.authorization
    if not auth:
        return False

    return auth.username == username and auth.password == password

