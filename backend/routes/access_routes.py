from flask import Blueprint, make_response, request

from backend.controllers.access_controller import AccessController
from backend.utils.auth_utils import auth_required


access_routes = Blueprint("access_routes", __name__)


@access_routes.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    payload, status = AccessController.login(data)
    response = make_response(payload, status)
    response.set_cookie(
        "access_token",
        payload.get("token", ""),
        httponly=True,
        samesite="Lax",
        secure=False,
        path="/",
        max_age=3600,
    )
    return response


@access_routes.route("/logout", methods=["POST"])
@auth_required()
def logout():
    payload, status = AccessController.logout()
    response = make_response(payload, status)
    response.delete_cookie("access_token", path="/")
    return response


@access_routes.route("/me", methods=["GET"])
@auth_required()
def me():
    return AccessController.me()


@access_routes.route("/navigation", methods=["GET"])
@auth_required()
def navigation():
    return AccessController.navigation()


@access_routes.route("/permissions", methods=["GET"])
@auth_required()
def permissions_summary():
    return AccessController.permissions_summary()


@access_routes.route("/authorize", methods=["POST"])
@auth_required()
def authorize_module():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return AccessController.authorize_module(data)
