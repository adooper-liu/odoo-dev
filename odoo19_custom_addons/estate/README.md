# Estate Management Module for Odoo 19

A real estate property management module demonstrating Odoo 19 patterns and best practices.

## Features

- **Property CRUD** with auto-generated numbering via sequences
- **State machine**: New → Offered → Accepted → Sold (with Cancel)
- **Computed fields**: `best_price` calculated from offers
- **Inherit res.partner** to track seller/buyer relationships
- **Kanban, List, Form views** with proper field organization
- **Search view** with filters and group-by
- **Security groups**: User / Manager
- **Demo data** for quick testing

## Structure

```
estate/
├── __manifest__.py          # Module manifest (v19)
├── models/                  # Models & business logic
│   ├── estate_property.py   # Main property model
│   └── test_estate_property.py  # Tests
├── views/                   # Views
│   └── estate_property_views.xml
├── security/                # Access control
│   └── estate_groups.xml
├── data/                    # Data files
│   └── estate_sequence.xml
├── demo/                    # Demo data
│   └── estate_demo.xml
└── README.md
```

## Key Odoo 19 Patterns Used

- `@api.model_create_multi` for efficient bulk creates
- `float_compare()` instead of direct float comparison
- `fields.Datetime.now()` for timestamps
- `widget="statusbar"` in form views
- `decoration-*` classes in list views
- `attrs` (deprecated) → `invisible` / `readonly` attributes in forms

## Usage Notes

1. Install the module from Apps or via CLI:
   ```bash
   odoo -d odoo19 --addons-path=odoo19_custom_addons,odoo/addons -i estate
   ```

2. Demo data loads automatically on install (if `--demo` is enabled).

3. Security groups are assigned to users through **Settings → Users & Companies**.
