import json
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from cards.models import Category, WeddingCard
from digital_videos.models import VideoProject, VideoTemplate


class CoreStorefrontViewsTests(TestCase):
    """Test suite for shared storefront views (home, about, contact, design_system)."""

    def setUp(self):
        self.client = Client()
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
        """Home view should return HTTP 200, use core/home.html, and pass featured cards and categories."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/home.html")
        self.assertIn("featured_cards", response.context)
        self.assertIn("categories", response.context)
        self.assertIn("total_cards", response.context)
        self.assertEqual(response.context["total_cards"], 2)

    def test_home_modern_3d_carousel_rendering(self):
        """Home view renders the Modern 3D Luxury Invitation Carousel container and interactive elements."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("carousel_cards", response.context)
        self.assertEqual(len(response.context["carousel_cards"]), 2)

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

        self.assertIn("abg_theme", content)
        self.assertIn('data-theme="light"', content)
        self.assertIn('data-theme="dark"', content)
        self.assertIn('id="themeToggleBtn"', content)
        self.assertIn('id="mobileThemeToggleBtn"', content)
        self.assertIn("toggleGlobalTheme()", content)

    def test_home_section1_3d_carousel_open_card_and_categories(self):
        """Home Section 1 features 3D Category filters, physical envelope flap, and open-card 3D folio modal."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        self.assertIn('id="m3dCatFilterBar"', content)
        self.assertIn('data-filter="all"', content)
        self.assertIn('data-filter="Royal Luxury"', content)
        self.assertIn('class="m3d-env-flap"', content)
        self.assertIn('m3d-open-card-btn', content)
        self.assertIn('id="m3dOpenActiveBtn"', content)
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

        self.assertIn('id="videoGallery"', content)
        self.assertIn('id="videoCatFilters"', content)
        self.assertIn('id="videoCardsGrid"', content)
        self.assertIn('id="videoPreviewModal"', content)
        self.assertIn('id="modalVideoPlayer"', content)
        self.assertIn('id="modalCustomizeLink"', content)
        self.assertIn("openVideoPreviewModal", content)

    def test_fresh_white_and_pink_theme_tokens_and_poppins_font(self):
        """Home page loads the Poppins font, Three.js 3D WebGL script, and Fresh White & Pink theme tokens."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        self.assertIn("family=Poppins", content)
        self.assertIn("three.min.js", content)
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

        self.assertIn('id="heroSplitGrid"', content)
        self.assertIn('class="hero-content-col"', content)
        self.assertIn('class="hero-3d-col"', content)
        self.assertNotIn("NEW ROYAL COLLECTION", content)
        self.assertNotIn("FRESH WHITE & ROSE GOLD PALETTE", content)
        self.assertNotIn('class="hero-trust-row"', content)
        self.assertNotIn("10,000+ Couples", content)
        self.assertIn('class="pink-gradient-text"', content)

        self.assertIn('id="heroBrowseCollectionBtn"', content)
        self.assertIn('id="heroWatchVideoBtn"', content)
        self.assertIn("hbtn-split-primary", content)
        self.assertIn("hbtn-split-video", content)
        self.assertIn("hbtn-sec-pill", content)

        self.assertIn('id="hero3dContainer"', content)
        self.assertIn('id="hero3dCanvas"', content)
        self.assertIn('id="h3dOpenCardBtn"', content)
        self.assertIn('id="h3dResetBtn"', content)
        self.assertIn('id="h3dToggleBtn"', content)
        self.assertIn('id="h3dOrbitBtn"', content)
        self.assertNotIn("✦ Click Card to Open in 3D", content)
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

        self.assertIn(".btn-crimson,", content)
        self.assertIn(".btn-primary", content)
        self.assertIn("linear-gradient(135deg, #ec4899 0%, #db2777 45%, #be185d 100%)", content)
        self.assertIn(".btn-register", content)
        self.assertIn(".btn-outline", content)
        self.assertIn(".m3d-cat-pill:hover, .m3d-cat-pill.active", content)
        self.assertIn(".m3d-open-card-btn", content)
        self.assertIn(".m3d-dot.active", content)
        self.assertIn("linear-gradient(135deg, #f472b6, #ec4899)", content)
        self.assertIn(".vcat-pill:hover, .vcat-pill.active", content)
        self.assertIn(".btn-video-preview", content)
        self.assertIn(".btn-video-studio", content)
        self.assertIn(".video-play-disc", content)
        self.assertIn("hbtn-split-primary", content)
        self.assertIn("hbtn-split-video", content)
        self.assertIn("h3d-primary-btn", content)

    def test_design_system_view(self):
        """design_system showcase view should return HTTP 200."""
        response = self.client.get(reverse("design_system"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/design_system.html")

    def test_home_calendar_picker(self):
        """Home live studio exposes calendar picker."""
        h_res = self.client.get(reverse("home"))
        self.assertEqual(h_res.status_code, 200)
        self.assertContains(h_res, 'id="homeCalendarPicker"')
        self.assertContains(h_res, 'openHomeCalendarPicker()')


class RedRoseLoaderAndThemeButtonsTests(TestCase):
    """Test suite ensuring Red Rose preloader and theme-matched buttons render properly."""

    def test_rose_loader_elements_present_in_base_and_home(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        self.assertIn('id="pageRoseLoader"', content)
        self.assertIn('class="rose-loader-overlay"', content)
        self.assertIn('class="rose-blossom-svg"', content)
        self.assertIn('roseVelvetGrad1', content)
        self.assertIn('rose-floating-petals-bg', content)
        self.assertIn("window.showRoseLoader", content)
        self.assertIn("window.hideRoseLoader", content)

    def test_hero_buttons_and_theme_classes(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        self.assertIn("hero-primary-btns", content)
        self.assertIn("hbtn-split-primary", content)
        self.assertIn("hbtn-split-video", content)
        self.assertIn("✦ BROWSE COLLECTION", content)
        self.assertIn("WATCH VIDEO INVITES", content)
        self.assertIn("hero-secondary-pills", content)
        self.assertIn("hbtn-sec-pill", content)
        self.assertIn("hbtn-sec-pill-cta", content)
        self.assertNotIn("🍱 Bento Itinerary", content)
        self.assertIn("✦ Explore Collections", content)
        self.assertNotIn("🎨 Design System", content)

    def test_reciprocal_3d_card_textures(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        self.assertIn("buildFrontCoverTexture", content)
        self.assertIn("buildInsideLeftTexture", content)
        self.assertIn("buildInsideRightTexture", content)
        self.assertIn("buildBackCoverTexture", content)
        self.assertIn("#5f0823", content)
        self.assertIn("#ffd700", content)
        self.assertIn("CLICK CARD TO OPEN IN 3D", content)
        self.assertIn("॥ श्री गणेशाय नमः ॥", content)
        self.assertIn("॥ शुभ विवाह ॥", content)

    def test_home_hides_card_carousel_and_shows_price_tiers(self):
        WeddingCard.objects.create(name="Budget Card 10", slug="budget-10", price=Decimal("10.00"), is_active=True)
        WeddingCard.objects.create(name="Classic Card 50", slug="classic-50", price=Decimal("50.00"), is_active=True)
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")

        self.assertIn('id="modern3dStage" style="display:none;" aria-hidden="true"', content)
        self.assertIn('class="hero-3d-controls-overlay" style="display:none;" aria-hidden="true"', content)
        self.assertIn('id="hero3dBottomCaption"', content)
        self.assertIn('id="priceTierSection"', content)
        self.assertNotIn('id="priceFilterPills"', content)
        self.assertIn('id="mostAwaitedSection"', content)
        self.assertIn('Most Awaited <em>Designs</em>', content)
        self.assertIn('id="pricePreviewGrid"', content)
        self.assertIn("Under ₹10 Cards", content)
        self.assertIn("₹11 – ₹50 Cards", content)
        self.assertIn("₹51 – ₹100 Cards", content)
        self.assertIn("₹100 &amp; More", content)
        counts = response.context["price_tier_counts"]
        self.assertEqual(counts["tier_10"], 1)
        self.assertEqual(counts["tier_50"], 1)

    def test_global_scroll_animation_and_progress_bar_present(self):
        for route_name in ("home", "about", "contact", "marketplace"):
            response = self.client.get(reverse(route_name))
            self.assertEqual(response.status_code, 200)
            content = response.content.decode("utf-8")

            self.assertIn('id="scrollProgressBar"', content)
            self.assertIn('id="scrollTopBtn"', content)
            self.assertIn("updateScrollEffects", content)
            self.assertIn("initKineticHeadings", content)
            self.assertIn("kinetic-heading", content)
            self.assertIn("sec-glide", content)
            self.assertIn("sec-curtain-hero", content)
            self.assertIn("card-foil-shine", content)
            self.assertIn("masterFrame", content)
            self.assertIn("SCROLL_CONFIG", content)
            self.assertIn("--scroll-overshoot-ease", content)
            self.assertIn("magnetic-cta", content)
            self.assertIn("data-speed", content)
            self.assertIn("IntersectionObserver", content)
            self.assertNotIn("scrollAuraCanvas", content)
            self.assertNotIn("sec-wave-handoff", content)
            self.assertNotIn("water-drop-bridge", content)
            if route_name == "home":
                self.assertIn('data-speed="-0.06"', content)
                self.assertIn('data-speed="-0.05"', content)
                self.assertIn('data-speed="-0.04"', content)
                self.assertIn("easedScrollP", content)
                self.assertIn("updateHeroRunway", content)
                self.assertNotIn("hero-petals-container", content)
                self.assertNotIn("hero-3d-halftone", content)
                self.assertNotIn("scroll-deco-shape", content)
                self.assertNotIn("min-height: 118vh", content)
                self.assertNotIn('class="scroll-hint"', content)
                self.assertIn('<div class="price-cards-preview-grid" id="pricePreviewGrid" data-speed="-0.06">', content)
                self.assertIn('id="priceMarketplaceBottomLink"', content)
                self.assertIn('<section class="video-gallery-section" id="videoGallery">', content)
                self.assertIn('<section class="featured-section" style="display:none;" aria-hidden="true">', content)
                self.assertIn('Explore All Video Invitations', content)
                self.assertIn('Explore All 500+ Designs', content)
                self.assertLessEqual(content.count('class="video-card-item"'), 3)
                self.assertIn('match && visible < 3', content)
                self.assertIn(f'href="{reverse("video_catalog")}" class="hbtn-split-video" id="heroWatchVideoBtn"', content)

    def test_header_alignment_search_autotype_and_10_step_price_filters(self):
        home_resp = self.client.get(reverse("home"))
        self.assertEqual(home_resp.status_code, 200)
        home_html = home_resp.content.decode("utf-8")

        # Clean single-row header styling & search auto-type script
        self.assertIn("white-space: nowrap", home_html)
        self.assertIn("margin: 0 auto 0 0.75rem;", home_html)
        self.assertIn("max-width:1080px", home_html)
        self.assertIn('id="mobileNavSearchInput"', home_html)
        self.assertIn("initSearchAutoType", home_html)
        self.assertIn("Cards Invitation", home_html)
        self.assertIn("CUSTOM KRISHNA FLUTE (BANSURI) CURSOR", home_html)
        self.assertNotIn('id="navWhatsappBtn"', home_html)
        self.assertNotIn("💬 Get a Quote</a", home_html)
        self.assertNotIn("Custom Designs", home_html)

        # Home section layout: 4 price cards without pills + Most Awaited Designs (3 cards)
        self.assertNotIn('id="priceFilterPills"', home_html)
        self.assertIn('id="mostAwaitedSection"', home_html)
        self.assertIn('Most Awaited <em>Designs</em>', home_html)

        # Marketplace price filter pill strip removed
        mp_resp = self.client.get(reverse("marketplace"))
        self.assertEqual(mp_resp.status_code, 200)
        mp_html = mp_resp.content.decode("utf-8")
        self.assertNotIn("All Prices", mp_html)
        self.assertNotIn("?max_price=5", mp_html)


class InstantQuoteAndContactTests(TestCase):
    """Tests for Instant Quote and Contact View (FR-11)."""

    def setUp(self):
        self.client = Client()
        self.contact_url = reverse('contact')

    def test_contact_page_renders_successfully(self):
        response = self.client.get(self.contact_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/contact.html')

    def test_ajax_quote_submission_success(self):
        payload = {
            'name': 'Ananya Sharma',
            'phone': '+91 98765 43210',
            'email': 'ananya@example.com',
            'wedding_date': '2026-12-18',
            'invitation_type': 'Hybrid Package',
            'quantity': '250-500',
            'message': 'Interested in bespoke royal velvet folios with matching WhatsApp video.',
            'ajax': '1',
        }
        response = self.client.post(self.contact_url, payload, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content.decode('utf-8'))
        self.assertTrue(data.get('success'))
        self.assertIn('Ananya Sharma', data.get('message', ''))

    def test_ajax_quote_submission_missing_required_fields(self):
        payload = {'name': '', 'phone': '', 'message': '', 'ajax': '1'}
        response = self.client.post(self.contact_url, payload, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.content.decode('utf-8'))
        self.assertFalse(data.get('success'))
        self.assertIn('error', data)

    def test_standard_post_quote_submission_redirects(self):
        payload = {
            'name': 'Vikram Rathore',
            'phone': '9876543210',
            'message': 'Need physical boxed cards for 400 guests.',
        }
        response = self.client.post(self.contact_url, payload)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, self.contact_url)


class KrishnaChatbotAndWhatsAppTests(TestCase):
    """Tests for AI Assistant Krishna widget and live concierge backend."""

    def setUp(self):
        self.client = Client()
        self.cat = Category.objects.create(name="Royal Hindu", slug="royal-hindu-chat")
        self.card_budget = WeddingCard.objects.create(
            name="Petite Marigold Card",
            slug="petite-marigold-chat",
            category=self.cat,
            price=Decimal("8.00"),
            is_active=True,
        )
        self.card_luxe = WeddingCard.objects.create(
            name="Imperial Velvet Box",
            slug="imperial-velvet-chat",
            category=self.cat,
            price=Decimal("150.00"),
            is_active=True,
        )

    def test_floating_krishna_and_whatsapp_widget_renders_on_site(self):
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode("utf-8")
        self.assertIn('id="krishnaAssistantDock"', html)
        self.assertIn('id="krishnaDockWaBtn"', html)
        self.assertIn('id="krishnaLauncherBtn"', html)
        self.assertIn('id="krishnaChatPanel"', html)
        self.assertIn("Krishna · AI Assistant", html)
        self.assertIn(reverse("krishna_chat_api"), html)

    def test_krishna_chat_api_budget_and_video_intents(self):
        budget_resp = self.client.post(
            reverse("krishna_chat_api"),
            data=json.dumps({"message": "Cards under 10"}),
            content_type="application/json",
        )
        self.assertEqual(budget_resp.status_code, 200)
        budget_data = budget_resp.json()
        self.assertIn("₹10", budget_data["reply"])
        self.assertTrue(any(s["title"] == "Petite Marigold Card" for s in budget_data["suggestions"]))
        self.assertIn("https://wa.me/919315705376?text=", budget_data["whatsapp_url"])

        video_resp = self.client.post(
            reverse("krishna_chat_api"),
            data=json.dumps({"message": "Digital Video Invites"}),
            content_type="application/json",
        )
        self.assertEqual(video_resp.status_code, 200)
        video_data = video_resp.json()
        self.assertIn("Video Invitations", video_data["reply"])
        self.assertTrue(any(a["url"] == reverse("video_catalog") for a in video_data["quick_actions"]))


class SecurityHardeningRegressionTests(TestCase):
    """Automated verification for Critical & High security controls across apps."""

    def setUp(self):
        self.alice = User.objects.create_user("alice_sec", "alice@sec.example", "StrongPass#123")
        self.bob = User.objects.create_user("bob_sec", "bob@sec.example", "StrongPass#123")
        self.staff = User.objects.create_user("staff_sec", "staff@sec.example", "StrongPass#123", is_staff=True)
        self.vt = VideoTemplate.objects.create(
            video_id=9551, title="Royal Guard Video", category="Hindu", price=Decimal("399.00"), is_active=True
        )
        self.proj_alice = VideoProject.objects.create(
            user=self.alice, template=self.vt, title="Alice Royal Video", is_watermarked=True
        )

    def test_video_project_idor_xss_and_watermark_bypass_blocked(self):
        c_bob = Client()
        c_bob.force_login(self.bob)

        r_save = c_bob.post(
            reverse("api_save_video_project"),
            data=json.dumps({
                "video_id": self.vt.video_id,
                "project_id": self.proj_alice.pk,
                "bride_name": "Tampered",
                "clips": [{"text": "</script><script>alert(1)</script>"}],
            }),
            content_type="application/json",
        )
        self.assertEqual(r_save.status_code, 403)
        self.proj_alice.refresh_from_db()
        self.assertNotEqual(self.proj_alice.bride_name, "Tampered")

        r_render = c_bob.post(
            reverse("api_render_video_project", kwargs={"project_id": self.proj_alice.pk}),
            data=json.dumps({"type": "order"}),
            content_type="application/json",
        )
        self.assertEqual(r_render.status_code, 403)

        r_studio_bob = c_bob.get(
            reverse("video_studio", kwargs={"video_id": self.vt.video_id}) + f"?project_id={self.proj_alice.pk}"
        )
        self.assertEqual(r_studio_bob.status_code, 403)

        # Stored XSS payload rendered safely via json_script when owner views
        self.proj_alice.custom_clips_data = [{"text": "</script><script>alert(1)</script>"}]
        self.proj_alice.save()
        c_alice = Client()
        c_alice.force_login(self.alice)
        r_studio_alice = c_alice.get(
            reverse("video_studio", kwargs={"video_id": self.vt.video_id}) + f"?project_id={self.proj_alice.pk}"
        )
        self.assertEqual(r_studio_alice.status_code, 200)
        alice_html = r_studio_alice.content.decode("utf-8")
        self.assertIn('id="templateClipsData"', alice_html)
        self.assertNotIn("</script><script>alert(1)</script>", alice_html)

        # Query string ?watermark=0 must not bypass watermark
        r_wm = c_alice.get(
            reverse("api_video_preview_frame", kwargs={"project_id": self.proj_alice.pk}) + "?format=json&watermark=0"
        )
        self.assertEqual(r_wm.status_code, 200)
        self.assertTrue(r_wm.json()["is_watermarked"])

    def test_guest_printer_order_idor_blocked_and_session_owner_allowed(self):
        from orders.models import PrinterCardOrder

        po = PrinterCardOrder.objects.create(
            card_type="bride",
            primary_name="Secret Bride",
            primary_father_name="Secret Father",
            primary_address="Secret Street",
            secondary_name="Secret Groom",
            secondary_father_name="Groom Father",
            secondary_address="Groom Street",
        )
        stranger = Client()
        r_stranger = stranger.get(reverse("printer_card_success", kwargs={"pk": po.pk}))
        self.assertEqual(r_stranger.status_code, 403)
        self.assertNotIn("Secret Bride", r_stranger.content.decode("utf-8"))

        r_mail = stranger.post(reverse("printer_card_send_email", kwargs={"pk": po.pk}), {"recipient_email": "x@y.com"})
        self.assertEqual(r_mail.status_code, 403)

    def test_get_logout_rejected_otp_locked_and_invalid_qty_safe(self):
        from accounts.models import EmailOTP
        from django.core.cache import cache

        cache.clear()
        c = Client()
        c.force_login(self.alice)
        self.assertEqual(c.get("/logout/").status_code, 405)

        r_qty = c.post(reverse("cart"), {"action": "update_qty", "item_id": 999, "quantity": "not-a-number"})
        self.assertEqual(r_qty.status_code, 302)

        EmailOTP.generate_otp("lock@example.com")
        sess = c.session
        sess["pending_email"] = "lock@example.com"
        sess.save()
        for idx in range(5):
            c.post(reverse("register_step2"), {"otp": f"00000{idx}"})
        self.assertFalse(EmailOTP.objects.filter(email="lock@example.com").exists())

    def test_security_headers_csp_and_upload_validation(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        resp = self.client.get(reverse("home"))
        self.assertIn("Content-Security-Policy", resp.headers)
        self.assertEqual(resp.headers.get("X-Frame-Options"), "DENY")
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")

        c_staff = Client()
        c_staff.force_login(self.staff)
        bad_file = SimpleUploadedFile("payload.html", b"<script>alert(1)</script>", content_type="text/html")
        r_up = c_staff.post(
            reverse("admin_upload_collection"),
            {"action": "add_card", "name": "Bad Upload Card", "price": "50", "image": bad_file},
        )
        self.assertEqual(r_up.status_code, 302)
        self.assertFalse(WeddingCard.objects.filter(name="Bad Upload Card").exists())
