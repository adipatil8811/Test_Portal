import hmac
from functools import wraps

from flask import current_app, flash, redirect, request, session, url_for


def login_required(f):
    """Require an authenticated teacher/admin session for sensitive routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please sign in to access the Teacher Portal.", "warning")
            return redirect(url_for("auth.login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def is_admin_authenticated():
    """Return whether the current session belongs to an authenticated admin."""
    return session.get("admin_logged_in") is True


def login_admin(username="admin"):
    """Set session variables after successful admin authentication."""
    session.clear()
    session["admin_logged_in"] = True
    session["admin_username"] = username
    session.permanent = True


def logout_admin():
    """Clear the authenticated admin session."""
    session.clear()


def verify_admin_password(password):
    """
    Verify the configured admin password or a stored AdminUser password hash.

    There are deliberately no built-in fallback passwords. Configure
    ADMIN_PASSWORD or create an AdminUser with a securely hashed password.
    """
    if not password:
        return False

    candidate = str(password).strip()
    configured_password = str(
        current_app.config.get("ADMIN_PASSWORD") or ""
    ).strip()

    if configured_password and hmac.compare_digest(candidate, configured_password):
        return True

    try:
        from models.admin import AdminUser

        username = current_app.config.get("ADMIN_USERNAME", "admin")
        admin = AdminUser.query.filter_by(username=username).first()
        return bool(admin and admin.check_password(candidate))
    except Exception:
        # Database authentication is unavailable or no admin record exists.
        return False
