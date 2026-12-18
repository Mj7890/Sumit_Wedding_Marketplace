from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import EmailOTP


class EmailOTPModelTests(TestCase):
    """Test suite for EmailOTP model generation, uniqueness, and expiry logic."""

    def test_generate_otp_format_and_length(self):
        otp = EmailOTP.generate_otp("bride@example.com")
        self.assertEqual(len(otp), 6)
        self.assertTrue(otp.isdigit(), f"OTP '{otp}' must be numeric")

    def test_generate_otp_uniqueness_and_idempotence(self):
        otp1 = EmailOTP.generate_otp("test@example.com")
        first_record = EmailOTP.objects.get(email="test@example.com")
        self.assertEqual(first_record.otp, otp1)
        self.assertFalse(first_record.is_verified)

        first_record.is_verified = True
        first_record.save()

        otp2 = EmailOTP.generate_otp("test@example.com")
        self.assertEqual(EmailOTP.objects.filter(email="test@example.com").count(), 1)

        updated_record = EmailOTP.objects.get(email="test@example.com")
        self.assertEqual(updated_record.otp, otp2)
        self.assertFalse(updated_record.is_verified)

    def test_otp_expiry_logic(self):
        EmailOTP.generate_otp("expiry_check@example.com")
        record = EmailOTP.objects.get(email="expiry_check@example.com")
        self.assertFalse(record.is_expired())

        record.expires_at = timezone.now() - timedelta(seconds=1)
        record.save()
        self.assertTrue(record.is_expired())

    def test_email_otp_str_representation(self):
        EmailOTP.generate_otp("strtest@example.com")
        record = EmailOTP.objects.get(email="strtest@example.com")
        self.assertIn("strtest@example.com", str(record))
        self.assertIn(record.otp, str(record))
        self.assertIn("pending", str(record))

        record.is_verified = True
        record.save()
        self.assertIn("verified", str(record))


class AccountViewsTests(TestCase):
    """Tests for 3-step registration and authenticated customer dashboard."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="dashuser", password="password123")

    def test_dashboard_requires_login(self):
        resp = self.client.get(reverse("dashboard"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login/", resp.url)

    def test_dashboard_authenticated(self):
        self.client.force_login(self.user)
        resp = self.client.get(reverse("dashboard"))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "accounts/dashboard.html")
        self.assertIn("total_orders", resp.context)


class GoogleOAuthLoginTests(TestCase):
    """Tests for Google OAuth 2.0 login flow on login page."""

    def setUp(self):
        self.client = Client()

    def test_login_page_renders_google_button_with_next(self):
        resp = self.client.get(f"{reverse('login')}?next=/dashboard/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'id="googleLoginBtn"')
        self.assertContains(resp, '/auth/google/login/?next=%2Fdashboard%2F')
        self.assertContains(resp, 'Continue with Google')

    @override_settings(GOOGLE_OAUTH_CLIENT_ID="", GOOGLE_OAUTH_CLIENT_SECRET="")
    def test_google_login_unconfigured_redirects_safely(self):
        resp = self.client.get(reverse("google_login_start"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login/", resp.url)

    @override_settings(
        GOOGLE_OAUTH_CLIENT_ID="test-client-id",
        GOOGLE_OAUTH_CLIENT_SECRET="test-client-secret",
    )
    def test_google_login_start_and_callback_provisions_and_logs_in_user(self):
        start_resp = self.client.get(f"{reverse('google_login_start')}?next=/dashboard/", HTTP_HOST="127.0.0.1")
        self.assertEqual(start_resp.status_code, 302)
        self.assertTrue(start_resp.url.startswith("https://accounts.google.com/o/oauth2/v2/auth?"))
        state = self.client.session.get("google_oauth_state")
        self.assertTrue(state)

        fake_userinfo = {
            "email": "Riya.Sharma@example.com",
            "email_verified": True,
            "given_name": "Riya",
            "family_name": "Sharma",
        }
        with patch("accounts.views.exchange_google_code_for_userinfo", return_value=fake_userinfo):
            cb_resp = self.client.get(
                reverse("google_login_callback"),
                data={"code": "mock-auth-code", "state": state},
                HTTP_HOST="127.0.0.1",
            )

        self.assertRedirects(cb_resp, "/dashboard/")
        created_user = User.objects.get(email="riya.sharma@example.com")
        self.assertEqual(created_user.first_name, "Riya")
        self.assertFalse(created_user.has_usable_password())

    @override_settings(
        GOOGLE_OAUTH_CLIENT_ID="test-client-id",
        GOOGLE_OAUTH_CLIENT_SECRET="test-client-secret",
    )
    def test_google_callback_matches_existing_user_and_rejects_bad_state(self):
        existing = User.objects.create_user(username="meera", email="meera@example.com", password="secret123")
        self.client.get(reverse("google_login_start"), HTTP_HOST="127.0.0.1")

        bad_resp = self.client.get(
            reverse("google_login_callback"),
            data={"code": "abc", "state": "wrong-state"},
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(bad_resp.status_code, 302)
        self.assertIn("/login/", bad_resp.url)

        self.client.get(reverse("google_login_start"), HTTP_HOST="127.0.0.1")
        valid_state = self.client.session["google_oauth_state"]
        with patch(
            "accounts.views.exchange_google_code_for_userinfo",
            return_value={"email": "meera@example.com", "email_verified": True, "given_name": "Meera"},
        ):
            ok_resp = self.client.get(
                reverse("google_login_callback"),
                data={"code": "valid-code", "state": valid_state},
                HTTP_HOST="127.0.0.1",
            )
        self.assertRedirects(ok_resp, reverse("home"))
        existing.refresh_from_db()
        self.assertTrue(existing.check_password("secret123"))


class AuthVisibilityAndGlassmorphicLoginTests(TestCase):
    """Ensure only Login is shown while logged out and Login/Register use matching glassmorphic tabs."""

    def test_logged_out_visitor_sees_only_login_until_entering_login_page(self):
        home_resp = self.client.get(reverse("home"))
        self.assertEqual(home_resp.status_code, 200)
        home_html = home_resp.content.decode("utf-8")

        self.assertIn(f'href="{reverse("login")}"', home_html)
        self.assertNotIn(f'href="{reverse("register")}"', home_html)
        self.assertNotIn("✨ Register", home_html)

    def test_login_page_has_glassmorphic_card_and_adjacent_create_account_tab(self):
        login_resp = self.client.get(reverse("login"))
        self.assertEqual(login_resp.status_code, 200)
        login_html = login_resp.content.decode("utf-8")

        self.assertIn("backdrop-filter: blur(26px)", login_html)
        self.assertIn('id="signInTabLink"', login_html)
        self.assertIn('id="createAccountTabLink"', login_html)
        self.assertIn(f'href="{reverse("register")}"', login_html)
        self.assertIn("SIGN IN →", login_html)

        reg_resp = self.client.get(reverse("register_step1"))
        self.assertEqual(reg_resp.status_code, 200)
        reg_html = reg_resp.content.decode("utf-8")
        self.assertIn('class="auth-tab active" aria-current="page" id="createAccountTabLink"', reg_html)
        self.assertIn(f'href="{reverse("login")}" class="auth-tab" id="signInTabLink"', reg_html)
