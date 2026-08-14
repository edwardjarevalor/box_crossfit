from flask import g

from backend.services.memberships_service import MembershipsService


class MembershipsController:

    @staticmethod
    def create_membership(data):
        try:
            membership = MembershipsService.create_membership(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Membresia creada", "membership": membership.to_dict()}, 201

    @staticmethod
    def get_membership(id_membership):
        membership = MembershipsService.get_membership(id_membership, actor=g.current_user)
        if not membership:
            return {"error": "Membresia no encontrada"}, 404

        return membership.to_dict(), 200

    @staticmethod
    def update_membership(id_membership, data):
        try:
            membership = MembershipsService.update_membership(id_membership, data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not membership:
            return {"error": "Membresia no encontrada"}, 404

        return {"message": "Membresia actualizada", "membership": membership.to_dict()}, 200

    @staticmethod
    def renew_membership(id_membership, data):
        try:
            membership = MembershipsService.renew_membership(id_membership, data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not membership:
            return {"error": "Membresia no encontrada"}, 404

        return {"message": "Membresia renovada", "membership": membership.to_dict()}, 200

    @staticmethod
    def list_expiring_memberships(days):
        try:
            memberships = MembershipsService.list_expiring_memberships(
                days=days, actor=g.current_user
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        return [item.to_dict() for item in memberships], 200

    @staticmethod
    def list_expired_memberships():
        memberships = MembershipsService.list_expired_memberships(actor=g.current_user)
        return [item.to_dict() for item in memberships], 200

    @staticmethod
    def delete_membership(id_membership):
        deleted = MembershipsService.delete_membership(id_membership, actor=g.current_user)
        if not deleted:
            return {"error": "Membresia no encontrada"}, 404

        return {"message": "Membresia eliminada"}, 200

    @staticmethod
    def list_memberships():
        memberships = MembershipsService.list_memberships(actor=g.current_user)
        return [item.to_dict() for item in memberships], 200
