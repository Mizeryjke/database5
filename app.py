from flask import Flask, jsonify
from my_project.auth.route.user_route import register_user_routes
from my_project.auth.route.hotel_route import register_hotel_routes
from my_project.auth.route.reservation_route import register_reservation_routes
from my_project.auth.controller.hotel_amenity_controller import hotel_amenity_bp

# Імпорт нового контролера лаби
from my_project.lab_work.controller import lab_bp

app = Flask(__name__)

# Реєструємо всі роути
register_user_routes(app)
register_hotel_routes(app)
register_reservation_routes(app)
app.register_blueprint(hotel_amenity_bp)

# Реєстрація нового Blueprint
app.register_blueprint(lab_bp)

@app.route("/")
def index():
    return jsonify({"message": "Booking API with Stored Procedures running"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)