====
DEMO
====

Odoo 19 Task Management Demo Module

Overview
--------

Demo module for Odoo 19 development with sub-tasks, timesheets, categories and deadline reminders.

Installation
------------

Dependencies: base, mail

Data Models
-----------

demo.task
~~~~~~~~~

Main task model with fields: name, description, state, priority, user_id, date_deadline, tag_ids, parent_task_id, category_id, timesheet_ids.

demo.tag
~~~~~~~~

Task tags.

demo.category
~~~~~~~~~~~~~

Task categories.

demo.timesheet
~~~~~~~~~~~~~~

Timesheet entries for tasks.

Views
-----

- Task List / Form / Kanban / Search
- Tag List / Form
- Category List / Form
- Timesheet List / Form / Search

Security
--------

- demo.task.user: read, write, create
- demo.task.manager: read, write, create, delete
- demo.tag.user: read, write, create
- demo.tag.manager: read, write, create, delete
- demo.category: read, write, create (user), delete (manager)
- demo.timesheet: read, write, create (user), delete (manager)

Tests
-----

Run tests::

    ./odoo-bin -c odoo19-dev.conf -u demo --test-enable --test-tags /demo -d odoo19

Changelog
---------

- 19.0.1.0.3 (2026-06-28): Sub-tasks, timesheets, categories, deadline reminders
- 19.0.1.0.0 (2026-06-27): Initial version

License
-------

LGPL-3
