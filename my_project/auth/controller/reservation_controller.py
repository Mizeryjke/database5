from flask import Blueprint, jsonify, request
from my_project.auth.service.reservation_service import (
    get_reservations_for_user,
    create_reservation,
    get_reservation,
    delete_reservation,
)

reservation_bp = Blueprint("reservation_bp", __name__)


@reservation_bp.route("/api/users/<int:user_id>/reservations", methods=["GET"])
def api_get_user_reservations(user_id):
    return jsonify(get_reservations_for_user(user_id))


@reservation_bp.route("/api/reservations/<int:reservation_id>", methods=["GET"])
def api_get_reservation(reservation_id):
    r = get_reservation(reservation_id)
    if not r:
        return jsonify({"error": "Reservation not found"}), 404
    return jsonify(r)


@reservation_bp.route("/api/reservations", methods=["POST"])
def api_create_reservation():
    data = request.get_json() or {}

    required_fields = ("user_id", "booking_code", "total_amount")
    if not all(f in data for f in required_fields):
        return jsonify({"error": "user_id, booking_code, total_amount are required"}), 400

    user_id = data["user_id"]
    booking_code = data["booking_code"]
    total_amount = data["total_amount"]
    reserved_rooms = data.get("reserved_rooms", [])

    res_id = create_reservation(user_id, booking_code, total_amount, reserved_rooms)
    return jsonify({"reservation_id": res_id}), 201


@reservation_bp.route("/api/reservations/<int:reservation_id>", methods=["DELETE"])
def api_delete_reservation(reservation_id):
    delete_reservation(reservation_id)
    return jsonify({"message": "deleted"})
