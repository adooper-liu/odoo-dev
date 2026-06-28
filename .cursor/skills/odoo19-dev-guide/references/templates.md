# Odoo 19 代码模板参考

本文档提供完整的代码模板，供 `odoo19-dev-guide` skill 在生成代码时使用。

---

## 目录

1. [完整模块结构](#完整模块结构)
2. [Python 模型模板](#python-模型模板)
3. [XML 视图模板](#xml-视图模板)
4. [安全配置模板](#安全配置模板)
5. [单元测试模板](#单元测试模板)
6. [继承模板](#继承模板)

---

## 完整模块结构

### 标准目录布局

```
<module_name>/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── <model_name>.py
├── views/
│   ├── <module_name>_menus.xml
│   └── <module_name>_<model>_views.xml
├── security/
│   ├── ir.model.access.csv
│   └── <module_name>_groups.xml
├── data/
│   └── <module_name>_data.xml
├── demo/
│   └── <module_name>_demo.xml
├── tests/
│   ├── __init__.py
│   └── test_<model_name>.py
└── static/
    └── description/
        └── icon.png
```

---

## Python 模型模板

### 基础模型模板

```python
# models/<model_name>.py

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class <ModelName>(models.Model):
    _name = "<module>.<model_name>"
    _description = "<Model Description>"
    _order = "id desc"
    _rec_name = "name"

    # ===== Base Fields =====
    name = fields.Char(
        string="Name",
        required=True,
        index=True,
        copy=False,
    )
    active = fields.Boolean(
        default=True,
        index=True,
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        default="draft",
        index=True,
        tracking=True,
    )
    company_id = fields.Many2one(
        "res.company",
        default=lambda self: self.env.company,
        index=True,
    )

    # ===== Business Fields =====
    # TODO: Add your business fields here

    # ===== SQL Constraints (Odoo 19 Syntax) =====
    _check_name = models.Constraint(
        "UNIQUE(name)",
        "Name must be unique.",
    )

    # ===== Compute Methods =====
    total_amount = fields.Float(
        string="Total Amount",
        compute="_compute_total_amount",
        store=True,
    )

    @api.depends("line_ids.amount")
    def _compute_total_amount(self):
        for record in self:
            record.total_amount = sum(record.line_ids.mapped("amount"))

    # ===== Constrains (Python) =====
    @api.constrains("total_amount")
    def _check_total_amount(self):
        for record in self:
            if float_compare(record.total_amount, 0.0, precision_digits=2) < 0:
                raise ValidationError(_("Total amount cannot be negative."))

    # ===== Onchange Methods (UI Only) =====
    @api.onchange("partner_id")
    def _onchange_partner_id(self):
        if self.partner_id:
            self.payment_term_id = self.partner_id.property_payment_term_id
        else:
            self.payment_term_id = False

    # ===== CRUD Overrides =====
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("name"):
                vals["name"] = self.env["ir.sequence"].next_by_code("<module>.<model_name>") or "/"
        return super().create(vals_list)

    @api.ondelete(at_uninstall=False)
    def _unlink_if_not_draft(self):
        for record in self:
            if record.state != "draft":
                raise UserError(_("Cannot delete a record that is not in draft state."))

    # ===== Action Methods =====
    def action_confirm(self):
        self.ensure_one()
        self.write({"state": "confirmed"})

    def action_done(self):
        self.ensure_one()
        self.write({"state": "done"})

    def action_cancel(self):
        self.ensure_one()
        self.write({"state": "cancelled"})
```

### 继承模型模板

```python
# models/res_users.py

from odoo import fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    <model_name>_ids = fields.One2many(
        "<module>.<model_name>",
        "user_id",
        string="<Model Description>",
    )
```

---

## XML 视图模板

### List 视图模板（Odoo 19 使用 `<list>`）

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_<model_name>_list" model="ir.ui.view">
        <field name="name"><module>.<model_name>.list</field>
        <field name="model"><module>.<model_name></field>
        <field name="arch" type="xml">
            <list string="<Model Description>" editable="bottom">
                <field name="name"/>
                <field name="state"/>
                <field name="create_date"/>
            </list>
        </field>
    </record>
</odoo>
```

### Form 视图模板

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_<model_name>_form" model="ir.ui.view">
        <field name="name"><module>.<model_name>.form</field>
        <field name="model"><module>.<model_name></field>
        <field name="arch" type="xml">
            <form string="<Model Description>">
                <header>
                    <button
                        name="action_confirm"
                        string="Confirm"
                        type="object"
                        class="oe_highlight"
                        invisible="state != 'draft'"
                    />
                    <button
                        name="action_done"
                        string="Done"
                        type="object"
                        class="oe_highlight"
                        invisible="state != 'confirmed'"
                    />
                    <field name="state" widget="statusbar"/>
                </header>
                <sheet>
                    <div class="oe_title">
                        <h1>
                            <field name="name" readonly="state != 'draft'"/>
                        </h1>
                    </div>
                    <group>
                        <group>
                            <field name="name"/>
                            <field name="state" readonly="1"/>
                        </group>
                        <group>
                            <field name="company_id" readonly="1"/>
                        </group>
                    </group>
                </sheet>
                <chatter/>
            </form>
        </field>
    </record>
</odoo>
```

### Kanban 视图模板（Odoo 19 使用 `t-name="card"`）

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_<model_name>_kanban" model="ir.ui.view">
        <field name="name"><module>.<model_name>.kanban</field>
        <field name="model"><module>.<model_name></field>
        <field name="arch" type="xml">
            <kanban default_group_by="state" class="o_kanban_small_column">
                <progressbar field="state" colors='{"done": "success", "draft": "muted", "in_progress": "warning"}'/>
                <templates>
                    <t t-name="card">
                        <div class="oe_kanban_card oe_kanban_global_click">
                            <strong><field name="name"/></strong>
                            <field name="state" widget="badge"/>
                        </div>
                    </t>
                </templates>
            </kanban>
        </field>
    </record>
</odoo>
```

### Search 视图模板

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_<model_name>_search" model="ir.ui.view">
        <field name="name"><module>.<model_name>.search</field>
        <field name="model"><module>.<model_name></field>
        <field name="arch" type="xml">
            <search>
                <field name="name" filter_domain="[('name', 'ilike', self)]"/>
                <field name="state"/>
                <separator/>
                <filter name="filter_draft" string="Draft" domain="[('state', '=', 'draft')]"/>
                <group>
                    <filter name="group_by_state" string="State" context="{'group_by': 'state'}"/>
                </group>
            </search>
        </field>
    </record>
</odoo>
```

### 菜单和动作模板

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="action_<model_name>" model="ir.actions.act_window">
        <field name="name"><Model Description></field>
        <field name="res_model"><module>.<model_name></field>
        <field name="view_mode">kanban,list,form</field>
    </record>

    <menuitem id="menu_<module>_root" name="<Module Name>"/>
    <menuitem
        id="menu_<model_name>"
        name="<Model Description>"
        parent="menu_<module>_root"
        action="action_<model_name>"
    />
</odoo>
```

---

## 安全配置模板

### `ir.model.access.csv`

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_<model_name>_user,<module>.<model_name>.user,model_<module>_<model_name>,<module>.group_user,1,1,1,0
access_<model_name>_manager,<module>.<model_name>.manager,model_<module>_<model_name>,<module>.group_manager,1,1,1,1
```

### `security/<module>_groups.xml`（Odoo 19）

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- manifest 需设 "category": "My Category/Subcategory" 以生成 module_category xml_id -->
    <record id="privilege_<module>" model="res.groups.privilege">
        <field name="name"><Module Name></field>
        <field name="category_id" ref="base.module_category_<category>"/>
    </record>

    <record id="group_user" model="res.groups">
        <field name="name">User</field>
        <field name="privilege_id" ref="privilege_<module>"/>
    </record>

    <record id="group_manager" model="res.groups">
        <field name="name">Manager</field>
        <field name="privilege_id" ref="privilege_<module>"/>
        <field name="implied_ids" eval="[Command.link(ref('<module>.group_user'))]"/>
    </record>
</odoo>
```

### Record Rules

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="rule_<model_name>_user" model="ir.rule">
        <field name="name"><Model Name>: User can see own records</field>
        <field name="model_id" ref="model_<module>_<model_name>"/>
        <field name="domain_force">['|', ('user_id', '=', user.id), ('user_id', '=', False)]</field>
        <field name="groups" eval="[Command.link(ref('<module>.group_user'))]"/>
    </record>
</odoo>
```

---

## 单元测试模板

```python
from odoo.exceptions import UserError, ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class Test<ModelName>(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.record = cls.env["<module>.<model_name>"].create({
            "name": "Test Record",
        })

    def test_create_record(self):
        self.assertEqual(self.record.state, "draft")

    def test_action_confirm(self):
        self.record.action_confirm()
        self.assertEqual(self.record.state, "confirmed")
```

---

## 继承模板

### 视图继承

```xml
<record id="view_<parent_model>_form_inherit_<module>" model="ir.ui.view">
    <field name="name"><parent.model>.form.inherit.<module></field>
    <field name="model"><parent.model></field>
    <field name="inherit_id" ref="<parent_module>.view_<parent_model>_form"/>
    <field name="arch" type="xml">
        <xpath expr="//field[@name='<existing_field>']" position="after">
            <field name="<new_field>"/>
        </xpath>
    </field>
</record>
```

### Python 继承

```python
from odoo import fields, models


class <InheritedModel>(models.Model):
    _inherit = "<parent.model>"

    <new_field> = fields.Char(string="<Field Label>")
```
