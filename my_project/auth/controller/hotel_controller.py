from flask import Blueprint, jsonify, request
from my_project.auth.service.hotel_service import (
    list_hotels,
    get_hotel,
    create_hotel,
    update_hotel,
    delete_hotel,
)

hotel_bp = Blueprint("hotel_bp", __name__)


@hotel_bp.route("/api/hotels", methods=["GET"])
def api_list_hotels():
    # повертаємо всі готелі (без кімнат/amenities)
    return jsonify(list_hotels())


@hotel_bp.route("/api/hotels/<int:hotel_id>", methods=["GET"])
def api_get_hotel(hotel_id):
    h = get_hotel(hotel_id)
    if not h:
        return jsonify({"error": "Hotel not found"}), 404
    return jsonify(h)


@hotel_bp.route("/api/hotels", methods=["POST"])
def api_create_hotel():
    data = request.get_json() or {}

    required = ("name", "address", "location_id", "stars", "email")
    if not all(field in data for field in required):
        return (
            jsonify(
                {
                    "error": "Fields required: name, address, location_id, stars, email"
                }
            ),
            400,
        )

    hotel = create_hotel(
        data["name"],
        data["address"],
        data["location_id"],
        data["stars"],
        data["email"],
    )
    return jsonify(hotel), 201


@hotel_bp.route("/api/hotels/<int:hotel_id>", methods=["PUT"])
def api_update_hotel(hotel_id):
    data = request.get_json() or {}

    required = ("name", "address", "location_id", "stars", "email")
    if not all(field in data for field in required):
        return (
            jsonify(
                {
                    "error": "Fields required: name, address, location_id, stars, email"
                }
            ),
            400,
        )

    hotel = update_hotel(
        hotel_id,
        data["name"],
        data["address"],
        data["location_id"],
        data["stars"],
        data["email"],
    )

    if not hotel:
        return jsonify({"error": "Hotel not found"}), 404

    return jsonify(hotel)


@hotel_bp.route("/api/hotels/<int:hotel_id>", methods=["DELETE"])
def api_delete_hotel(hotel_id):
    delete_hotel(hotel_id)
    return jsonify({"message": "deleted"})
