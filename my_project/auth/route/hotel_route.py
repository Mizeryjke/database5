from my_project.auth.controller.hotel_controller import hotel_bp

def register_hotel_routes(app):
    app.register_blueprint(hotel_bp)
