from flask import Blueprint
from backend.routes.users_routes import users_routes

# Blueprint principal de usuarios
users_bp = Blueprint("users_bp", __name__, url_prefix="/users")

# Registrar las rutas dentro del blueprint
users_bp.register_blueprint(users_routes)
