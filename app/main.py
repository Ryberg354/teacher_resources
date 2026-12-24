from flask import Blueprint, jsonify

main_bp = Blueprint("main", __name__, url_prefix="/main")

@main_bp.route("/hello", methods=["GET"])
def hello():
    return jsonify("Hello!")

@main_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200