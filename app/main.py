import jwt
from datetime import datetime, timedelta, timezone
from flask import Blueprint, jsonify, request, current_app
from .models import User
from .extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

main_bp = Blueprint("main", __name__, url_prefix="/main")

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