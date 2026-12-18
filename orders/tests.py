from decimal import Decimal
from django.contrib.auth.models import User
from django.core import mail
from django.test import Client, TestCase
from django.urls import reverse

from cards.models import Category, WeddingCard
from payments.models import PaymentTransaction

from .models import CartItem, Order, PrinterCardOrder


class CartItemAndBatchRuleTests(TestCase):
    """Test suite for CartItem subtotal calculation and 100-unit batch constraint."""

    def setUp(self):
        self.user = User.objects.create_user(username="shopper", password="password123")
        self.client = Client()
        self.client.login(username="shopper", password="password123")

        self.category = Category.objects.create(name="Modern Botanical", slug="modern-botanical")
        self.card = WeddingCard.objects.create(
            name="Emerald Foliage",
            slug="emerald-foliage",
            category=self.category,
            price=Decimal("15.50"),
            is_active=True,
        )

    def test_cart_item_subtotal_computation(self):
        cart_item = CartItem.objects.create(user=self.user, card=self.card, quantity=100)
        self.assertEqual(cart_item.subtotal, Decimal("1550.00"))

        cart_item.quantity = 250
        cart_item.save()
        self.assertEqual(cart_item.subtotal, Decimal("3875.00"))

    def test_cart_item_str_representation(self):
        cart_item = CartItem.objects.create(user=self.user, card=self.card, quantity=100)
        self.assertEqual(str(cart_item), f"{self.user.username} – {self.card.name}")

    def test_customize_card_enforces_minimum_100_batch_rule(self):
        post_data = {
            "bride_name": "Aarohi",
            "groom_name": "Kabir",
            "wedding_date": "2026-12-15",
            "venue": "The Grand Palace",
            "font_choice": "cormorant",
            "card_style": "portrait",
            "palette": "botanical",
            "ornament": "❦",
            "quantity": 25,
        }
        response = self.client.post(reverse("customize_card", kwargs={"slug": self.card.slug}), data=post_data)
        self.assertRedirects(response, reverse("cart"))
        item = CartItem.objects.get(user=self.user, card=self.card)
        self.assertEqual(item.quantity, 100)

    def test_customize_card_accepts_valid_batch_quantity(self):
        post_data = {
            "bride_name": "Meera",
            "groom_name": "Dev",
            "wedding_date": "2026-11-20",
            "venue": "Lakeview Resort",
            "font_choice": "jost",
            "card_style": "landscape",
            "palette": "floral",
            "ornament": "❦",
            "quantity": 250,
        }
        response = self.client.post(reverse("customize_card", kwargs={"slug": self.card.slug}), data=post_data)
        self.assertRedirects(response, reverse("cart"))
        item = CartItem.objects.get(user=self.user, card=self.card)
        self.assertEqual(item.quantity, 250)

    def test_cart_view_update_quantity_enforces_minimum_100_batch(self):
        cart_item = CartItem.objects.create(user=self.user, card=self.card, quantity=150)
        response = self.client.post(reverse("cart"), data={
            "action": "update_qty",
            "item_id": cart_item.pk,
            "quantity": 40,
        })
        self.assertRedirects(response, reverse("cart"))
        cart_item.refresh_from_db()
        self.assertEqual(cart_item.quantity, 100)

    def test_checkout_auto_corrects_sub_100_quantity(self):
        cart_item = CartItem.objects.create(user=self.user, card=self.card, quantity=50)
        response = self.client.get(reverse("checkout"))
        self.assertEqual(response.status_code, 200)
        cart_item.refresh_from_db()
        self.assertEqual(cart_item.quantity, 100)
        self.assertEqual(response.context["total"], Decimal("1550.00"))


