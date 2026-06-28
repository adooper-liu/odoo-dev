# -*- coding: utf-8 -*-

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestDemoTask(TransactionCase):
    """Test cases for demo.task model"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Create test data
        cls.task = cls.env["demo.task"].create(
            {"name": "Test Task", "priority": "1"}
        )

    def test_task_creation(self):
        """Test task can be created"""
        self.assertTrue(self.task.exists())
        self.assertEqual(self.task.state, "draft")
        self.assertEqual(self.task.priority, "1")

    def test_action_start(self):
        """Test action_start transitions to in_progress"""
        self.task.action_start()
        self.assertEqual(self.task.state, "in_progress")

    def test_action_done(self):
        """Test action_done transitions to done"""
        self.task.action_start()
        self.task.action_done()
        self.assertEqual(self.task.state, "done")

    def test_action_cancel(self):
        """Test action_cancel transitions to cancelled"""
        self.task.action_cancel()
        self.assertEqual(self.task.state, "cancelled")

    def test_action_draft(self):
        """Test action_draft resets to draft"""
        self.task.action_start()
        self.task.action_draft()
        self.assertEqual(self.task.state, "draft")

    def test_estimated_hours_constraint(self):
        """Test estimated_hours cannot be negative"""
        with self.assertRaises(Exception):
            self.task.write({"estimated_hours": -1})

    def test_progress_computation(self):
        """Test progress is computed correctly"""
        self.task.write({"estimated_hours": 10.0, "effective_hours": 5.0})
        self.assertAlmostEqual(self.task.progress, 50.0, places=1)

    def test_is_overdue_computation(self):
        """Test is_overdue is computed correctly"""
        # Set deadline to yesterday
        self.task.write({"date_deadline": "2020-01-01", "state": "draft"})
        self.assertTrue(self.task.is_overdue)

        # Complete the task
        self.task.action_done()
        self.assertFalse(self.task.is_overdue)


@tagged("post_install", "-at_install")
class TestDemoTag(TransactionCase):
    """Test cases for demo.tag model"""

    def test_tag_creation(self):
        """Test tag can be created"""
        tag = self.env["demo.tag"].create(
            {"name": "Test Tag", "color": 1}
        )
        self.assertTrue(tag.exists())
        self.assertEqual(tag.name, "Test Tag")
        self.assertEqual(tag.color, 1)


@tagged("post_install", "-at_install")
class TestDemoCategory(TransactionCase):
    """Test cases for demo.category model"""

    def test_category_creation(self):
        """Test category can be created"""
        category = self.env["demo.category"].create(
            {"name": "Test Category", "sequence": 10}
        )
        self.assertTrue(category.exists())
        self.assertEqual(category.name, "Test Category")
        self.assertEqual(category.sequence, 10)


@tagged("post_install", "-at_install")
class TestDemoTimesheet(TransactionCase):
    """Test cases for demo.timesheet model"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.task = cls.env["demo.task"].create({"name": "Test Task"})

    def test_timesheet_creation(self):
        """Test timesheet can be created"""
        timesheet = self.env["demo.timesheet"].create(
            {"task_id": self.task.id, "hours": 2.0, "date": "2024-01-01"}
        )
        self.assertTrue(timesheet.exists())
        self.assertEqual(timesheet.hours, 2.0)

    def test_timesheet_hours_constraint(self):
        """Test timesheet hours must be positive"""
        with self.assertRaises(Exception):
            self.env["demo.timesheet"].create(
                {"task_id": self.task.id, "hours": 0, "date": "2024-01-01"}
            )


@tagged("post_install", "-at_install")
class TestDemoSubtasks(TransactionCase):
    """Test cases for sub-task functionality"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.parent_task = cls.env["demo.task"].create({"name": "Parent Task"})

    def test_subtask_creation(self):
        """Test sub-task can be created"""
        subtask = self.env["demo.task"].create(
            {"name": "Sub-task", "parent_task_id": self.parent_task.id}
        )
        self.assertTrue(subtask.exists())
        self.assertEqual(subtask.parent_task_id, self.parent_task)
        self.assertIn(subtask, self.parent_task.child_task_ids)

    def test_subtask_count(self):
        """Test subtask_count is computed correctly"""
        subtask1 = self.env["demo.task"].create(
            {"name": "Sub-task 1", "parent_task_id": self.parent_task.id}
        )
        subtask2 = self.env["demo.task"].create(
            {"name": "Sub-task 2", "parent_task_id": self.parent_task.id}
        )
        self.assertEqual(self.parent_task.subtask_count, 2)
        self.assertIn(subtask1, self.parent_task.child_task_ids)
        self.assertIn(subtask2, self.parent_task.child_task_ids)
