from backend.services.status_invoices_service import StatusInvoicesService


class StatusInvoicesController:

    @staticmethod
    def create_status(data):
        try:
            status = StatusInvoicesService.create_status(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Estatus de factura creado", "status_invoice": status.to_dict()}, 201

    @staticmethod
    def get_status(id_status):
        status = StatusInvoicesService.get_status(id_status)
        if not status:
            return {"error": "Estatus de factura no encontrado"}, 404

        return status.to_dict(), 200

    @staticmethod
    def update_status(id_status, data):
        try:
            status = StatusInvoicesService.update_status(id_status, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not status:
            return {"error": "Estatus de factura no encontrado"}, 404

        return {"message": "Estatus de factura actualizado", "status_invoice": status.to_dict()}, 200

    @staticmethod
    def delete_status(id_status):
        deleted = StatusInvoicesService.delete_status(id_status)
        if not deleted:
            return {"error": "Estatus de factura no encontrado"}, 404

        return {"message": "Estatus de factura eliminado"}, 200

    @staticmethod
    def list_statuses():
        statuses = StatusInvoicesService.list_statuses()
        return [item.to_dict() for item in statuses], 200
