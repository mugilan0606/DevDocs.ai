import jwt
from flask import request, jsonify
from functools import wraps
from .config import Config
from .database import fetch_user_data  # Import DB function

def token_required(f):
    """Decorator to check for a valid JWT token in request headers."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        if 'Authorization' in request.headers:
            try:
                token = request.headers['Authorization'].split(" ")[1]  # "Bearer <token>"
            except IndexError:
                return jsonify({"error": "Invalid token format"}), 401

        if not token:
            return jsonify({"error": "Token is missing!"}), 401

        try:
            decoded_data = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])
            current_user = decoded_data['username']
            if not current_user:
                return jsonify({"error": "User not found"}), 404

        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired!"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token!"}), 401

        return f(current_user, *args, **kwargs)  # Pass user data to route

    return decorated
