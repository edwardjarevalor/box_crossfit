from flask import Blueprint, request

from backend.controllers.catalog_conditions_controller import CatalogConditionsController
from backend.utils.auth_utils import module_access_required


catalog_conditions_routes = Blueprint("catalog_conditions_routes", __name__)


@catalog_conditions_routes.route("", methods=["POST"])
@module_access_required("athlete_hub", "write")
def create_condition():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return CatalogConditionsController.create_condition(data)


@catalog_conditions_routes.route("/<int:id_condition>", methods=["GET"])
@module_access_required("athlete_hub", "read")
def get_condition(id_condition):
    return CatalogConditionsController.get_condition(id_condition)


@catalog_conditions_routes.route("/<int:id_condition>", methods=["PUT"])
@module_access_required("athlete_hub", "write")
def update_condition(id_condition):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return CatalogConditionsController.update_condition(id_condition, data)


@catalog_conditions_routes.route("/<int:id_condition>", methods=["DELETE"])
@module_access_required("athlete_hub", "write")
def delete_condition(id_condition):
    return CatalogConditionsController.delete_condition(id_condition)


@catalog_conditions_routes.route("", methods=["GET"])
@module_access_required("athlete_hub", "read")
def list_conditions():
    return CatalogConditionsController.list_conditions()
