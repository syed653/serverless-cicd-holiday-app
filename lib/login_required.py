from functools import wraps
from flask import redirect, session, url_for

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("get_login_form"))
        return view(*args, **kwargs)
    return wrapped
