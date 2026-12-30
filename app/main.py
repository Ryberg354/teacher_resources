import jwt
from datetime import datetime, timedelta, timezone
from flask import Blueprint, jsonify, request, current_app, g
from .models import User
from .extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

main_bp = Blueprint("main", __name__, url_prefix="/main")

def jwt_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization")

        if auth_header is None:
            return jsonify({"error": "Missing Authorization header"}), 401

        parts = auth_header.split()
        if len(parts) != 2:
            return jsonify({"error": "Missing or malformed token"}), 401

        if parts[0] != "Bearer":
            return jsonify({"error": "Invalid auth scheme"}), 401

        token = parts[1]
        secret = current_app.config["JWT_SECRET_KEY"]

        try:
            payload = jwt.decode(token, secret, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "invalid token"}), 401
        except Exception:
            return jsonify({"error": "invalid token"}), 401

        g.current_user_id = int(payload["sub"])

        return fn(*args, **kwargs)
    return wrapper

@main_bp.route("/hello", methods=["GET"])
def hello():
    return jsonify("Hello!")

@main_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

@main_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    # Check malformed/missing JSON
    if data is None:
        return jsonify({"error": "Invalid JSON body."}), 400

    # Extract fields
    email = data.get("email")
    password = data.get("password")

    # Required fields
    if email is None or password is None:
        return jsonify({"error": "email and password are required."}), 400

    # Type checks
    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({"error": "email and password must be strings."}), 400

    # Strip whitespace and empty check
    email = email.strip()
    password = password.strip()
    if not email or not password:
        return jsonify({"error": "email and password cannot be empty."}), 400

    # Password length
    if len(password) < 8:
        return jsonify({"error": "password must be at least 8 characters long."}), 400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user is not None:
        return jsonify({"error": "Email already registered."}), 409


    password_hash = generate_password_hash(password)

    user = User(email=email, password_hash=password_hash)

    db.session.add(user)
    db.session.commit()

    # Temporary success
    return jsonify({"id": user.id, "email": user.email}), 201

@main_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Invalid JSON body."}), 400

    # Extract fields
    email = data.get("email")
    password = data.get("password")

    if email is None or password is None:
        return jsonify({"error": "email and password are required."}), 400

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({"error": "email and password must be strings."}), 400

    # Strip whitespace and empty check
    email = email.strip()
    password = password.strip()

    if not email or not password:
        return jsonify({"error": "email and password cannot be empty."}), 400

    user = User.query.filter_by(email=email).first()

    if user is None:
    # no user with that email
        return jsonify({"error": "Invalid email or password."}), 401

    if not check_password_hash(user.password_hash, password):
    # password does not match
        return jsonify({"error": "Invalid email or password."}), 401
    
   
    now_utc = datetime.now(timezone.utc)
    lifetime_seconds = current_app.config["JWT_ACCESS_TOKEN_LIFETIME_SECONDS"]
    exp = now_utc + timedelta(seconds=lifetime_seconds)

    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": exp
    }

    secret = current_app.config["JWT_SECRET_KEY"]
    token = jwt.encode(payload, secret, algorithm="HS256")

    return jsonify({"token": token}), 200

@main_bp.route("/me", methods=["GET"])
@jwt_required
def get_me():
    
    user_id = g.current_user_id

    user = User.query.get(user_id)

    if user is None:
        return jsonify({"error": "user missing"}), 404
    else: 
        return jsonify({"id": user.id, "email": user.email}), 200
    
@main_bp.route("/me", methods=["PATCH"])
@jwt_required
def update_me():
    # Find the current user from the token
    user = User.query.get(g.current_user_id)
    if user is None:
        return jsonify({"error": "user missing"}), 404

    # Read JSON body
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "invalid JSON body"}), 400

    # Get the new email from the body
    email = data.get("email")

    # If client didn’t send email at all, just return current profile
    if email is None:
        return jsonify({"id": user.id, "email": user.email}), 200

    # Validate email
    if not isinstance(email, str):
        return jsonify({"error": "email must be a string"}), 400

    email = email.strip()
    if not email:
        return jsonify({"error": "email cannot be empty"}), 400

    # Apply change and save
    user.email = email
    db.session.commit()

    # Return updated public profile
    return jsonify({"id": user.id, "email": user.email}), 200

@main_bp.route("/admin-test", methods=["GET"])
@jwt_required
def admin_check():
    user = User.query.get(g.current_user_id)

    if user.role != "admin":
        return jsonify({"error": "user not admin"}), 403

    else:
        return jsonify({"message": "admin: access granted"}), 200