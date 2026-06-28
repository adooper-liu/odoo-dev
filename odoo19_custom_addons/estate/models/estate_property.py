# -*- coding: utf-8 -*-

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"

    # ── Base Fields ───────────────────────────────────────
    name = fields.Char(
        string="Name",
        required=True,
        index=True,
        copy=False,
    )
    active = fields.Boolean(default=True, index=True)
    state = fields.Selection(
        selection=[
            ("new", "New"),
            ("offered", "Offered"),
            ("accepted", "Accepted"),
            ("sold", "Sold"),
            ("cancelled", "Cancelled"),
        ],
        default="new",
        index=True,
    )

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
    )

    # ── Business Fields ───────────────────────────────────
    description = fields.Text(string="Description")
    zipcode = fields.Char(string="Zipcode", size=10)
    bedrooms = fields.Integer(
        string="Bedrooms",
        required=True,
        default=2,
        help="Number of bedrooms in the property.",
    )
    bathrooms = fields.Integer(
        string="Bathrooms",
        required=True,
        default=1,
        help="Number of bathrooms in the property.",
    )
    floor = fields.Integer(string="Floor")
    area = fields.Float(string="Area (m²)", digits=(6, 2))
    living_area = fields.Float(string="Living Area", digits=(6, 2))
    garage = fields.Boolean(string="Garage")
    garden = fields.Selection(
        string="Garden",
        selection=[("north", "North"), ("south", "South")],
        default=False,
    )
    garden_area = fields.Float(
        string="Garden Area", digits=(6, 2)
    )
    garden_oriented = fields.Selection(string="Garden Orientation")

    expected_price = fields.Float(
        string="Expected Price",
        required=True,
        copy=False,
        tracking=True,
        digits=8,
        help="The price the seller expects.",
    )
    best_price = fields.Float(
        string="Best Price",
        required=True,
        copy=False,
        digits=8,
        compute="_compute_best_price",
        store=True,
        readonly=True,
        tracking=True,
        help="The highest offer accepted.",
    )

    # ── Relational Fields ─────────────────────────────────
    property_type_id = fields.Many2one(
        "estate.property.type",
        string="Property Type",
        index=True,
    )

    seller_name = fields.Char(string="Seller Name")
    seller_price = fields.Float(
        string="Seller Price", digits=8, tracking=True
    )
    buyer_name = fields.Char(string="Buyer Name")

    # ── Timestamps (computed) ─────────────────────────────
    date_expected = fields.Datetime(
        string="Expected Date", copy=False, readonly=True
    )
    date_validation = fields.Date(copy=False, readonly=True)
    date_sold = fields.Date(copy=False, readonly=True)

    # ── Computed Fields ───────────────────────────────────
    @api.depends("offers_ids.price")
    def _compute_best_price(self):
        for record in self:
            offers = record.filtered(lambda r: r.offers_ids).offers_ids.sorted(
                key=lambda o: o.price, reverse=True
            )
            if offers and offers[0].accepted:
                record.best_price = offers[0].price
            else:
                record.best_price = 0.0

    # ── Constraints ───────────────────────────────────────
    @api.constrains("bedrooms")
    def _check_bedrooms(self):
        for record in self:
            if record.bedrooms < 0:
                raise ValidationError(
                    _("Number of bedrooms must be positive.")
                )

    # ── Onchange methods (UI only) ────────────────────────
    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden == "north":
            self.garden_oriented = "north"
        elif self.garden == "south":
            self.garden_oriented = "south"
        else:
            self.garden_oriented = False

    @api.onchange("property_type_id")
    def _onchange_property_type(self):
        if self.property_type_id and self.property_type_id.name != self.name:
            # suggest name from type when blank
            pass

    # ── CRUD Overrides ────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("name"):
                vals["name"] = self.env[
                    "ir.sequence"
                ].next_by_code("estate.property") or "/"
            # auto-set expected date on first creation
            if not vals.get("date_expected") and vals.get("state", "new") == "new":
                vals["date_expected"] = fields.Datetime.now()
        return super().create(vals_list)

    @api.model
    def create(self, vals):
        # Odoo 19: use model_create_multi instead; keep for backwards compat.
        if not isinstance(vals, dict):
            return self.model_create_multi([vals])
        return super(EstateProperty, self).create(vals)

    @api.ondelete(at_uninstall=False)
    def _unlink_if_not_new(self):
        for record in self:
            if record.state != "new":
                raise UserError(
                    _("Cannot delete a property that is not in new state.")
                )

    # ── Action methods ────────────────────────────────────
    def action_confirm(self):
        """Mark as offered."""
        self.ensure_one()
        if float_compare(self.expected_price, 0.0, precision_digits=2) <= 0:
            raise UserError(
                _("Expected price must be positive before confirming.")
            )
        self.write({"state": "offered"})

    def action_accept_offer(self):
        """Accept the best offer."""
        self.ensure_one()
        if not self.offers_ids or not any(o.accepted for o in self.offers_ids):
            raise UserError(
                _("No accepted offers found.")
            )
        self.write({"state": "accepted"})

    def action_sold(self):
        """Mark as sold."""
        self.ensure_one()
        if float_compare(self.best_price, 0.0, precision_digits=2) <= 0:
            raise UserError(
                _("No valid offer found to sell this property.")
            )
        self.write({
            "state": "sold",
            "date_sold": fields.Date.today(),
        })

    def action_cancel(self):
        """Cancel the listing."""
        self.ensure_one()
        self.write({"state": "cancelled"})


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type"

    name = fields.Char(string="Name", required=True)
    active = fields.Boolean(default=True)


# ── Inherit res.partner to link sellers/buyers ────────────
class ResPartner(models.Model):
    _inherit = "res.partner"

    property_ids = fields.One2many(
        "estate.property",
        "seller_id",
        string="Properties (Seller)",
    )
