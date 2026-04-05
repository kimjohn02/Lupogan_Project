import bcrypt
from models.user import User
from database.db import get_session

_current_user = None


def login(username: str, password: str):
    """Returns the User object on success, None on failure."""
    global _current_user
    session = get_session()
    try:
        user = session.query(User).filter_by(username=username, is_active=True).first()
        if user and bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            session.expunge(user)
            _current_user = user
            return user
        return None
    finally:
        session.close()


def logout():
    global _current_user
    _current_user = None


def get_current_user():
    return _current_user


def get_all_users():
    session = get_session()
    try:
        users = session.query(User).filter_by(is_active=True).all()
        session.expunge_all()
        return users
    finally:
        session.close()


def create_user(username, password, full_name, role="cashier"):
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    session = get_session()
    try:
        user = User(username=username, password_hash=hashed,
                    full_name=full_name, role=role)
        session.add(user)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def delete_user(user_id):
    session = get_session()
    try:
        user = session.query(User).get(user_id)
        if user:
            user.is_active = False
            user.username = f"{user.username}_deleted_{user.id}"
            session.commit()
    finally:
        session.close()


def reset_password(user_id, new_password):
    hashed = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
    session = get_session()
    try:
        user = session.query(User).get(user_id)
        if user:
            user.password_hash = hashed
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def validate_password(password):
    """Returns (ok: bool, message: str). Enforces password rules."""
    if not password:
        return False, "Password cannot be empty."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    return True, ""


def can_delete_user(current_user_id, target_user_id):
    """Returns (ok: bool, message: str). Prevents self-deletion."""
    if current_user_id == target_user_id:
        return False, "You cannot delete your own account."
    return True, ""
