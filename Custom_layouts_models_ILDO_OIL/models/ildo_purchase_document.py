from odoo import fields, models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    ildo_po_subject = fields.Char(
        string="Objet du bon de commande ILDO OIL",
        copy=True,
    )
    ildo_po_payment_terms = fields.Text(
        string="Modalites de reglement du bon de commande",
        copy=True,
    )


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    ildo_po_line_category = fields.Selection(
        selection=[
            ("materials", "Materiels"),
            ("labor", "Main-d'oeuvre"),
        ],
        string="Categorie BC ILDO OIL",
        default="materials",
        copy=True,
        # Non obligatoire pour eviter de bloquer les anciennes lignes,
        # ainsi que les lignes de section et de note.
    )
