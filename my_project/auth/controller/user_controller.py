from flask import Blueprint, jsonify, request
from my_project.auth.service.user_service import (
    list_users,
    get_user,
    create_user,
    update_user,
    delete_user,
)
from my_project.auth.dao.user_dao import (
    PhoneAlreadyExistsError,
    EmailAlreadyExistsError,
)

user_bp = Blueprint("user_bp", __name__)


@user_bp.route("/api/users", methods=["GET"])
def api_get_users():
    users = list_users()
    # DTO -> dict
    return jsonify([u.to_dict() for u in users])


@user_bp.route("/api/users/<int:user_id>", methods=["GET"])
def api_get_user(user_id):
    u = get_user(user_id)
    if not u:
        return jsonify({"error": "User not found"}), 404
    return jsonify(u.to_dict())


@user_bp.route("/api/users", methods=["POST"])
def api_create_user():
    data = request.get_json() or {}
    email = data.get("email")
    password_hash = data.get("password_hash", "fakehash")  # тут мав би бути реальний хеш
    full_name = data.get("full_name")
    phone = data.get("phone")

    if not email or not password_hash:
        return jsonify({"error": "email and password_hash are required"}), 400

    try:
        user = create_user(email, password_hash, full_name, phone)
        return jsonify(user.to_dict()), 201
    except PhoneAlreadyExistsError:
        return jsonify({"error": "Phone already exists"}), 409
    except EmailAlreadyExistsError:
        return jsonify({"error": "Email already exists"}), 409


@user_bp.route("/api/users/<int:user_id>", methods=["PUT"])
def api_update_user(user_id):
    data = request.get_json() or {}

    try:
        user = update_user(
            user_id,
            data.get("email"),
            data.get("full_name"),
            data.get("phone"),
            data.get("is_verified"),
        )
        if not user:
            return jsonify({"error": "User not found"}), 404
        return jsonify(user.to_dict())
    except PhoneAlreadyExistsError:
        return jsonify({"error": "Phone already exists"}), 409
    except EmailAlreadyExistsError:
        return jsonify({"error": "Email already exists"}), 409


@user_bp.route("/api/users/<int:user_id>", methods=["DELETE"])
def api_delete_user(user_id):
    delete_user(user_id)
    return jsonify({"message": "deleted"})
