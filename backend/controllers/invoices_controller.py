from flask import g

from backend.services.invoices_service import InvoicesService


class InvoicesController:

    @staticmethod
    def create_invoice(data):
        try:
            invoice = InvoicesService.create_invoice(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Factura creada", "invoice": InvoicesService.serialize_invoice(invoice)}, 201

    @staticmethod
    def get_invoice(id_invoice):
        invoice = InvoicesService.get_invoice(id_invoice, actor=g.current_user)
        if not invoice:
            return {"error": "Factura no encontrada"}, 404

        return InvoicesService.serialize_invoice(invoice), 200

    @staticmethod
    def update_invoice(id_invoice, data):
        try:
            invoice = InvoicesService.update_invoice(id_invoice, data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not invoice:
            return {"error": "Factura no encontrada"}, 404

        return {"message": "Factura actualizada", "invoice": InvoicesService.serialize_invoice(invoice)}, 200

    @staticmethod
    def delete_invoice(id_invoice):
        deleted = InvoicesService.delete_invoice(id_invoice, actor=g.current_user)
        if not deleted:
            return {"error": "Factura no encontrada"}, 404

        return {"message": "Factura eliminada"}, 200

    @staticmethod
    def list_invoices():
        invoices = InvoicesService.list_invoices(actor=g.current_user)
        return [InvoicesService.serialize_invoice(item) for item in invoices], 200
