# -*- coding: utf-8 -*-

from odoo.tests import TransactionCase, tagged


@tagged("-at_install", "post_install")
class TestEstateProperty(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Property = self.env["estate.property"]
        self.PropertyType = self.env["estate.property.type"]

        # Create demo types
        self.house_type = self.PropertyType.create({"name": "House"})
        self.apartment_type = self.PropertyType.create({"name": "Apartment"})

    def test_create_property(self):
        """Test that a new property gets an auto-generated name."""
        prop = self.Property.create({
            "property_type_id": self.house_type.id,
            "expected_price": 100000.0,
        })
        self.assertTrue(prop.name)
        self.assertEqual(prop.state, "new")

    def test_confirm_action(self):
        """Test that confirming a property changes state to 'offered'."""
        prop = self.Property.create({
            "property_type_id": self.house_type.id,
            "expected_price": 100000.0,
        })
        prop.action_confirm()
        self.assertEqual(prop.state, "offered")

    def test_confirm_negative_price_raises(self):
        """Confirming with a negative or zero price must raise."""
        prop = self.Property.create({
            "property_type_id": self.house_type.id,
            "expected_price": -10.0,  # invalid
        })
        with self.assertRaises(Exception):
            prop.action_confirm()

    def test_cancel_action(self):
        """Test that cancelling a property changes state to 'cancelled'."""
        prop = self.Property.create({
            "property_type_id": self.house_type.id,
            "expected_price": 100000.0,
        })
        prop.action_cancel()
        self.assertEqual(prop.state, "cancelled")

    def test_delete_new_only(self):
        """Test that deleting a non-new property raises."""
        prop = self.Property.create({
            "property_type_id": self.house_type.id,
            "expected_price": 100000.0,
            "state": "offered",
        })
        with self.assertRaises(Exception):
            prop.unlink()

    def test_compute_best_price(self):
        """Test that best_price is computed correctly."""
        prop = self.Property.create({
            "property_type_id": self.house_type.id,
            "expected_price": 100000.0,
        })
        self.assertEqual(prop.best_price, 0.0)
