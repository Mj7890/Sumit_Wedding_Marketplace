import os
import io
import json
from decimal import Decimal
from datetime import timedelta
from PIL import Image
from django.conf import settings
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import IntegrityError

from .models import (
    Category,
    WeddingCard,
    Review,
    Customization,
    CartItem,
    Order,
    OrderItem,
    EmailOTP,
    VideoTemplate,
    VideoProject,
    PrinterCardOrder,
    GuestRSVP,
)
from cards.services.video_engine import VideoInvitationEngine


class CategoryModelTests(TestCase):
    """Test suite for Category model."""

    def setUp(self):
        self.category = Category.objects.create(name="Luxury Velvet", slug="luxury-velvet")

    def test_category_string_representation(self):
        """__str__ should return the category name."""
        self.assertEqual(str(self.category), "Luxury Velvet")

    def test_category_slug_unique_constraint(self):
        """Slug must be unique across categories."""
        with self.assertRaises(IntegrityError):
            Category.objects.create(name="Duplicate Slug", slug="luxury-velvet")

    def test_verbose_name_plural(self):
        """Category model verbose name plural must be 'Categories'."""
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
        """__str__ should return the card name."""
        self.assertEqual(str(self.card), "Imperial Gold Leaf")

    def test_wedding_card_get_absolute_url(self):
        """get_absolute_url should reverse to the card_detail route."""
        expected_url = reverse("card_detail", kwargs={"slug": self.card.slug})
        self.assertEqual(self.card.get_absolute_url(), expected_url)
        self.assertEqual(expected_url, "/card/imperial-gold-leaf/")

    def test_average_rating_without_reviews(self):
        """When there are no reviews, average_rating should return 0."""
        self.assertEqual(self.card.average_rating, 0)

    def test_average_rating_with_single_review(self):
        """average_rating should match single review's rating."""
        Review.objects.create(card=self.card, user=self.user1, rating=5, comment="Magnificent!")
        self.assertEqual(self.card.average_rating, 5.0)

    def test_average_rating_with_multiple_reviews_rounded(self):
        """average_rating should correctly average and round to 1 decimal place."""
        Review.objects.create(card=self.card, user=self.user1, rating=5, comment="Love it")
        Review.objects.create(card=self.card, user=self.user2, rating=4, comment="Very nice")
        # (5 + 4) / 2 = 4.5
        self.assertEqual(self.card.average_rating, 4.5)

        user3 = User.objects.create_user(username="testuser3", password="password123")
        Review.objects.create(card=self.card, user=user3, rating=4, comment="Good")
        # (5 + 4 + 4) / 3 = 4.3333... -> 4.3
        self.assertEqual(self.card.average_rating, 4.3)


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
        """CartItem.subtotal must compute card.price * quantity correctly."""
        cart_item = CartItem.objects.create(
            user=self.user,
            card=self.card,
            quantity=100,
        )
        self.assertEqual(cart_item.subtotal, Decimal("1550.00"))

        cart_item.quantity = 250
        cart_item.save()
        self.assertEqual(cart_item.subtotal, Decimal("3875.00"))

    def test_cart_item_str_representation(self):
        """CartItem.__str__ should format user username and card name."""
        cart_item = CartItem.objects.create(user=self.user, card=self.card, quantity=100)
        self.assertEqual(str(cart_item), f"{self.user.username} – {self.card.name}")

    def test_customize_card_enforces_minimum_100_batch_rule(self):
        """Adding a card with quantity < 100 via customize_card must force quantity to 100."""
        post_data = {
            "bride_name": "Aarohi",
            "groom_name": "Kabir",
            "wedding_date": "2026-12-15",
            "venue": "The Grand Palace",
            "font_choice": "cormorant",
            "card_style": "portrait",
            "palette": "botanical",
            "ornament": "❦",
            "quantity": 25,  # Below minimum batch of 100
        }
        response = self.client.post(
            reverse("customize_card", kwargs={"slug": self.card.slug}),
            data=post_data,
        )
        self.assertRedirects(response, reverse("cart"))

        item = CartItem.objects.get(user=self.user, card=self.card)
        self.assertEqual(item.quantity, 100, "Quantity should be forced to minimum 100 units")

    def test_customize_card_accepts_valid_batch_quantity(self):
        """Adding a card with quantity >= 100 should keep the specified quantity."""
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
        response = self.client.post(
            reverse("customize_card", kwargs={"slug": self.card.slug}),
            data=post_data,
        )
        self.assertRedirects(response, reverse("cart"))

        item = CartItem.objects.get(user=self.user, card=self.card)
        self.assertEqual(item.quantity, 250)

    def test_cart_view_update_quantity_enforces_minimum_100_batch(self):
        """Updating quantity in cart to less than 100 must clamp to 100."""
        cart_item = CartItem.objects.create(user=self.user, card=self.card, quantity=150)

        response = self.client.post(reverse("cart"), data={
            "action": "update_qty",
            "item_id": cart_item.pk,
            "quantity": 40,  # Below minimum
        })
        self.assertRedirects(response, reverse("cart"))

        cart_item.refresh_from_db()
        self.assertEqual(cart_item.quantity, 100)

    def test_checkout_auto_corrects_sub_100_quantity(self):
        """Checkout view must auto-correct any cart item below 100 to 100."""
        # Directly insert item with quantity below 100
        cart_item = CartItem.objects.create(user=self.user, card=self.card, quantity=50)

        response = self.client.get(reverse("checkout"))
        self.assertEqual(response.status_code, 200)

        cart_item.refresh_from_db()
        self.assertEqual(cart_item.quantity, 100)
        self.assertEqual(response.context["total"], Decimal("1550.00"))


