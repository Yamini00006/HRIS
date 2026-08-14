import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import current_app, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

from ..models import User


def hash_password(password):
    return generate_password_hash(password)


def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)


def make_token(user):
    """
    Create a JWT token for the authenticated user.

    The JWT 'sub' claim is stored as a string because
    PyJWT expects the subject claim to be a string.
    """
    now = datetime.now(timezone.utc)

    payload = {
        'sub': str(user.id),
        'role': user.role,
        'exp': now + timedelta(
            hours=current_app.config['JWT_EXPIRY_HOURS']
        )
    }

    return jwt.encode(
        payload,
        current_app.config['JWT_SECRET'],
        algorithm='HS256'
    )


def current_user():
    """
    Read and validate the JWT from the Authorization header.

    Expected format:
    Authorization: Bearer <JWT>
    """

    header = request.headers.get('Authorization', '')

    if not header.startswith('Bearer '):
        return None

    token = header.split(' ', 1)[1].strip()

    if not token:
        return None

    try:
        payload = jwt.decode(
            token,
            current_app.config['JWT_SECRET'],
            algorithms=['HS256']
        )

        user_id = int(payload['sub'])
        user = User.query.get(user_id)

        return user

    except jwt.ExpiredSignatureError:
        return None

    except jwt.InvalidTokenError:
        return None

    except (KeyError, TypeError, ValueError):
        return None


def login_required(fn):
    """
    Require a valid authenticated user.

    The authenticated User object is passed
    as the first argument to the protected route.
    """

    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = current_user()

        if not user:
            return jsonify({
                'error': 'Authentication required'
            }), 401

        if not user.is_active:
            return jsonify({
                'error': 'User account is inactive'
            }), 403

        return fn(user, *args, **kwargs)

    return wrapper


def roles_required(*roles):
    """
    Restrict a route to specific roles.

    Example:
        @login_required
        @roles_required('HR')
    """

    def decorator(fn):

        @wraps(fn)
        def wrapper(user, *args, **kwargs):

            if user.role not in roles:
                return jsonify({
                    'error': 'You do not have permission to perform this action'
                }), 403

            return fn(user, *args, **kwargs)

        return wrapper

    return decorator