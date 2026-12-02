"""Automated test suite verifying all 11 routes, HTML templates, data fields, and endpoints."""

import unittest
from app import app
from data.mock_data import store


class AdminPanelTestCase(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_01_dashboard(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Dashboard", html)
        self.assertIn("Total Users", html)
        self.assertIn("MANA", html)
        self.assertIn("revenueTrendChart", html)

    def test_02_users_page(self):
        response = self.client.get("/users")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("User Management", html)
        # Check required fields
        self.assertIn("Profile Pic", html)
        self.assertIn("User Name", html)
        self.assertIn("Phone Number", html)
        self.assertIn("Email Address", html)
        self.assertIn("Language", html)
        self.assertIn("Blood Group", html)
        self.assertIn("Gender", html)
        self.assertIn("View Vehicles", html)
        self.assertIn("Arjun Reddy", html)

    def test_03_vehicles_page(self):
        response = self.client.get("/vehicles")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Vehicle Fleet", html)
        # Check required fields
        self.assertIn("User ID", html)
        self.assertIn("User Phone", html)
        self.assertIn("Reg Number", html)
        self.assertIn("Owner Name", html)
        self.assertIn("Vehicle Type", html)
        self.assertIn("Insurance Status", html)
        self.assertIn("PUC Status", html)
        self.assertIn("View Details", html)
        self.assertIn("TS09EV4521", html)

    def test_04_feedback_page(self):
        response = self.client.get("/feedback")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("App Feedback", html)
        self.assertIn("User Name", html)
        self.assertIn("Rating", html)
        self.assertIn("Description", html)

    def test_05_ads_page_and_crud(self):
        response = self.client.get("/ads")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Advertisement Campaigns", html)
        self.assertIn("Create New Ad", html)

        # Test Add Ad
        post_resp = self.client.post("/ads/save", data={
            "title": "Test Festive Ad",
            "media_type": "Video",
            "placement": "Home Banner Top",
            "media_url": "/static/media/ad_qr_video.svg",
            "status": "Active"
        }, follow_redirects=True)
        self.assertEqual(post_resp.status_code, 200)
        self.assertIn("Test Festive Ad", post_resp.data.decode("utf-8"))

    def test_06_employees_page_and_crud(self):
        response = self.client.get("/employees")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Employee & Staff Directory", html)
        self.assertIn("Emp Code", html)
        self.assertIn("Full Name", html)
        self.assertIn("Phone Number", html)
        self.assertIn("Email Address", html)
        self.assertIn("Password", html)

        # Test Add Employee
        post_resp = self.client.post("/employees/save", data={
            "emp_code": "MV-EMP-999",
            "name": "Naveen Test",
            "number": "+91 99999 88888",
            "mail": "naveen@vahanamitra.in",
            "password": "SecretPass#123",
            "role": "Support Executive"
        }, follow_redirects=True)
        self.assertEqual(post_resp.status_code, 200)
        self.assertIn("Naveen Test", post_resp.data.decode("utf-8"))

    def test_07_plans_page_and_crud(self):
        response = self.client.get("/plans")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Subscription Protection Plans", html)
        # Check required fields
        self.assertIn("S.No", html)
        self.assertIn("Name", html)
        self.assertIn("Vehicle", html)
        self.assertIn("MRP", html)
        self.assertIn("Discount", html)
        self.assertIn("Price", html)
        self.assertIn("Duration", html)
        self.assertIn("Created", html)

        # Test Add Plan
        post_resp = self.client.post("/plans/save", data={
            "name": "Test Ultra Shield",
            "vehicle": "Commercial",
            "mrp": "2000",
            "discount": "500",
            "duration": "1 Year"
        }, follow_redirects=True)
        self.assertEqual(post_resp.status_code, 200)
        self.assertIn("Test Ultra Shield", post_resp.data.decode("utf-8"))

    def test_08_promo_codes_page_and_usage(self):
        response = self.client.get("/promo-codes")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Promotional Discount Engine", html)
        # Check required fields
        self.assertIn("Promo Code", html)
        self.assertIn("Promo Amount", html)
        self.assertIn("Minimum Plan Amount", html)
        self.assertIn("Final Amount", html)
        self.assertIn("Usage Limit", html)
        self.assertIn("Used Count", html)
        self.assertIn("Status", html)
        self.assertIn("Start Date", html)
        self.assertIn("End Date", html)
        self.assertIn("View Usage", html)

    def test_09_payment_details_page(self):
        response = self.client.get("/payments")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Billing & Payment Ledger", html)
        # Check required fields
        self.assertIn("Transaction ID", html)
        self.assertIn("Order ID", html)
        self.assertIn("User Name", html)
        self.assertIn("Phone", html)
        self.assertIn("Vehicle", html)
        self.assertIn("Type", html)
        self.assertIn("Plan ID", html)
        self.assertIn("Amount", html)
        self.assertIn("Status", html)
        self.assertIn("Date", html)

    def test_10_payment_settings_page(self):
        response = self.client.get("/payment-settings")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Payment Gateways & Controls", html)
        self.assertIn("Master Payment Checkout", html)
        self.assertIn("Instant QR Pay", html)
        self.assertIn("Razorpay Smart Checkout", html)

        # Test toggle update
        post_resp = self.client.post("/payment-settings/update", data={
            "enabled_master_gateway": "1",
            "mode_master_gateway": "Live",
            "mode_wallets": "Sandbox"
        }, follow_redirects=True)
        self.assertEqual(post_resp.status_code, 200)
        self.assertIn("Payment gateway configurations updated", post_resp.data.decode("utf-8"))

    def test_11_user_notifications_page(self):
        response = self.client.get("/notifications")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Emergency Incident & SOS Notifications", html)
        # Check all 15 required fields
        self.assertIn("S.No", html)
        self.assertIn("Notification Title", html)
        self.assertIn("Sender Name", html)
        self.assertIn("Sender Phone", html)
        self.assertIn("Contact Info", html)
        self.assertIn("Reg. Number", html)
        self.assertIn("Owner", html)
        self.assertIn("QR Code", html)
        self.assertIn("Contact Name", html)
        self.assertIn("Relation", html)
        self.assertIn("Primary 1", html)
        self.assertIn("Primary 2", html)
        self.assertIn("Primary 3", html)
        self.assertIn("Sender Image", html)
        self.assertIn("Sent At", html)

    def test_12_full_page_forms_and_details(self):
        screen_urls = [
            "/ads?form=create",
            f"/ads?form=edit&id={store.ads[0]['id']}",
            "/employees?form=create",
            f"/employees?form=edit&id={store.employees[0]['id']}",
            "/plans?form=create",
            f"/plans?form=edit&id={store.plans[0]['id']}",
            "/promo-codes?form=create",
            f"/promo-codes?form=edit&id={store.promo_codes[0]['id']}",
            f"/users?vehicles={store.users[0]['id']}",
            f"/vehicles?detail={store.vehicles[0]['id']}",
            f"/notifications?detail={store.notifications[0]['sno']}",
            f"/promo-codes/{store.promo_codes[0]['id']}/usage",
        ]

        for url in screen_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                html = response.data.decode("utf-8")
                self.assertNotIn("modal-backdrop", html)
                self.assertIn("Back to list", html)


if __name__ == "__main__":
    unittest.main()
