from flask import Blueprint, jsonify, request
from my_project.auth.service.hotel_amenity_service import (
    list_hotel_amenities,
    create_hotel_amenity,
    remove_hotel_amenity,
)

hotel_amenity_bp = Blueprint("hotel_amenity_bp", __name__)

@hotel_amenity_bp.route("/api/hotel-amenities", methods=["GET"])
def api_list_hotel_amenities():
    # Повертаємо всі записи стикувальної таблиці
    return jsonify(list_hotel_amenities())

@hotel_amenity_bp.route("/api/hotel-amenities", methods=["POST"])
def api_add_hotel_amenity():
    data = request.get_json() or {}
    hotel_id = data.get("hotel_id")
    amenity_id = data.get("amenity_id")
    if not hotel_id or not amenity_id:
        return jsonify({"error": "hotel_id and amenity_id required"}), 400
    create_hotel_amenity(hotel_id, amenity_id)
    return jsonify({"message": "linked", "hotel_id": hotel_id, "amenity_id": amenity_id}), 201

@hotel_amenity_bp.route("/api/hotel-amenities", methods=["DELETE"])
def api_delete_hotel_amenity():
    # наприклад, передаємо в query‑параметрах ?hotel_id=1&amenity_id=3
    hotel_id = request.args.get("hotel_id", type=int)
    amenity_id = request.args.get("amenity_id", type=int)
    if not hotel_id or not amenity_id:
        return jsonify({"error": "hotel_id and amenity_id required"}), 400
    remove_hotel_amenity(hotel_id, amenity_id)
    return jsonify({"message": "unlinked", "hotel_id": hotel_id, "amenity_id": amenity_id})