class EmailOTPModelTests(TestCase):
    """Test suite for EmailOTP model generation, uniqueness, and expiry logic."""

    def test_generate_otp_format_and_length(self):
        """generate_otp should return a 6-digit numeric string."""
        otp = EmailOTP.generate_otp("bride@example.com")
        self.assertEqual(len(otp), 6)
        self.assertTrue(otp.isdigit(), f"OTP '{otp}' must be numeric")

    def test_generate_otp_uniqueness_and_idempotence(self):
        """Regenerating OTP for the same email must update the existing record."""
        otp1 = EmailOTP.generate_otp("test@example.com")
        first_record = EmailOTP.objects.get(email="test@example.com")
        self.assertEqual(first_record.otp, otp1)
        self.assertFalse(first_record.is_verified)

        # Mark verified, then re-generate
        first_record.is_verified = True
        first_record.save()

        otp2 = EmailOTP.generate_otp("test@example.com")
        self.assertEqual(EmailOTP.objects.filter(email="test@example.com").count(), 1)

        updated_record = EmailOTP.objects.get(email="test@example.com")
        self.assertEqual(updated_record.otp, otp2)
        # Should reset verified status to False on new OTP request
        self.assertFalse(updated_record.is_verified)

    def test_otp_expiry_logic(self):
        """Newly created OTP should not be expired; past expires_at should be expired."""
        EmailOTP.generate_otp("expiry_check@example.com")
        record = EmailOTP.objects.get(email="expiry_check@example.com")

        # Newly generated OTP (expires in 10 minutes)
        self.assertFalse(record.is_expired())

        # Simulate expiration
        record.expires_at = timezone.now() - timedelta(seconds=1)
        record.save()
        self.assertTrue(record.is_expired())

    def test_email_otp_str_representation(self):
        """__str__ should contain email, otp, and verification status."""
        EmailOTP.generate_otp("strtest@example.com")
        record = EmailOTP.objects.get(email="strtest@example.com")
        self.assertIn("strtest@example.com", str(record))
        self.assertIn(record.otp, str(record))
        self.assertIn("pending", str(record))

        record.is_verified = True
        record.save()
        self.assertIn("verified", str(record))


class VideoTemplateAndProjectModelTests(TestCase):
    """Test suite for VideoTemplate and VideoProject models and computed properties."""

    def setUp(self):
        self.raw_template_data = {
            "templateId": 101,
            "clips": [
                {"clipId": 1, "clipDuration": 5, "title": "Intro Scene"},
                {"clipId": 2, "clipDuration": 8, "title": "Groom & Bride Intro"},
                {"clipId": 3, "clipDuration": 6, "title": "Wedding Details"},
            ]
        }
        self.template = VideoTemplate.objects.create(
            video_id=101,
            title="Royal Rajasthani Palace",
            category="Traditional",
            description="Opulent animation with palace backgrounds",
            price=Decimal("499.00"),
            raw_json=self.raw_template_data,
            is_active=True,
            is_featured=True,
        )
        self.user = User.objects.create_user(username="video_creator", password="password123")

    def test_video_template_str(self):
        """__str__ should return title and video ID."""
        self.assertEqual(str(self.template), "Royal Rajasthani Palace (ID: 101)")

    def test_video_template_clips_count(self):
        """clips_count property should return the exact number of clips in raw_json."""
        self.assertEqual(self.template.clips_count, 3)

    def test_video_template_total_duration(self):
        """total_duration property should sum clip durations across all clips."""
        # 5 + 8 + 6 = 19
        self.assertEqual(self.template.total_duration, 19)

    def test_video_template_empty_clips_handling(self):
        """When raw_json has empty clips or invalid data, properties should return 0."""
        empty_template = VideoTemplate.objects.create(
            video_id=102,
            title="Empty Template",
            category="Minimal",
            raw_json={"clips": []},
        )
        self.assertEqual(empty_template.clips_count, 0)
        self.assertEqual(empty_template.total_duration, 0)

        # raw_json is empty dict
        empty_template.raw_json = {}
        empty_template.save()
        self.assertEqual(empty_template.clips_count, 0)
        self.assertEqual(empty_template.total_duration, 0)

    def test_video_project_creation_and_defaults(self):
        """VideoProject should initialize with draft status and watermarked flag."""
        project = VideoProject.objects.create(
            user=self.user,
            template=self.template,
            title="Aarav & Diya Wedding Invitation",
            bride_name="Diya",
            groom_name="Aarav",
            wedding_date="2026-12-28",
            venue="Udaivilas, Udaipur",
        )
        self.assertEqual(project.status, "draft")
        self.assertTrue(project.is_watermarked)
        self.assertEqual(str(project), f"Video Project #{project.pk} - Royal Rajasthani Palace")