class CartAndCheckoutViewsTests(TestCase):
    """Test suite for cart and checkout order lifecycle."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="customer", password="password123")
        self.cat1 = Category.objects.create(name="Royal Floral", slug="royal-floral")
        self.cat2 = Category.objects.create(name="Modern Botanical", slug="modern-botanical")
        self.card1 = WeddingCard.objects.create(
            name="Imperial Gold Leaf", slug="imperial-gold-leaf", category=self.cat1, price=Decimal("40.00"), is_active=True
        )
        self.card2 = WeddingCard.objects.create(
            name="Forest Elegance", slug="forest-elegance", category=self.cat2, price=Decimal("25.00"), is_active=True
        )

    def test_cart_view_anonymous_redirect(self):
        response = self.client.get(reverse("cart"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_cart_view_authenticated(self):
        self.client.login(username="customer", password="password123")
        CartItem.objects.create(user=self.user, card=self.card1, quantity=100)
        response = self.client.get(reverse("cart"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "orders/cart.html")
        self.assertContains(response, "function stepQty(")
        self.assertContains(response, reverse("remove_from_cart", kwargs={"item_id": CartItem.objects.first().pk}))
        self.assertEqual(response.context["total"], Decimal("4000.00"))
        self.assertEqual(response.context["min_qty"], 100)

    def test_remove_from_cart_view(self):
        self.client.login(username="customer", password="password123")
        item = CartItem.objects.create(user=self.user, card=self.card1, quantity=100)
        get_resp = self.client.get(reverse("remove_from_cart", kwargs={"item_id": item.pk}))
        self.assertEqual(get_resp.status_code, 405)
        self.assertTrue(CartItem.objects.filter(pk=item.pk).exists())

        response = self.client.post(reverse("remove_from_cart", kwargs={"item_id": item.pk}))
        self.assertRedirects(response, reverse("cart"))
        self.assertFalse(CartItem.objects.filter(pk=item.pk).exists())

    def test_cart_qty_step_buttons_and_clear_cart(self):
        self.client.login(username="customer", password="password123")
        item = CartItem.objects.create(user=self.user, card=self.card1, quantity=100)

        inc_resp = self.client.post(
            reverse("cart"),
            data={"action": "update_qty", "item_id": item.pk, "qty_step": "50"},
        )
        self.assertRedirects(inc_resp, reverse("cart"))
        item.refresh_from_db()
        self.assertEqual(item.quantity, 150)

        dec_resp = self.client.post(
            reverse("cart"),
            data={"action": "update_qty", "item_id": item.pk, "qty_step": "-50"},
        )
        self.assertRedirects(dec_resp, reverse("cart"))
        item.refresh_from_db()
        self.assertEqual(item.quantity, 100)

        clr_resp = self.client.post(reverse("cart"), data={"action": "clear_cart"})
        self.assertRedirects(clr_resp, reverse("cart"))
        self.assertEqual(CartItem.objects.filter(user=self.user).count(), 0)

    def test_checkout_view_empty_cart_redirect(self):
        self.client.login(username="customer", password="password123")
        response = self.client.get(reverse("checkout"))
        self.assertRedirects(response, reverse("cart"))

    def test_checkout_view_success_and_order_creation(self):
        self.client.login(username="customer", password="password123")
        CartItem.objects.create(user=self.user, card=self.card1, quantity=100)
        CartItem.objects.create(user=self.user, card=self.card2, quantity=150)

        response_get = self.client.get(reverse("checkout"))
        self.assertEqual(response_get.status_code, 200)
        self.assertTemplateUsed(response_get, "orders/checkout.html")

        response_post = self.client.post(reverse("checkout"))
        self.assertEqual(response_post.status_code, 302)

        order = Order.objects.filter(user=self.user).latest("created_at")
        self.assertRedirects(response_post, reverse("order_detail", kwargs={"pk": order.pk}))
        self.assertEqual(order.status, "confirmed")
        self.assertEqual(order.total, Decimal("7750.00"))
        self.assertEqual(order.items.count(), 2)
        self.assertEqual(CartItem.objects.filter(user=self.user).count(), 0)
        self.assertTrue(PaymentTransaction.objects.filter(order=order, status="paid").exists())

    def test_design_only_without_print_pays_only_design_price(self):
        self.client.login(username="customer", password="password123")
        item = CartItem.objects.create(
            user=self.user,
            card=self.card1,
            is_design_only=True,
            quantity=1,
        )
        self.assertEqual(item.subtotal, Decimal("40.00"))

        cart_resp = self.client.get(reverse("cart"))
        self.assertEqual(cart_resp.status_code, 200)
        self.assertEqual(cart_resp.context["total"], Decimal("40.00"))
        self.assertContains(cart_resp, "Design Only (Without Print)")

        # Attempting qty update does not bump design-only item to 100
        self.client.post(
            reverse("cart"),
            data={"action": "update_qty", "item_id": item.pk, "qty_step": "50"},
        )
        item.refresh_from_db()
        self.assertEqual(item.quantity, 1)

        checkout_get = self.client.get(reverse("checkout"))
        self.assertEqual(checkout_get.status_code, 200)
        self.assertEqual(checkout_get.context["total"], Decimal("40.00"))
        self.assertContains(checkout_get, "Design Only (Without Print)")

        checkout_post = self.client.post(reverse("checkout"))
        order = Order.objects.filter(user=self.user).latest("created_at")
        self.assertRedirects(checkout_post, reverse("order_detail", kwargs={"pk": order.pk}))
        self.assertEqual(order.total, Decimal("40.00"))
        order_item = order.items.get()
        self.assertTrue(order_item.is_design_only)
        self.assertEqual(order_item.quantity, 1)
        self.assertEqual(order_item.subtotal, Decimal("40.00"))


class PrinterCardWhatsAppAndEmailTests(TestCase):
    """Tests for submitting printer card detail forms and sending via WhatsApp or Email."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="printuser", email="bride@example.com", password="password123")
        self.form_payload = {
            "card_type": "bride",
            "primary_name": "Khushi",
            "primary_father_name": "Mr. Raj Verma",
            "primary_dada_name": "Late Mr. Raja",
            "primary_address": "Indrapuri Ashram Road Loni Gzb",
            "secondary_name": "Rajesh",
            "secondary_father_name": "Manish",
            "secondary_address": "Raj Nagar",
            "shaadi_date": "26/01/2027",
            "vivah_sthal": "Pal Marriage Home",
            "phone": "9315705376",
        }

    def test_printer_form_whatsapp_submit_and_success_links(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("printer_card_form"),
            data={**self.form_payload, "submit_action": "whatsapp"},
        )
        order = PrinterCardOrder.objects.get(primary_name="Khushi")
        expected_url = f"{reverse('printer_card_success', kwargs={'pk': order.pk})}?channel=whatsapp"
        self.assertRedirects(response, expected_url)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Khushi", mail.outbox[0].body)
        self.assertIn("bride@example.com", mail.outbox[0].to)

        success_resp = self.client.get(expected_url)
        self.assertEqual(success_resp.status_code, 200)
        self.assertContains(success_resp, "https://wa.me/919315705376?text=")
        self.assertContains(success_resp, reverse("printer_card_send_email", kwargs={"pk": order.pk}))
        self.assertContains(success_resp, "mailto:info@artsbygraphic.com")

    def test_printer_success_send_email_endpoint(self):
        self.client.force_login(self.user)
        order = PrinterCardOrder.objects.create(user=self.user, **self.form_payload)
        mail.outbox.clear()

        resp = self.client.post(
            reverse("printer_card_send_email", kwargs={"pk": order.pk}),
            data={"recipient_email": "family@example.com"},
        )
        expected_url = f"{reverse('printer_card_success', kwargs={'pk': order.pk})}?channel=email"
        self.assertRedirects(resp, expected_url)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("info@artsbygraphic.com", mail.outbox[0].to)
        self.assertIn("family@example.com", mail.outbox[0].to)
        self.assertIn("Rajesh", mail.outbox[0].body)

    def test_printer_form_renders_whatsapp_and_email_buttons(self):
        resp = self.client.get(reverse("printer_card_form"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'name="submit_action" value="whatsapp"')
        self.assertContains(resp, 'name="submit_action" value="email"')
        self.assertContains(resp, 'name="submit_action" value="save"')
