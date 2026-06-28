from odoo import models, fields, api

class ModelName(models.Model):
    _name = "module.model_name"
    _description = "Model Description"
    _order = "id desc"

    # ===== Fields =====
    name = fields.Char(string="Name", required=True, index=True)
    active = fields.Boolean(default=True, index=True)
    state = fields.Selection(
        selection=[("draft", "Draft"), ("done", "Done")],
        default="draft",
        index=True,
    )
    

    # ===== Compute Methods =====

    # ===== Constraints =====

    # ===== CRUD Overrides =====

    # ===== Action Methods =====
    def action_done(self):
        self.ensure_one()
        self.write({"state": "done"})