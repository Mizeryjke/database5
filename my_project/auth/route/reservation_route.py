from my_project.auth.controller.reservation_controller import reservation_bp

def register_reservation_routes(app):
    app.register_blueprint(reservation_bp)
