# -*- coding: utf-8 -*-
"""Ordre des impressions des commandes d'achat ILDO OIL."""

from odoo import api, models


class IrActionsActions(models.Model):
    _inherit = "ir.actions.actions"

    @api.model
    def get_bindings(self, model_name):
        bindings = super().get_bindings(model_name)

        if model_name != "purchase.order":
            return bindings

        if not bindings.get("report"):
            return bindings

        report = self.env.ref(
            "Custom_layouts_models_ILDO_OIL."
            "action_report_ildo_purchase_document",
            raise_if_not_found=False,
        )

        if report:
            bindings["report"] = sorted(
                bindings["report"],
                key=lambda action: (
                    action.get("id") != report.id
                ),
            )

        return bindings
