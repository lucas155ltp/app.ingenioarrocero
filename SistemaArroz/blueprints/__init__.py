from functools import wraps
from flask import g, redirect, url_for, request

def login_required(f):
    """
    Decorador que redirige a la página de login si el usuario no ha iniciado sesión.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if g.user is None:
            # Redirige a la página de login, guardando la URL a la que se intentaba acceder.
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function
