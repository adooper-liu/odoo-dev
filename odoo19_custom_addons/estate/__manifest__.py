{
    "name": "Estate",
    "summary": "Real estate management for residential properties",
    "description": """
        Estate Module
        =============

        A real-estate management module supporting:

        - Property CRUD with Kanban/List/Form views
        - Property lifecycle tracking (New → Offered → Accepted → Sold)
        - Price comparison and margin calculation
        - Buyer/seller role extension on res.partner
    """,
    "version": "17.0.1.0.0",
    "category": "Real Estate",
    "depends": ["base"],
    "data": [
        "security/estate_groups.xml",
        "views/estate_property_views.xml",
        "data/estate_sequence.xml",
    ],
    "demo": [
        "demo/estate_demo.xml",
    ],
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}
