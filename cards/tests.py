import os
from decimal import Decimal
from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import IntegrityError
from django.test import Client, TestCase
from django.urls import reverse

from .models import Category, WeddingCard, Review
from .services.card_scraper import WeddingCardScraper


class CategoryModelTests(TestCase):
    """Test suite for Category model."""

    def setUp(self):
        self.category = Category.objects.create(name="Luxury Velvet", slug="luxury-velvet")

    def test_category_string_representation(self):
        self.assertEqual(str(self.category), "Luxury Velvet")

    def test_category_slug_unique_constraint(self):
        with self.assertRaises(IntegrityError):
            Category.objects.create(name="Duplicate Slug", slug="luxury-velvet")

    def test_verbose_name_plural(self):
        self.assertEqual(Category._meta.verbose_name_plural, "Categories")


class WeddingCardModelTests(TestCase):
    """Test suite for WeddingCard model logic and properties."""

    def setUp(self):
        self.category = Category.objects.create(name="Royal Floral", slug="royal-floral")
        self.card = WeddingCard.objects.create(
            name="Imperial Gold Leaf",
            slug="imperial-gold-leaf",
            category=self.category,
            description="Exquisite gold foil with floral ornament",
            palette="gold",
            ornament="❦",
            price=Decimal("45.00"),
            is_featured=True,
            is_active=True,
        )
        self.user1 = User.objects.create_user(username="testuser1", password="password123")
        self.user2 = User.objects.create_user(username="testuser2", password="password123")

    def test_wedding_card_str(self):
        self.assertEqual(str(self.card), "Imperial Gold Leaf")

    def test_wedding_card_get_absolute_url(self):
        expected_url = reverse("card_detail", kwargs={"slug": self.card.slug})
        self.assertEqual(self.card.get_absolute_url(), expected_url)
        self.assertEqual(expected_url, "/card/imperial-gold-leaf/")

    def test_average_rating_without_reviews(self):
        self.assertEqual(self.card.average_rating, 0)

    def test_average_rating_with_single_review(self):
        Review.objects.create(card=self.card, user=self.user1, rating=5, comment="Magnificent!")
        self.assertEqual(self.card.average_rating, 5.0)

    def test_average_rating_with_multiple_reviews_rounded(self):
        Review.objects.create(card=self.card, user=self.user1, rating=5, comment="Love it")
        Review.objects.create(card=self.card, user=self.user2, rating=4, comment="Very nice")
        self.assertEqual(self.card.average_rating, 4.5)

        user3 = User.objects.create_user(username="testuser3", password="password123")
        Review.objects.create(card=self.card, user=user3, rating=4, comment="Good")
        self.assertEqual(self.card.average_rating, 4.3)


