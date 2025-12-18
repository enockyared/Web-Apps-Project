from flask import Blueprint, request, jsonify
from app.db import db
from app.models.user import User

users_bp = Blueprint("users", __name__)

@users_bp.get("/")
def list_users():
    users = User.query.all()
    return jsonify([
        {
            "id": u.id,
            "first_name": u.first_name,
            "last_name": u.last_name,
            "username": u.username,
            "balance": u.balance,
        }
        for u in users
    ]), 200


@users_bp.post("/")
def create_user():
    data = request.get_json() or {}

    first_name = data.get("first_name")
    last_name = data.get("last_name")
    username = data.get("username")
    password = data.get("password")
    balance = data.get("balance", 0.0)

    missing = [k for k in ["first_name", "last_name", "username", "password"] if not data.get(k)]
    if missing:
        return jsonify({"error": f"missing required field(s): {', '.join(missing)}"}), 400

    existing = User.query.filter_by(username=username).first()
    if existing:
        return jsonify({"error": "username already exists"}), 409

    user = User(
        first_name=first_name,
        last_name=last_name,
        username=username,
        password=password,
        balance=float(balance),
    )

    db.session.add(user)
    db.session.commit()

    return jsonify(
        {
            "id": user.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "username": user.username,
            "balance": user.balance,
        }
    ), 201


@users_bp.get("/<int:user_id>")
def get_user(user_id: int):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "user not found"}), 404

    return jsonify({
        "id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "username": user.username,
        "balance": user.balance,
    }), 200


@users_bp.delete("/<int:user_id>")
def delete_user(user_id: int):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "user not found"}), 404

    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "user deleted"}), 200
