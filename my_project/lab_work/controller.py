from flask import Blueprint, jsonify, request
import my_project.lab_work.dao as lab_dao

lab_bp = Blueprint("lab_bp", __name__)

@lab_bp.route("/api/lab/insert-noname", methods=["POST"])
def api_insert_noname():
    try:
        lab_dao.insert_10_noname_amenities()
        return jsonify({"message": "Inserted 10 Noname amenities"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@lab_bp.route("/api/lab/link-names", methods=["POST"])
def api_link_names():
    data = request.get_json() or {}
    h_name = data.get("hotel_name")
    a_name = data.get("amenity_name")
    if not h_name or not a_name:
        return jsonify({"error": "hotel_name and amenity_name required"}), 400
    try:
        lab_dao.link_hotel_amenity_names(h_name, a_name)
        return jsonify({"message": f"Linked '{h_name}' and '{a_name}'"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@lab_bp.route("/api/lab/max-price/<int:hotel_id>", methods=["GET"])
def api_get_max_price(hotel_id):
    res = lab_dao.get_max_price_stat(hotel_id)
    if not res:
        return jsonify({"message": "No data or hotel not found"}), 404
    return jsonify(res)

@lab_bp.route("/api/lab/cursor-copy", methods=["POST"])
def api_run_cursor():
    try:
        tables = lab_dao.run_cursor_copy_rooms()
        return jsonify({
            "message": "Cursor executed. Tables created and populated.",
            "tables": tables
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500