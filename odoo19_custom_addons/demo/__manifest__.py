{
    "name": "DEMO - Task Management",
    "summary": "Odoo 19 Development Demo",
    "author": "TID",
    "license": "LGPL-3",
    "category": "Tools",
    "version": "19.0.1.0.3",
    "depends": ["base", "mail"],
    "data": [
        "security/demo_groups.xml",
        "security/ir.model.access.csv",
        "views/views.xml",
        "data/demo_data.xml",
    ],
    "demo": [
        "demo/demo.xml",
    ],
    "installable": True,
    "application": True,
}
