from flask import Blueprint

from backend.routes.user_profiles_routes import user_profiles_routes


user_profiles_bp = Blueprint("user_profiles_bp", __name__, url_prefix="/user-profiles")
user_profiles_bp.register_blueprint(user_profiles_routes)
