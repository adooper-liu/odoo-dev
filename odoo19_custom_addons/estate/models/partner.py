# -*- coding: utf-8 -*-

from odoo import models, fields


class ResPartner(models.Model):
    """Extend res.partner to track buyer/seller roles on properties."""

    _inherit = "res.partner"

    is_seller = fields.Boolean("Is Seller")
    is_buyer = fields.Boolean("Is Buyer")
