from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.tools.translate import _


class DemoTask(models.Model):
    _name = "demo.task"
    _description = "Demo Task"
    _inherit = "mail.thread"
    _order = "priority desc, create_date desc"

    name = fields.Char(string="Task Name", required=True, tracking=True)
    description = fields.Text(string="Description")
    state = fields.Selection([
        ("draft", "Draft"),
        ("in_progress", "In Progress"),
        ("done", "Done"),
        ("cancelled", "Cancelled"),
    ], string="Status", default="draft", index=True, tracking=True)

    priority = fields.Selection([
        ("0", "Low"),
        ("1", "Medium"),
        ("2", "High"),
        ("3", "Urgent"),
    ], string="Priority", default="1", index=True, tracking=True)

    user_id = fields.Many2one("res.users", string="Assignee", index=True, tracking=True)
    date_deadline = fields.Date(string="Deadline", index=True, tracking=True)
    tag_ids = fields.Many2many("demo.tag", string="Tags")
    category_id = fields.Many2one("demo.category", string="Category", index=True, tracking=True)

    # Sub-task hierarchy
    parent_task_id = fields.Many2one("demo.task", string="Parent Task", index=True, ondelete="cascade")
    child_task_ids = fields.One2many("demo.task", "parent_task_id", string="Sub-tasks")
    subtask_count = fields.Integer(string="Sub-task Count", compute="_compute_subtask_count", store=True)

    # Time tracking fields
    estimated_hours = fields.Float(string="Estimated Hours", digits=(6, 2), default=0.0)
    effective_hours = fields.Float(string="Effective Hours", digits=(6, 2), default=0.0,
                                   help="Manually recorded hours spent on this task")
    timesheet_ids = fields.One2many("demo.timesheet", "task_id", string="Timesheet Lines")

    # Computed fields
    is_overdue = fields.Boolean(string="Is Overdue", compute="_compute_is_overdue", store=True)

    @api.depends("date_deadline", "state")
    def _compute_is_overdue(self):
        today = fields.Date.today()
        for task in self:
            if task.date_deadline and task.date_deadline < today and task.state not in ["done", "cancelled"]:
                task.is_overdue = True
            else:
                task.is_overdue = False

    @api.depends("effective_hours", "estimated_hours")
    def _compute_progress(self):
        for task in self:
            if task.estimated_hours > 0:
                task.progress = min(100.0, (task.effective_hours / task.estimated_hours) * 100)
            else:
                task.progress = 0.0

    @api.depends("child_task_ids")
    def _compute_subtask_count(self):
        for task in self:
            task.subtask_count = len(task.child_task_ids)

    progress = fields.Float(string="Progress (%)", compute="_compute_progress", store=True, digits=(6, 2))

    # SQL constraint (Odoo 19: models.Constraint as class attribute)
    _check_estimated_hours_positive = models.Constraint(
        "CHECK (estimated_hours >= 0)",
        "Estimated hours must be positive",
    )
    _check_name_unique = models.Constraint(
        "UNIQUE(name, parent_task_id)",
        "Task name must be unique within the same parent task",
    )

    # API constraint
    @api.constrains("estimated_hours")
    def _check_estimated_hours(self):
        for record in self:
            if record.estimated_hours < 0:
                raise UserError(_("Estimated hours cannot be negative"))

    def action_start(self):
        self.write({"state": "in_progress"})

    def action_done(self):
        self.write({"state": "done"})

    def action_cancel(self):
        self.write({"state": "cancelled"})

    def action_draft(self):
        self.write({"state": "draft"})

    @api.onchange("user_id")
    def _onchange_user(self):
        if self.user_id and not self.date_deadline:
            self.date_deadline = fields.Date.add(fields.Date.today(), days=7)

    def _cron_send_deadline_reminder(self):
        """Cron job: send deadline reminder for tasks due within 3 days"""
        today = fields.Date.today()
        reminder_date = fields.Date.add(today, days=3)
        tasks = self.search([
            ("state", "not in", ["done", "cancelled"]),
            ("date_deadline", "!=", False),
            ("date_deadline", "<=", reminder_date),
        ], limit=None)
        for task in tasks:
            if task.user_id and task.user_id.partner_id:
                task.activity_schedule(
                    "mail.mail_activity_data_todo",
                    date_deadline=task.date_deadline,
                    summary=_("Task '%s' is due on %s") % (task.name, task.date_deadline),
                    user_id=task.user_id.id,
                )


class DemoTag(models.Model):
    _name = "demo.tag"
    _description = "Demo Tag"

    name = fields.Char(string="Tag Name", required=True)
    color = fields.Integer(string="Color Index")


class DemoCategory(models.Model):
    _name = "demo.category"
    _description = "Demo Task Category"
    _order = "sequence, name"

    name = fields.Char(string="Category Name", required=True)
    sequence = fields.Integer(string="Sequence", default=10)
    description = fields.Text(string="Description")
    color = fields.Integer(string="Color")

    _name_unique = models.Constraint(
        "UNIQUE(name)",
        "Category name must be unique",
    )


class DemoTimesheet(models.Model):
    _name = "demo.timesheet"
    _description = "Demo Timesheet Line"
    _order = "date desc, id desc"

    task_id = fields.Many2one("demo.task", string="Task", required=True, index=True, ondelete="cascade")
    user_id = fields.Many2one("res.users", string="User", required=True, index=True,
                              default=lambda self: self.env.user)
    date = fields.Date(string="Date", required=True, default=fields.Date.today, index=True)
    hours = fields.Float(string="Hours", required=True, digits=(6, 2))
    description = fields.Text(string="Description")

    _check_hours_positive = models.Constraint(
        "CHECK (hours > 0)",
        "Timesheet hours must be positive",
    )

    @api.constrains("hours")
    def _check_hours(self):
        for record in self:
            if record.hours <= 0:
                raise UserError(_("Timesheet hours must be greater than zero"))
