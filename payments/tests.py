import json
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from cards.models import Category, WeddingCard
from orders.models import Order

from .models import PaymentTransaction
from .services import PaymentService
from digital_videos.models import VideoProject, VideoTemplate


class PaymentModuleTests(TestCase):
    """Test suite for Payments app (Order settlement & Digital Video HD unlocks)."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="payer", password="password123")
        self.category = Category.objects.create(name="Royal", slug="royal-pay")
        self.card = WeddingCard.objects.create(
            name="Royal Card", slug="royal-card-pay", category=self.category, price=Decimal("20.00"), is_active=True
        )
        self.order = Order.objects.create(user=self.user, total=Decimal("2000.00"), status="pending")

        self.paid_tpl = VideoTemplate.objects.create(
            video_id=8801, title="Premium Palace Video", category="Royal", price=Decimal("399.00"), is_active=True
        )
        self.free_tpl = VideoTemplate.objects.create(
            video_id=8802, title="Free Celebration Video", category="Free Video Invitations", price=Decimal("0.00"), is_active=True
        )
        self.paid_project = VideoProject.objects.create(
            user=self.user, template=self.paid_tpl, title="Paid Project", is_watermarked=True
        )
        self.free_project = VideoProject.objects.create(
            user=self.user, template=self.free_tpl, title="Free Project", is_watermarked=True
        )

    def test_create_order_payment_records_transaction(self):
        tx = PaymentService.create_order_payment(self.user, self.order, gateway='demo', mark_paid=True)
        self.assertEqual(tx.purpose, 'card_order')
        self.assertEqual(tx.amount, Decimal('2000.00'))
        self.assertEqual(tx.status, 'paid')
        self.assertIn('Payment #', str(tx))

    def test_free_video_unlock_auto_marks_paid(self):
        tx = PaymentService.create_video_unlock_payment(self.user, self.free_project)
        self.assertEqual(tx.status, 'paid')
        self.free_project.refresh_from_db()
        self.assertFalse(self.free_project.is_watermarked)

    @override_settings(RAZORPAY_KEY_SECRET='test_razorpay_secret_key')
    def test_api_initiate_and_verify_video_unlock_payment(self):
        self.client.force_login(self.user)
        init_res = self.client.post(
            reverse('api_initiate_payment'),
            data=json.dumps({'video_project_id': self.paid_project.pk, 'gateway': 'razorpay'}),
            content_type='application/json',
        )
        self.assertEqual(init_res.status_code, 200)
        init_data = init_res.json()
        self.assertEqual(init_data['payment_status'], 'initiated')
        self.assertEqual(init_data['amount'], '399.00')

        self.paid_project.refresh_from_db()
        self.assertTrue(self.paid_project.is_watermarked)

        # Missing or forged signature must be rejected (SEC-081 / SEC-084)
        forged_res = self.client.post(
            reverse('api_verify_payment'),
            data=json.dumps({'transaction_id': init_data['transaction_id'], 'gateway_payment_id': 'fake_123'}),
            content_type='application/json',
        )
        self.assertEqual(forged_res.status_code, 403)
        self.paid_project.refresh_from_db()
        self.assertTrue(self.paid_project.is_watermarked)

        valid_sig = PaymentService.compute_signature(init_data['gateway_order_id'], 'pay_rzp_12345')
        verify_res = self.client.post(
            reverse('api_verify_payment'),
            data=json.dumps({
                'transaction_id': init_data['transaction_id'],
                'gateway_payment_id': 'pay_rzp_12345',
                'gateway_signature': valid_sig,
            }),
            content_type='application/json',
        )
        self.assertEqual(verify_res.status_code, 200)
        v_data = verify_res.json()
        self.assertEqual(v_data['payment_status'], 'paid')
        self.assertTrue(v_data['video_unlocked'])

        self.paid_project.refresh_from_db()
        self.assertFalse(self.paid_project.is_watermarked)

    def test_payment_api_blocks_idor_and_enforces_csrf(self):
        other_user = User.objects.create_user(username="attacker", password="password123")
        self.client.force_login(other_user)
        idor_res = self.client.post(
            reverse('api_initiate_payment'),
            data=json.dumps({'video_project_id': self.paid_project.pk}),
            content_type='application/json',
        )
        self.assertEqual(idor_res.status_code, 404)

        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        csrf_res = csrf_client.post(
            reverse('api_initiate_payment'),
            data=json.dumps({'video_project_id': self.paid_project.pk}),
            content_type='application/json',
        )
        self.assertEqual(csrf_res.status_code, 403)

    def test_payment_history_view(self):
        resp_anon = self.client.get(reverse('payment_history'))
        self.assertEqual(resp_anon.status_code, 302)

        PaymentService.create_order_payment(self.user, self.order)
        self.client.force_login(self.user)
        resp_auth = self.client.get(reverse('payment_history'))
        self.assertEqual(resp_auth.status_code, 200)
        self.assertTemplateUsed(resp_auth, 'payments/payment_history.html')
        self.assertContains(resp_auth, '2000.00')