class CatalogViewsAndSearchTests(TestCase):
    """Test suite for marketplace, card_detail, customize_card, and search APIs."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="customer", password="password123")
        self.cat1 = Category.objects.create(name="Royal Floral", slug="royal-floral")
        self.cat2 = Category.objects.create(name="Modern Botanical", slug="modern-botanical")

        self.card1 = WeddingCard.objects.create(
            name="Imperial Gold Leaf",
            slug="imperial-gold-leaf",
            category=self.cat1,
            description="Lavish gold borders with rose motifs",
            palette="gold",
            price=Decimal("40.00"),
            is_featured=True,
            is_active=True,
        )
        self.card2 = WeddingCard.objects.create(
            name="Forest Elegance",
            slug="forest-elegance",
            category=self.cat2,
            description="Green leaves with rustic accents",
            palette="botanical",
            price=Decimal("25.00"),
            is_featured=False,
            is_active=True,
        )
        self.inactive_card = WeddingCard.objects.create(
            name="Archived Card",
            slug="archived-card",
            category=self.cat1,
            price=Decimal("30.00"),
            is_active=False,
        )

    def test_marketplace_view_unfiltered(self):
        response = self.client.get(reverse("marketplace"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/marketplace.html")
        self.assertEqual(response.context["cards"].count(), 2)
        self.assertContains(response, f'data-detail-url="{reverse("card_detail", kwargs={"slug": self.card1.slug})}"')

    def test_marketplace_filtering_by_category(self):
        response = self.client.get(reverse("marketplace"), {"category": "royal-floral"})
        self.assertEqual(response.status_code, 200)
        cards = response.context["cards"]
        self.assertEqual(cards.count(), 1)
        self.assertEqual(cards.first(), self.card1)

    def test_marketplace_filtering_by_palette(self):
        response = self.client.get(reverse("marketplace"), {"palette": "botanical"})
        self.assertEqual(response.status_code, 200)
        cards = response.context["cards"]
        self.assertEqual(cards.count(), 1)
        self.assertEqual(cards.first(), self.card2)

    def test_marketplace_search_query(self):
        response = self.client.get(reverse("marketplace"), {"q": "Lavish"})
        self.assertEqual(response.status_code, 200)
        cards = response.context["cards"]
        self.assertEqual(cards.count(), 1)
        self.assertEqual(cards.first(), self.card1)

    def test_marketplace_sorting(self):
        from orders.models import Order, OrderItem

        user2 = User.objects.create_user(username="reviewer2", password="password123")
        # Give card2 higher rating and an order so popular/top_rated put card2 first without duplicates
        Review.objects.create(card=self.card2, user=self.user, rating=5, comment="Awesome!")
        Review.objects.create(card=self.card2, user=user2, rating=5, comment="Stunning!")
        Review.objects.create(card=self.card1, user=self.user, rating=3, comment="Good")
        order = Order.objects.create(user=self.user, total=Decimal("2500.00"), status="confirmed")
        OrderItem.objects.create(order=order, card=self.card2, quantity=100, price=self.card2.price)

        resp_asc = self.client.get(reverse("marketplace"), {"sort": "price_asc"})
        self.assertEqual(resp_asc.status_code, 200)
        self.assertEqual(list(resp_asc.context["cards"])[0], self.card2)

        resp_desc = self.client.get(reverse("marketplace"), {"sort": "price_desc"})
        self.assertEqual(resp_desc.status_code, 200)
        self.assertEqual(list(resp_desc.context["cards"])[0], self.card1)

        resp_featured = self.client.get(reverse("marketplace"), {"sort": "featured"})
        self.assertEqual(list(resp_featured.context["cards"]), [self.card1, self.card2])

        resp_popular = self.client.get(reverse("marketplace"), {"sort": "popular"})
        self.assertEqual(list(resp_popular.context["cards"]), [self.card2, self.card1])

        resp_rated = self.client.get(reverse("marketplace"), {"sort": "top_rated"})
        self.assertEqual(list(resp_rated.context["cards"]), [self.card2, self.card1])

        resp_name_asc = self.client.get(reverse("marketplace"), {"sort": "name_asc"})
        self.assertEqual(list(resp_name_asc.context["cards"]), [self.card2, self.card1])  # Forest < Imperial

        resp_name_desc = self.client.get(reverse("marketplace"), {"sort": "name_desc"})
        self.assertEqual(list(resp_name_desc.context["cards"]), [self.card1, self.card2])

        resp_oldest = self.client.get(reverse("marketplace"), {"sort": "oldest"})
        self.assertEqual(list(resp_oldest.context["cards"]), [self.card1, self.card2])

        resp_feat_only = self.client.get(reverse("marketplace"), {"featured": "1"})
        self.assertEqual(list(resp_feat_only.context["cards"]), [self.card1])

        # UI controls present without legacy "All Prices" pill strip
        html = resp_featured.content.decode("utf-8")
        self.assertIn('id="marketplaceSortSelect"', html)
        self.assertIn('id="quickSortBar"', html)
        self.assertIn('id="advancedFiltersDrawer"', html)
        self.assertIn('id="paletteFilterSelect"', html)
        self.assertIn('id="budgetFilterSelect"', html)

    def test_marketplace_filtering_by_price_range(self):
        WeddingCard.objects.create(name="Pocket Shagun", slug="pocket-shagun", price=Decimal("10.00"), is_active=True)
        WeddingCard.objects.create(name="Royal Foil 75", slug="royal-foil-75", price=Decimal("75.00"), is_active=True)
        resp_low = self.client.get(reverse("marketplace"), {"max_price": "10"})
        self.assertEqual(resp_low.status_code, 200)
        self.assertEqual([c.slug for c in resp_low.context["cards"]], ["pocket-shagun"])

        resp_mid = self.client.get(reverse("marketplace"), {"min_price": "11", "max_price": "50"})
        self.assertEqual(resp_mid.status_code, 200)
        self.assertEqual({c.slug for c in resp_mid.context["cards"]}, {self.card1.slug, self.card2.slug})

        resp_high = self.client.get(reverse("marketplace"), {"min_price": "51", "max_price": "100"})
        self.assertEqual(resp_high.status_code, 200)
        self.assertEqual([c.slug for c in resp_high.context["cards"]], ["royal-foil-75"])

    def test_card_detail_view_success(self):
        response = self.client.get(reverse("card_detail", kwargs={"slug": self.card1.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/card_detail.html")
        self.assertEqual(response.context["card"], self.card1)
        self.assertIn("customization_form", response.context)
        self.assertIn("review_form", response.context)

    def test_card_detail_view_404_on_inactive_or_missing(self):
        self.assertEqual(self.client.get(reverse("card_detail", kwargs={"slug": "non-existent-card"})).status_code, 404)
        self.assertEqual(self.client.get(reverse("card_detail", kwargs={"slug": self.inactive_card.slug})).status_code, 404)

    def test_card_detail_post_review(self):
        from orders.models import Order, OrderItem

        self.client.login(username="customer", password="password123")
        # Non-purchaser cannot post a review (403) and form is hidden
        blocked_get = self.client.get(reverse("card_detail", kwargs={"slug": self.card1.slug}))
        self.assertContains(blocked_get, 'id="purchaseRequiredReviewNotice"')
        self.assertNotIn('id="starRatingPicker"', blocked_get.content.decode("utf-8"))

        blocked_post = self.client.post(
            reverse("card_detail", kwargs={"slug": self.card1.slug}),
            data={"review_submit": "1", "rating": 5, "comment": "Unverified review attempt"},
        )
        self.assertEqual(blocked_post.status_code, 403)
        self.assertFalse(Review.objects.filter(card=self.card1, user=self.user).exists())

        # Verified buyer can see the star picker and submit a review
        order = Order.objects.create(user=self.user, total=Decimal("4000.00"), status="confirmed")
        OrderItem.objects.create(order=order, card=self.card1, quantity=100, price=self.card1.price)

        buyer_get = self.client.get(reverse("card_detail", kwargs={"slug": self.card1.slug}))
        buyer_html = buyer_get.content.decode("utf-8")
        self.assertIn('id="starRatingPicker"', buyer_html)
        self.assertIn('id="reviewRatingInput"', buyer_html)
        self.assertNotIn('<select name="rating"', buyer_html)

        response = self.client.post(
            reverse("card_detail", kwargs={"slug": self.card1.slug}),
            data={"review_submit": "1", "rating": 5, "comment": "Outstanding design and paper quality!"},
        )
        self.assertRedirects(response, reverse("card_detail", kwargs={"slug": self.card1.slug}))
        self.assertTrue(Review.objects.filter(card=self.card1, user=self.user, rating=5).exists())

    def test_card_customization_calendar_pickers(self):
        self.client.force_login(self.user)
        c_res = self.client.get(reverse("customize_card", kwargs={"slug": self.card1.slug}))
        self.assertEqual(c_res.status_code, 200)
        self.assertContains(c_res, 'id="customizeCalendarPicker"')
        self.assertContains(c_res, 'openCustomizeCalendar()')

        d_res = self.client.get(reverse("card_detail", kwargs={"slug": self.card1.slug}))
        self.assertEqual(d_res.status_code, 200)
        self.assertContains(d_res, 'id="inp_date_cal"')
        self.assertContains(d_res, 'openCardDetailCalendar()')

    def test_search_suggestions_api_short_query(self):
        response = self.client.get(reverse("search_suggestions"), {"q": "r"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"results": []})

    def test_search_suggestions_api_matches(self):
        cat = Category.objects.create(name="Handmade Scroll", slug="handmade-scroll")
        WeddingCard.objects.create(
            name="Royal Scroll Velvet",
            slug="royal-scroll-velvet",
            category=cat,
            description="Traditional royal invitation scroll",
            palette="classic",
            price=Decimal("65.00"),
            is_active=True,
        )
        response = self.client.get(reverse("search_suggestions"), {"q": "Scroll"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data["results"]), 1)
        item = data["results"][0]
        self.assertEqual(item["name"], "Royal Scroll Velvet")
        self.assertEqual(item["slug"], "royal-scroll-velvet")
        self.assertEqual(item["price"], "65.00")
        self.assertEqual(item["category"], "Handmade Scroll")


class CardScraperAndExtractionTests(TestCase):
    """Test suite verifying multi-technique card scraping, image extraction, and carousel rendering."""

    def test_scraper_service_initialization(self):
        scraper = WeddingCardScraper()
        self.assertTrue(os.path.exists(scraper.media_dir))
        self.assertIn('User-Agent', scraper.HEADERS)

    def test_home_carousel_renders_with_real_card_images(self):
        cat = Category.objects.create(name="Royal Luxury", slug="royal-luxury-test")
        WeddingCard.objects.create(
            name="Imperial Jaipur Royal Card",
            slug="imperial-jaipur-royal-card-test",
            category=cat,
            price=Decimal("199.00"),
            image="card_images/template1.jpg",
            is_featured=True,
            is_active=True,
        )
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")
        self.assertIn("Imperial Jaipur Royal Card", content)
        self.assertIn("template1.jpg", content)
        self.assertIn("m3d-card-media", content)

    def test_extract_cards_command_execution(self):
        call_command('extract_cards', technique='api', limit=1, update_db=False)

    def test_card_detail_print_option_controls_and_blank_card_order(self):
        from orders.models import CartItem

        user = User.objects.create_user(username="printchoice_user", password="password123")
        card = WeddingCard.objects.create(
            name="Ganesh Ji Royal Card",
            slug="ganesh-ji-royal-card-test",
            price=Decimal("5.00"),
            is_active=True,
        )
        self.client.force_login(user)

        detail_resp = self.client.get(reverse("card_detail", kwargs={"slug": card.slug}))
        self.assertEqual(detail_resp.status_code, 200)
        html = detail_resp.content.decode("utf-8")
        self.assertIn("With Print", html)
        self.assertIn("Without Print", html)
        self.assertIn('id="detailQtyBlock"', html)
        self.assertIn('id="designOnlyNotice"', html)
        self.assertIn('id="customizeForSection"', html)
        self.assertIn('id="sideGroomBtn"', html)
        self.assertIn('id="sideBrideBtn"', html)
        self.assertIn('id="customDesignSideLink"', html)
        self.assertNotIn("Open Card Studio &amp; Cart", html)
        self.assertIn("primaryBtn.style.display = withPrint ? 'none' : 'inline-flex'", html)
        self.assertIn("qtyBlock.style.display = withPrint ? 'block' : 'none'", html)
        self.assertIn('id="productDescriptionSection"', html)
        self.assertIn('id="purchaseRequiredReviewNotice"', html)
        self.assertIn("Key Features", html)
        self.assertIn('id="legacyDetailTabsWrap" style="display:none;"', html)
        self.assertIn("selectPrintOption('without_print')", html)

        post_resp = self.client.post(
            reverse("card_detail", kwargs={"slug": card.slug}),
            data={"design_only_order": "1", "quantity": "1"},
        )
        self.assertRedirects(post_resp, reverse("cart"))
        ci = CartItem.objects.get(user=user, card=card, customization=None, is_design_only=True)
        self.assertEqual(ci.quantity, 1)
        self.assertEqual(ci.subtotal, Decimal("5.00"))