class ViewEndpointsTests(TestCase):
    """Test suite for core views (home, marketplace, card_detail, cart, checkout, video_catalog, video_studio, design_system)."""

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

        self.video_template = VideoTemplate.objects.create(
            video_id=201,
            title="Cinematic Golden Mandap",
            category="Luxury",
            description="Grand cinematic mandap scene",
            price=Decimal("599.00"),
            raw_json={"clips": [{"clipId": 1, "clipDuration": 10}]},
            is_active=True,
        )

    def test_home_view(self):
        """Home view should return HTTP 200, use home.html, and pass featured cards and categories."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/home.html")
        self.assertIn("featured_cards", response.context)
        self.assertIn("categories", response.context)
        self.assertIn("total_cards", response.context)
        self.assertEqual(response.context["total_cards"], 2)  # only active cards

    def test_home_modern_3d_carousel_rendering(self):
        """Home view renders the Modern 3D Luxury Invitation Carousel container and interactive elements."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("carousel_cards", response.context)
        self.assertEqual(len(response.context["carousel_cards"]), 2)

        # Check Modern 3D Carousel container and stage in rendered HTML
        content = response.content.decode("utf-8")
        self.assertIn('id="modern3dStage"', content)
        self.assertIn('id="m3dTrack"', content)
        self.assertIn('class="m3d-card is-active"', content)
        self.assertIn('data-title="Imperial Gold Leaf"', content)
        self.assertIn('data-price="₹40.00"', content)
        self.assertIn('id="m3dPrev"', content)
        self.assertIn('id="m3dNext"', content)

    def test_white_auramorphic_and_theme_toggle_elements(self):
        """Base and Home views contain White Auramorphic default theme, Anti-FOUT script, and theme toggles."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        # Anti-FOUT script and theme attributes
        self.assertIn("abg_theme", content)
        self.assertIn('data-theme="light"', content)
        self.assertIn('data-theme="dark"', content)

        # Theme toggles in desktop nav and mobile drawer
        self.assertIn('id="themeToggleBtn"', content)
        self.assertIn('id="mobileThemeToggleBtn"', content)
        self.assertIn("toggleGlobalTheme()", content)

    def test_home_section1_3d_carousel_open_card_and_categories(self):
        """Home Section 1 features 3D Category filters, physical envelope flap, and open-card 3D folio modal."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        # Category Filter Pills above 3D Carousel
        self.assertIn('id="m3dCatFilterBar"', content)
        self.assertIn('data-filter="all"', content)
        self.assertIn('data-filter="Royal Luxury"', content)

        # 3D Physical envelope flap and Open Invitation triggers
        self.assertIn('class="m3d-env-flap"', content)
        self.assertIn('m3d-open-card-btn', content)
        self.assertIn('id="m3dOpenActiveBtn"', content)

        # 3D Physical Unfolding Folio Stage / Modal
        self.assertIn('id="m3dFolioModal"', content)
        self.assertIn('m3d-unfolding-book', content)
        self.assertIn('m3d-folio-left-wing', content)
        self.assertIn('m3d-folio-right-wing', content)
        self.assertIn('id="folioCoupleNames"', content)
        self.assertIn('id="folioCustomizeBtn"', content)

    def test_home_section2_video_invitation_templates_gallery(self):
        """Home Section 2 features the 9:16 Video Invitation Templates Gallery and Preview Modal."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("video_templates", response.context)
        content = response.content.decode("utf-8")

        # Section 2 container and category pills
        self.assertIn('id="videoGallery"', content)
        self.assertIn('id="videoCatFilters"', content)
        self.assertIn('id="videoCardsGrid"', content)

        # Video Preview Modal Dialog and Player
        self.assertIn('id="videoPreviewModal"', content)
        self.assertIn('id="modalVideoPlayer"', content)
        self.assertIn('id="modalCustomizeLink"', content)
        self.assertIn("openVideoPreviewModal", content)

    def test_fresh_white_and_pink_theme_tokens_and_poppins_font(self):
        """Home page loads the Poppins font, Three.js 3D WebGL script, and Fresh White & Pink theme tokens."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        # Poppins Font from reference Fonts.txt & Three.js 3D library
        self.assertIn("family=Poppins", content)
        self.assertIn("three.min.js", content)

        # Fresh White & Pink Theme tokens
        self.assertIn("--pink-primary: #ec4899;", content)
        self.assertIn("--pink-light: #fbcfe8;", content)
        self.assertIn("--pink-soft: #fdf2f8;", content)
        self.assertIn("--pink-deep: #be185d;", content)
        self.assertIn("--pink-glow:", content)

    def test_landing_page_split_hero_and_3d_model_composition(self):
        """Landing page features the 2022 gradient reference split-hero layout and interactive Three.js 3D model."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        # 2022 Reference Split Grid layout
        self.assertIn('id="heroSplitGrid"', content)
        self.assertIn('class="hero-content-col"', content)
        self.assertIn('class="hero-3d-col"', content)
        self.assertIn('class="hero-eyebrow-pill"', content)
        self.assertIn('class="pink-gradient-text"', content)

        # Interactive CTAs and secondary pills
        self.assertIn('id="heroBrowseCollectionBtn"', content)
        self.assertIn('id="heroWatchVideoBtn"', content)
        self.assertIn("hbtn-split-primary", content)
        self.assertIn("hbtn-split-video", content)
        self.assertIn("hbtn-sec-pill", content)

        # Three.js 3D Model Stage, Canvas, and Interactive Overlays
        self.assertIn('id="hero3dContainer"', content)
        self.assertIn('id="hero3dCanvas"', content)
        self.assertIn('id="h3dOpenCardBtn"', content)
        self.assertIn('id="h3dResetBtn"', content)
        self.assertIn('id="h3dToggleBtn"', content)
        self.assertIn('id="h3dOrbitBtn"', content)
        self.assertIn('id="h3dCardHint"', content)
        self.assertIn("initHero3DWebGL", content)
        self.assertIn("toggleCardOpen", content)
        self.assertIn("buildFrontCoverTexture", content)
        self.assertIn("buildInsideLeftTexture", content)
        self.assertIn("buildInsideRightTexture", content)
        self.assertIn("hingeGroup", content)

    def test_all_buttons_match_fresh_white_and_pink_theme(self):
        """All buttons across navigation, hero, 3D carousel, video gallery, and forms match the fresh white & pink theme."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        # Global buttons in base.html match theme
        self.assertIn(".btn-crimson, .btn-primary", content)
        self.assertIn("linear-gradient(135deg, #ec4899 0%, #db2777 45%, #be185d 100%)", content)
        self.assertIn(".btn-register", content)
        self.assertIn(".btn-outline", content)

        # 3D Carousel & Section 1 buttons match theme
        self.assertIn(".m3d-cat-pill:hover, .m3d-cat-pill.active", content)
        self.assertIn(".m3d-open-card-btn", content)
        self.assertIn(".m3d-dot.active", content)
        self.assertIn("linear-gradient(135deg, #f472b6, #ec4899)", content)

        # Video gallery buttons match theme
        self.assertIn(".vcat-pill:hover, .vcat-pill.active", content)
        self.assertIn(".btn-video-preview", content)
        self.assertIn(".btn-video-studio", content)
        self.assertIn(".video-play-disc", content)

        # Hero & 3D Stage action buttons match theme
        self.assertIn("hbtn-split-primary", content)
        self.assertIn("hbtn-split-video", content)
        self.assertIn("h3d-primary-btn", content)

    def test_marketplace_view_unfiltered(self):
        """Marketplace view should return HTTP 200 and list active cards."""
        response = self.client.get(reverse("marketplace"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/marketplace.html")
        cards = response.context["cards"]
        self.assertEqual(cards.count(), 2)

    def test_marketplace_filtering_by_category(self):
        """Marketplace should filter cards by category slug."""
        response = self.client.get(reverse("marketplace"), {"category": "royal-floral"})
        self.assertEqual(response.status_code, 200)
        cards = response.context["cards"]
        self.assertEqual(cards.count(), 1)
        self.assertEqual(cards.first(), self.card1)

    def test_marketplace_filtering_by_palette(self):
        """Marketplace should filter cards by color palette."""
        response = self.client.get(reverse("marketplace"), {"palette": "botanical"})
        self.assertEqual(response.status_code, 200)
        cards = response.context["cards"]
        self.assertEqual(cards.count(), 1)
        self.assertEqual(cards.first(), self.card2)

    def test_marketplace_search_query(self):
        """Marketplace should filter cards matching search keyword in name or description."""
        response = self.client.get(reverse("marketplace"), {"q": "Lavish"})
        self.assertEqual(response.status_code, 200)
        cards = response.context["cards"]
        self.assertEqual(cards.count(), 1)
        self.assertEqual(cards.first(), self.card1)

    def test_marketplace_sorting(self):
        """Marketplace should support price ascending and descending sort."""
        resp_asc = self.client.get(reverse("marketplace"), {"sort": "price_asc"})
        self.assertEqual(resp_asc.status_code, 200)
        cards_asc = list(resp_asc.context["cards"])
        self.assertEqual(cards_asc[0], self.card2)  # 25.00 before 40.00

        resp_desc = self.client.get(reverse("marketplace"), {"sort": "price_desc"})
        self.assertEqual(resp_desc.status_code, 200)
        cards_desc = list(resp_desc.context["cards"])
        self.assertEqual(cards_desc[0], self.card1)  # 40.00 before 25.00

    def test_card_detail_view_success(self):
        """Active card detail view should return HTTP 200 with card context."""
        response = self.client.get(reverse("card_detail", kwargs={"slug": self.card1.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/card_detail.html")
        self.assertEqual(response.context["card"], self.card1)
        self.assertIn("customization_form", response.context)
        self.assertIn("review_form", response.context)

    def test_card_detail_view_404_on_inactive_or_missing(self):
        """Inactive cards or missing slugs should return HTTP 404."""
        resp_missing = self.client.get(reverse("card_detail", kwargs={"slug": "non-existent-card"}))
        self.assertEqual(resp_missing.status_code, 404)

        resp_inactive = self.client.get(reverse("card_detail", kwargs={"slug": self.inactive_card.slug}))
        self.assertEqual(resp_inactive.status_code, 404)

    def test_card_detail_post_review(self):
        """Authenticated users can post reviews on card_detail."""
        self.client.login(username="customer", password="password123")
        response = self.client.post(
            reverse("card_detail", kwargs={"slug": self.card1.slug}),
            data={"review_submit": "1", "rating": 5, "comment": "Outstanding design and paper quality!"},
        )
        self.assertRedirects(response, reverse("card_detail", kwargs={"slug": self.card1.slug}))
        self.assertTrue(Review.objects.filter(card=self.card1, user=self.user, rating=5).exists())

    def test_cart_view_anonymous_redirect(self):
        """Anonymous users attempting to access cart should be redirected to login."""
        response = self.client.get(reverse("cart"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_cart_view_authenticated(self):
        """Authenticated users can view their cart items and calculated subtotal."""
        self.client.login(username="customer", password="password123")
        CartItem.objects.create(user=self.user, card=self.card1, quantity=100)

        response = self.client.get(reverse("cart"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/cart.html")
        self.assertEqual(response.context["total"], Decimal("4000.00"))
        self.assertEqual(response.context["min_qty"], 100)

    def test_remove_from_cart_view(self):
        """Authenticated users can remove an item from their cart."""
        self.client.login(username="customer", password="password123")
        item = CartItem.objects.create(user=self.user, card=self.card1, quantity=100)

        response = self.client.get(reverse("remove_from_cart", kwargs={"item_id": item.pk}))
        self.assertRedirects(response, reverse("cart"))
        self.assertFalse(CartItem.objects.filter(pk=item.pk).exists())

    def test_checkout_view_empty_cart_redirect(self):
        """Checkout with an empty cart should redirect back to cart."""
        self.client.login(username="customer", password="password123")
        response = self.client.get(reverse("checkout"))
        self.assertRedirects(response, reverse("cart"))

    def test_checkout_view_success_and_order_creation(self):
        """Checkout POST creates Order and OrderItems, then clears the cart."""
        self.client.login(username="customer", password="password123")
        CartItem.objects.create(user=self.user, card=self.card1, quantity=100)
        CartItem.objects.create(user=self.user, card=self.card2, quantity=150)

        # GET checkout displays summary
        response_get = self.client.get(reverse("checkout"))
        self.assertEqual(response_get.status_code, 200)
        self.assertTemplateUsed(response_get, "cards/checkout.html")

        # POST checkout creates order
        response_post = self.client.post(reverse("checkout"))
        self.assertEqual(response_post.status_code, 302)

        order = Order.objects.filter(user=self.user).latest("created_at")
        self.assertRedirects(response_post, reverse("order_detail", kwargs={"pk": order.pk}))
        self.assertEqual(order.status, "confirmed")
        # 100 * 40.00 + 150 * 25.00 = 4000.00 + 3750.00 = 7750.00
        self.assertEqual(order.total, Decimal("7750.00"))
        self.assertEqual(order.items.count(), 2)

        # Cart should now be empty
        self.assertEqual(CartItem.objects.filter(user=self.user).count(), 0)

    def test_video_catalog_view(self):
        """video_catalog view should return HTTP 200 and list active video templates."""
        response = self.client.get(reverse("video_catalog"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/video_catalog.html")
        self.assertIn("templates", response.context)
        self.assertEqual(len(response.context["templates"]), 1)

    def test_video_studio_view_requires_login(self):
        """Unauthenticated access to video_studio view redirects to login page."""
        url = reverse("video_studio", kwargs={"video_id": self.video_template.video_id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_video_studio_view_success_authenticated(self):
        """video_studio view should return HTTP 200 for authenticated user and valid video_id."""
        self.client.force_login(self.user)
        response = self.client.get(reverse("video_studio", kwargs={"video_id": self.video_template.video_id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/video_studio.html")
        self.assertEqual(response.context["template"], self.video_template)
        self.assertIn("clips_json", response.context)
        self.assertIn("template_json", response.context)

    def test_video_studio_view_404_for_unknown_template(self):
        """video_studio view should return HTTP 404 for non-existent video_id when logged in."""
        self.client.force_login(self.user)
        response = self.client.get(reverse("video_studio", kwargs={"video_id": 99999}))
        self.assertEqual(response.status_code, 404)

    def test_design_system_view(self):
        """design_system showcase view should return HTTP 200."""
        response = self.client.get(reverse("design_system"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/design_system.html")


class APIEndpointsTests(TestCase):
    """Test suite for AJAX / JSON API endpoints."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="apiuser", password="password123")

        self.category = Category.objects.create(name="Handmade Scroll", slug="handmade-scroll")
        self.card = WeddingCard.objects.create(
            name="Royal Scroll Velvet",
            slug="royal-scroll-velvet",
            category=self.category,
            description="Traditional royal invitation scroll",
            palette="classic",
            price=Decimal("65.00"),
            is_active=True,
        )

        self.template = VideoTemplate.objects.create(
            video_id=301,
            title="Animated Vedic Ceremony",
            category="Vedic",
            price=Decimal("399.00"),
            preview_url="https://example.com/preview.mp4",
            raw_json={
                "clips": [
                    {"clipId": 1, "clipDuration": 6, "textElements": []}
                ]
            },
            is_active=True,
        )

    def test_search_suggestions_api_short_query(self):
        """Queries shorter than 2 characters must return empty list."""
        response = self.client.get(reverse("search_suggestions"), {"q": "r"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data, {"results": []})

    def test_search_suggestions_api_matches(self):
        """Queries with 2+ characters should return matching card objects."""
        response = self.client.get(reverse("search_suggestions"), {"q": "Scroll"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("results", data)
        self.assertEqual(len(data["results"]), 1)
        item = data["results"][0]
        self.assertEqual(item["name"], "Royal Scroll Velvet")
        self.assertEqual(item["slug"], "royal-scroll-velvet")
        self.assertEqual(item["price"], "65.00")
        self.assertEqual(item["category"], "Handmade Scroll")

    def test_api_save_video_project_non_post_rejected(self):
        """GET request to api_save_video_project must return HTTP 405 Method Not Allowed."""
        response = self.client.get(reverse("api_save_video_project"))
        self.assertEqual(response.status_code, 405)
        data = response.json()
        self.assertEqual(data["status"], "error")

    def test_api_save_video_project_requires_login(self):
        """Unauthenticated POST to api_save_video_project returns HTTP 401."""
        payload = {"video_id": self.template.video_id, "clips": []}
        response = self.client.post(
            reverse("api_save_video_project"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
        data = response.json()
        self.assertEqual(data["code"], "login_required")

    def test_api_save_video_project_creates_new_project(self):
        """POST with valid JSON saves a new VideoProject draft when authenticated."""
        self.client.force_login(self.user)
        payload = {
            "video_id": self.template.video_id,
            "bride_name": "Radhika",
            "groom_name": "Ananya",
            "wedding_date": "2026-11-25",
            "venue": "Jaipur City Palace",
            "clips": [
                {"clipId": 1, "clipDuration": 6, "userText": "Radhika weds Ananya"}
            ],
        }
        response = self.client.post(
            reverse("api_save_video_project"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertIn("project_id", data)

        project = VideoProject.objects.get(pk=data["project_id"])
        self.assertEqual(project.bride_name, "Radhika")
        self.assertEqual(project.groom_name, "Ananya")
        self.assertEqual(project.template, self.template)
        self.assertEqual(len(project.custom_clips_data), 1)

    def test_api_save_video_project_updates_existing_project(self):
        """POST with existing project_id updates the existing VideoProject when authenticated."""
        self.client.force_login(self.user)
        project = VideoProject.objects.create(
            template=self.template,
            bride_name="Original Bride",
            groom_name="Original Groom",
            status="draft",
        )
        update_payload = {
            "video_id": self.template.video_id,
            "project_id": project.pk,
            "bride_name": "Updated Bride",
            "groom_name": "Updated Groom",
            "wedding_date": "2026-12-01",
            "venue": "Royal Orchid",
            "clips": [{"clipId": 1, "clipDuration": 6, "text": "Updated"}],
        }
        response = self.client.post(
            reverse("api_save_video_project"),
            data=json.dumps(update_payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["project_id"], project.pk)

        project.refresh_from_db()
        self.assertEqual(project.bride_name, "Updated Bride")
        self.assertEqual(project.groom_name, "Updated Groom")
        self.assertEqual(project.venue, "Royal Orchid")

    def test_api_video_project_status_endpoint(self):
        """api_video_project_status should return JSON with status, is_watermarked, video_url."""
        project = VideoProject.objects.create(
            template=self.template,
            title="Custom Status Test",
            status="completed",
            is_watermarked=True,
            rendered_video_url="https://example.com/rendered.mp4",
        )
        response = self.client.get(reverse("api_video_project_status", kwargs={"project_id": project.pk}))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "completed")
        self.assertTrue(data["is_watermarked"])
        self.assertEqual(data["video_url"], "https://example.com/rendered.mp4")
        self.assertEqual(data["title"], "Custom Status Test")

    def test_api_video_project_status_404(self):
        """Status endpoint should return HTTP 404 for nonexistent project_id."""
        response = self.client.get(reverse("api_video_project_status", kwargs={"project_id": 99999}))
        self.assertEqual(response.status_code, 404)

    def test_api_render_video_project_requires_login(self):
        """Unauthenticated POST to api_render_video_project returns HTTP 401."""
        project = VideoProject.objects.create(template=self.template, status="draft")
        response = self.client.post(
            reverse("api_render_video_project", kwargs={"project_id": project.pk}),
            data=json.dumps({"type": "draft"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
        data = response.json()
        self.assertEqual(data["code"], "login_required")

    def test_api_render_video_project(self):
        """api_render_video_project POST triggers rendering when authenticated."""
        self.client.force_login(self.user)
        project = VideoProject.objects.create(
            template=self.template,
            status="draft",
        )
        response = self.client.post(
            reverse("api_render_video_project", kwargs={"project_id": project.pk}),
            data=json.dumps({"type": "draft"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "processing")
        self.assertEqual(data["project_id"], project.pk)
        self.assertEqual(data["message"], "Rendering initiated")

        project.refresh_from_db()
        self.assertEqual(project.status, "processing")
        self.assertTrue(project.is_watermarked)


class VideoInvitationEngineTests(TestCase):
    """
    Comprehensive test suite for VideoInvitationEngine:
    - Text overlay generation with Pillow (1080x1920 RGBA).
    - Bride & groom circular face cutout overlay compositing.
    - Watermark application.
    - Master scene composite rendering.
    - Full synchronous render_project pipeline and media file creation on disk.
    - Asynchronous API render trigger and real-time status polling endpoints.
    """

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="enguser", password="password123")
        self.client.force_login(self.user)
        self.template = VideoTemplate.objects.create(
            video_id=901,
            title="Royal Rajasthani Wedding Video",
            category="Rajasthani Wedding",
            price=Decimal("499.00"),
            is_active=True,
            raw_json={
                "clips": [
                    {
                        "name": "Scene 1",
                        "clipDuration": 2,
                        "text": [
                            {
                                "name": "S1_T1",
                                "text": "Shree Ganeshay Namah",
                                "top": 400,
                                "left": 540,
                                "fontSize": 52,
                                "color": "#d4af37",
                                "textAlign": "center",
                            }
                        ],
                    }
                ]
            },
        )
        self.project = VideoProject.objects.create(
            template=self.template,
            title="Aarav & Diya Wedding Invitation",
            bride_name="Diya",
            groom_name="Aarav",
            wedding_date="November 28, 2026",
            venue="Udaivilas Palace, Udaipur",
            status="draft",
        )
        self.created_files = []

    def tearDown(self):
        for path in self.created_files:
            if os.path.exists(path):
                try:
                    os.remove(path)
                except Exception:
                    pass

    def test_text_overlay_generation_produces_1080x1920_rgba(self):
        """Verifies text overlay produces a 1080x1920 RGBA image with rendered text."""
        clip_data = {
            "textList": [
                {
                    "text": "Aarav weds Diya",
                    "top": 800,
                    "left": 540,
                    "fontSize": 60,
                    "color": "#ffffff",
                    "textAlign": "center",
                },
                {
                    "text": "November 28, 2026",
                    "top": 920,
                    "left": 540,
                    "fontSize": 40,
                    "color": "#ffd700",
                    "textAlign": "center",
                },
            ]
        }
        overlay = VideoInvitationEngine.render_text_overlay(clip_data, canvas_width=1080, canvas_height=1920)
        self.assertEqual(overlay.size, (1080, 1920))
        self.assertEqual(overlay.mode, "RGBA")

        # Verify that text was drawn (non-transparent pixels exist in alpha channel)
        alpha = overlay.split()[-1]
        extrema = alpha.getextrema()
        self.assertGreater(extrema[1], 0, "Overlay should contain rendered non-transparent pixels")

    def test_face_cutout_overlay_compositing(self):
        """Verifies circular face cutout overlay is composited at character coordinates."""
        face_img = Image.new("RGBA", (200, 200), (220, 160, 120, 255))
        face_path = os.path.join(settings.MEDIA_ROOT, "test_face_cutout.png")
        os.makedirs(os.path.dirname(face_path), exist_ok=True)
        face_img.save(face_path, "PNG")
        self.created_files.append(face_path)

        clip_data = {
            "characterList": [
                {
                    "role": "bride",
                    "left": 300,
                    "top": 600,
                    "width": 180,
                    "height": 180,
                    "rotate": 0,
                    "face_url": face_path,
                }
            ]
        }
        overlay = VideoInvitationEngine.render_face_cutout_overlay(
            clip_data,
            bride_face_url=face_path,
            canvas_width=1080,
            canvas_height=1920,
        )
        self.assertEqual(overlay.size, (1080, 1920))
        self.assertEqual(overlay.mode, "RGBA")

        alpha = overlay.split()[-1]
        extrema = alpha.getextrema()
        self.assertGreater(extrema[1], 0, "Face cutout overlay should contain visible pixels")

    def test_watermark_generator(self):
        """Verifies watermark modifies canvas and preserves 1080x1920 dimensions."""
        base_img = Image.new("RGB", (1080, 1920), (20, 25, 40))
        watermarked = VideoInvitationEngine.apply_watermark(base_img, "Arts By Graphic Preview")
        self.assertEqual(watermarked.size, (1080, 1920))
        self.assertNotEqual(base_img.tobytes(), watermarked.tobytes())

    def test_render_scene_composite_watermarked_and_clean(self):
        """Verifies render_scene_composite combines background, text, and watermark."""
        clip_data = {
            "clipDuration": 2,
            "textList": [
                {"text": "Grand Wedding Ceremony", "top": 500, "left": 540, "fontSize": 48, "color": "#d4af37"}
            ],
        }
        comp_watermarked = VideoInvitationEngine.render_scene_composite(
            clip_data, self.project, is_watermarked=True
        )
        self.assertEqual(comp_watermarked.size, (1080, 1920))

        comp_clean = VideoInvitationEngine.render_scene_composite(
            clip_data, self.project, is_watermarked=False
        )
        self.assertEqual(comp_clean.size, (1080, 1920))

    def test_render_project_synchronous_flow_and_disk_file_existence(self):
        """
        Full render pipeline test:
        - Project transitions from draft -> processing -> completed.
        - Video file saved to disk in media/rendered_videos/project_{id}.mp4.
        - Output file exists and is non-empty.
        """
        self.project.custom_clips_data = [
            {
                "name": "Scene 1",
                "clipDuration": 1,
                "textList": [
                    {"text": "Aarav & Diya", "top": 900, "left": 540, "fontSize": 56, "color": "#d4af37"}
                ],
            }
        ]
        self.project.save()

        expected_file = os.path.join(settings.MEDIA_ROOT, "rendered_videos", f"project_{self.project.pk}.mp4")
        self.created_files.append(expected_file)

        output_path = VideoInvitationEngine.render_project(self.project.pk, order_type="draft")
        self.assertEqual(output_path, expected_file)

        self.project.refresh_from_db()
        self.assertEqual(self.project.status, "completed")
        self.assertEqual(self.project.render_stage, "completed")
        self.assertEqual(self.project.render_progress, 100)
        self.assertTrue(self.project.is_watermarked)
        self.assertEqual(self.project.rendered_video_url, f"/media/rendered_videos/project_{self.project.pk}.mp4")

        self.assertTrue(os.path.exists(expected_file), f"Rendered video must exist at {expected_file}")
        self.assertGreater(os.path.getsize(expected_file), 0, "Rendered video file must not be empty")

    def test_api_render_video_project_endpoint(self):
        """api_render_video_project endpoint initiates async render with JSON response."""
        response = self.client.post(
            reverse("api_render_video_project", kwargs={"project_id": self.project.pk}),
            data=json.dumps({"type": "draft"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "processing")
        self.assertEqual(data["project_id"], self.project.pk)
        self.assertEqual(data["message"], "Rendering initiated")

    def test_api_video_project_status_endpoint(self):
        """api_video_project_status endpoint reports status, stage, progress, and video_url."""
        self.project.status = "completed"
        self.project.render_stage = "completed"
        self.project.render_progress = 100
        self.project.rendered_video_url = f"/media/rendered_videos/project_{self.project.pk}.mp4"
        self.project.save()

        response = self.client.get(reverse("api_video_project_status", kwargs={"project_id": self.project.pk}))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "completed")
        self.assertEqual(data["stage"], "completed")
        self.assertEqual(data["progress"], 100)
        self.assertEqual(data["video_url"], f"/media/rendered_videos/project_{self.project.pk}.mp4")
        self.assertTrue(data["is_watermarked"])


class GuestRSVPModelTests(TestCase):
    """Test suite for GuestRSVP model."""

    def test_rsvp_creation_and_str(self):
        rsvp = GuestRSVP.objects.create(
            guest_name="Vikramaditya Rathore",
            attendance_status="attending",
            party_size=3,
            phone="+91 9876543210",
            email="vikram@example.com",
            events_attending=["Mehendi", "Sangeet", "Pheras"],
            wishes_message="Wishing you both all the happiness in the world!"
        )
        self.assertIn("Vikramaditya Rathore", str(rsvp))
        self.assertIn("Joyfully Accepts", str(rsvp))
        self.assertIn("3 guests", str(rsvp))
        self.assertEqual(rsvp.party_size, 3)

    def test_rsvp_default_values(self):
        rsvp = GuestRSVP.objects.create(guest_name="Simran Kaur")
        self.assertEqual(rsvp.attendance_status, "attending")
        self.assertEqual(rsvp.party_size, 1)
        self.assertEqual(rsvp.events_attending, [])


class BentoItineraryAndRSVPEndpointsTests(TestCase):
    """Test suite for Feature 3.3 Bento Itinerary view & RSVP submission API."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="enguser", password="password123")
        self.client.force_login(self.user)
        self.template = VideoTemplate.objects.create(
            video_id=401,
            title="Royal Palace Video",
            price=Decimal("399.00"),
            is_active=True,
        )
        self.project = VideoProject.objects.create(
            template=self.template,
            bride_name="Pooja Sharma",
            groom_name="Rohan Mehra",
            wedding_date="December 20, 2026",
            venue="Jagmandir Island Palace, Udaipur",
        )

    def test_bento_itinerary_standalone_view(self):
        """Standalone itinerary view should return HTTP 200 with default couple."""
        response = self.client.get(reverse("bento_itinerary"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cards/bento_itinerary.html")
        self.assertEqual(response.context["bride_name"], "Ananya Sharma")
        self.assertEqual(response.context["groom_name"], "Kabir Oberoi")
        self.assertIn("events", response.context)
        self.assertIn("palette_swatches", response.context)

    def test_bento_itinerary_with_project(self):
        """Itinerary bound to project should render project's custom couple names and venue."""
        response = self.client.get(reverse("bento_itinerary_project", kwargs={"project_id": self.project.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["bride_name"], "Pooja Sharma")
        self.assertEqual(response.context["groom_name"], "Rohan Mehra")
        self.assertEqual(response.context["venue"], "Jagmandir Island Palace, Udaipur")

    def test_api_submit_rsvp_json_success(self):
        """api_submit_rsvp via JSON POST creates GuestRSVP and returns success."""
        payload = {
            "guest_name": "Aman Varma",
            "phone": "+91 9998887776",
            "email": "aman@example.com",
            "attendance_status": "attending",
            "party_size": 2,
            "events_attending": ["Sangeet", "Pheras"],
            "dietary_preference": "Vegetarian",
            "wishes_message": "Can't wait to dance at the Sangeet!",
            "project_id": self.project.pk,
        }
        response = self.client.post(
            reverse("api_submit_rsvp"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["guest_name"], "Aman Varma")
        self.assertEqual(data["party_size"], 2)

        rsvp = GuestRSVP.objects.get(pk=data["rsvp_id"])
        self.assertEqual(rsvp.guest_name, "Aman Varma")
        self.assertEqual(rsvp.project, self.project)
        self.assertEqual(rsvp.events_attending, ["Sangeet", "Pheras"])

    def test_api_submit_rsvp_form_post_success(self):
        """api_submit_rsvp via form-encoded POST creates GuestRSVP."""
        form_data = {
            "guest_name": "Meera Sen",
            "phone": "9876543210",
            "email": "meera@example.com",
            "attendance_status": "declined",
            "party_size": "1",
            "events_attending": "[]",
            "wishes_message": "Sending all our love from London!",
        }
        response = self.client.post(reverse("api_submit_rsvp"), data=form_data)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")

        rsvp = GuestRSVP.objects.get(pk=data["rsvp_id"])
        self.assertEqual(rsvp.guest_name, "Meera Sen")
        self.assertEqual(rsvp.attendance_status, "declined")

    def test_api_submit_rsvp_requires_guest_name(self):
        """api_submit_rsvp without guest_name must return HTTP 400."""
        response = self.client.post(
            reverse("api_submit_rsvp"),
            data=json.dumps({"guest_name": "   ", "party_size": 2}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertEqual(data["status"], "error")
        self.assertIn("full name", data["message"].lower())

    def test_api_submit_rsvp_clamps_party_size(self):
        """Party size must be clamped between 1 and 10."""
        # Over max
        res1 = self.client.post(
            reverse("api_submit_rsvp"),
            data=json.dumps({"guest_name": "Large Group", "party_size": 99}),
            content_type="application/json",
        )
        rsvp1 = GuestRSVP.objects.get(pk=res1.json()["rsvp_id"])
        self.assertEqual(rsvp1.party_size, 10)

        # Under min
        res2 = self.client.post(
            reverse("api_submit_rsvp"),
            data=json.dumps({"guest_name": "Zero Group", "party_size": -5}),
            content_type="application/json",
        )
        rsvp2 = GuestRSVP.objects.get(pk=res2.json()["rsvp_id"])
        self.assertEqual(rsvp2.party_size, 1)

    def test_api_submit_rsvp_rejects_get(self):
        """GET request to api_submit_rsvp must return HTTP 405 Method Not Allowed."""
        response = self.client.get(reverse("api_submit_rsvp"))
        self.assertEqual(response.status_code, 405)


class RedRoseLoaderAndThemeButtonsTests(TestCase):
    """Test suite ensuring Red Rose preloader and theme-matched buttons render properly."""

    def test_rose_loader_elements_present_in_base_and_home(self):
        """Homepage must include the blooming Red Rose preloader and global loader utility."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        # Verify Red Rose loader container and SVG
        self.assertIn('id="pageRoseLoader"', content)
        self.assertIn('class="rose-loader-overlay"', content)
        self.assertIn('class="rose-blossom-svg"', content)
        self.assertIn('roseVelvetGrad1', content)
        self.assertIn('rose-floating-petals-bg', content)

        # Verify global JavaScript loader API
        self.assertIn("window.showRoseLoader", content)
        self.assertIn("window.hideRoseLoader", content)

    def test_hero_buttons_and_theme_classes(self):
        """Homepage hero section must render unified fresh white & pink theme buttons."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        # Verify hero primary action buttons
        self.assertIn("hero-primary-btns", content)
        self.assertIn("hbtn-split-primary", content)
        self.assertIn("hbtn-split-video", content)
        self.assertIn("✦ BROWSE COLLECTION", content)
        self.assertIn("WATCH VIDEO INVITES", content)

        # Verify secondary theme pills
        self.assertIn("hero-secondary-pills", content)
        self.assertIn("hbtn-sec-pill", content)
        self.assertIn("hbtn-sec-pill-cta", content)
        self.assertIn("🍱 Bento Itinerary", content)
        self.assertNotIn("🎨 Design System", content)

    def test_reciprocal_3d_card_textures(self):
        """Homepage must render reciprocal deep royal velvet crimson and 24K gold foil 3D card textures."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        # Verify reciprocal procedural texture builders
        self.assertIn("buildFrontCoverTexture", content)
        self.assertIn("buildInsideLeftTexture", content)
        self.assertIn("buildInsideRightTexture", content)
        self.assertIn("buildBackCoverTexture", content)

        # Verify reciprocal color palette (deep crimson velvet base + gold foil)
        self.assertIn("#5f0823", content)
        self.assertIn("#ffd700", content)

        # Verify card copy & interactive cues
        self.assertIn("CLICK CARD TO OPEN IN 3D", content)
        self.assertIn("॥ श्री गणेशाय नमः ॥", content)
        self.assertIn("॥ शुभ विवाह ॥", content)


class CardScraperAndExtractionTests(TestCase):
    """Test suite verifying multi-technique card scraping, image extraction, and carousel rendering."""

    def test_scraper_service_initialization(self):
        """Scraper service initializes with correct media directory and user agent."""
        from cards.services.card_scraper import WeddingCardScraper
        scraper = WeddingCardScraper()
        self.assertTrue(os.path.exists(scraper.media_dir))
        self.assertIn('User-Agent', scraper.HEADERS)

    def test_home_carousel_renders_with_real_card_images(self):
        """Featured cards on homepage must render with actual <img> tags rather than empty placeholders."""
        from cards.models import Category, WeddingCard
        cat = Category.objects.create(name="Royal Luxury", slug="royal-luxury-test")
        card = WeddingCard.objects.create(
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
        """extract_cards command can run with dry-run or specific technique without error."""
        from django.core.management import call_command
        # Run command with limit 1
        call_command('extract_cards', technique='api', limit=1, update_db=False)




