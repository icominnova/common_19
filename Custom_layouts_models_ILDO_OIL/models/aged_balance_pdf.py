from odoo import _, models
from odoo.exceptions import UserError


class IldoAgedBalancePdf(models.Model):
    _inherit = "account.report"

    def _ildo_aged_balance_kind(self):
        self.ensure_one()

        refs = (
            ("account_reports.aged_receivable_report", "clients"),
            ("account_reports.aged_payable_report", "fournisseurs"),
        )

        for xmlid, kind in refs:
            report = self.env.ref(
                xmlid,
                raise_if_not_found=False,
            )
            if report and report.id == self.id:
                return kind

        return False

    def _init_options_buttons(self, options, previous_options):
        super()._init_options_buttons(options, previous_options)

        if self._ildo_aged_balance_kind():
            options["buttons"].append({
                "name": _("PDF portrait"),
                "sequence": 15,
                "action": "export_file",
                "action_param": "export_to_pdf_ildo_aged_portrait",
                "file_export_type": _("PDF"),
                "branch_allowed": True,
                "always_show": True,
            })

    def export_to_pdf_ildo_aged_portrait(self, options):
        kind = self._ildo_aged_balance_kind()

        if not kind:
            raise UserError(
                _("Export réservé aux balances âgées ILDO OIL.")
            )

        if options.get("sections"):
            raise UserError(
                _("Le PDF portrait ne prend pas en charge "
                  "les sections multiples.")
            )

        result = dict(
            self.with_context(
                ildo_aged_balance_portrait=True
            ).export_to_pdf(options)
        )

        filename = (
            result.get("file_name")
            or "balance_agee_%s.pdf" % kind
        )

        if filename.lower().endswith(".pdf"):
            filename = filename[:-4] + "_portrait.pdf"
        else:
            filename += "_portrait.pdf"

        result["file_name"] = filename
        return result

    def _get_pdf_export_html(
        self,
        options,
        lines,
        additional_context=None,
        template=None,
    ):
        if self._ildo_aged_balance_kind():
            portrait = self.env.context.get(
                "ildo_aged_balance_portrait"
            )

            options = dict(options)

            config = dict(
                options.get("custom_display_config") or {}
            )

            class_name = (
                "ildo_aged_portrait_pdf"
                if portrait
                else "ildo_aged_landscape_pdf"
            )

            config["css_custom_class"] = (
                (config.get("css_custom_class") or "")
                + " "
                + class_name
            ).strip()

            if portrait:
                templates = dict(
                    config.get("pdf_export") or {}
                )

                templates["pdf_export_main"] = (
                    "Custom_layouts_models_ILDO_OIL."
                    "ildo_aged_balance_portrait_pdf_main"
                )

                config["pdf_export"] = templates

            options["custom_display_config"] = config

        return super()._get_pdf_export_html(
            options,
            lines,
            additional_context=additional_context,
            template=template,
        )

    def _format_lines_for_display(self, lines, options):
        formatted = super()._format_lines_for_display(
            lines, options
        )

        if not (
            self.env.context.get("ildo_aged_balance_portrait")
            and self._ildo_aged_balance_kind()
        ):
            return formatted

        columns = options.get("columns", [])

        labels = [
            col.get("expression_label")
            for col in columns
        ]

        periods = (
            "period0",
            "period1",
            "period2",
            "period3",
            "period4",
            "period5",
            "total",
        )

        # Eviter une perte silencieuse de colonnes
        # en cas de comparaison ou configuration speciale.
        if (
            not labels
            or len(labels) != len(set(labels))
            or not set(periods).issubset(labels)
        ):
            raise UserError(
                _(
                    "Configuration de colonnes non prise en charge "
                    "en portrait. Utilisez le PDF standard."
                )
            )

        captions = {
            col.get("expression_label"): (
                col.get("name")
                or col.get("expression_label")
            )
            for col in columns
        }

        for line in formatted:
            cells = line.get("columns") or []

            if len(cells) != len(labels):
                raise UserError(
                    _(
                        "Nombre de colonnes inattendu. "
                        "Export portrait interrompu."
                    )
                )

            values = {
                key: (
                    ""
                    if cell.get("name") is None
                    else str(cell["name"])
                )
                for key, cell in zip(labels, cells)
            }

            line["ildo_aged_amounts"] = {
                key: values[key]
                for key in periods
            }

            line["ildo_aged_headers"] = {
                key: captions[key]
                for key in periods
            }

            line["ildo_aged_details"] = [
                {
                    "label": captions[key],
                    "value": values[key],
                }
                for key in labels
                if key not in periods and values[key].strip()
            ]

        return formatted


class IldoAgedBalancePdfEngine(models.Model):
    _inherit = "ir.actions.report"

    def _run_wkhtmltopdf(self, bodies, *args, **kwargs):
        if (
            self.env.context.get("ildo_aged_balance_portrait")
            and self.env.context.get("account_report_pdf_export")
        ):
            kwargs = dict(kwargs)
            kwargs["landscape"] = False

        return super()._run_wkhtmltopdf(
            bodies,
            *args,
            **kwargs,
        )
