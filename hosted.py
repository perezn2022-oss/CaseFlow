import os
import hmac
from flask import request, Response
from run import app

password = os.environ.get("DEMO_PASSWORD")

if not password:
    raise RuntimeError("DEMO_PASSWORD must be configured.")

@app.before_request
def protect_demo():
    auth = request.authorization
    if auth and auth.type == "basic":
        valid_user = hmac.compare_digest(
            (auth.username or "").encode(), b"caseflow"
        )
        valid_password = hmac.compare_digest(
            (auth.password or "").encode(), password.encode()
        )
        if valid_user and valid_password:
            return None

    return Response(
        "CaseFlow educational demo. Authentication required.",
        401,
        {"WWW-Authenticate": 'Basic realm="CaseFlow Demo"'}
    )
