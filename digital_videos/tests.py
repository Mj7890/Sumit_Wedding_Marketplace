import io
import json
import os
from decimal import Decimal
from PIL import Image
from django.conf import settings
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import Client, SimpleTestCase, TestCase
from django.urls import reverse

from .models import GuestRSVP, VideoProject, VideoTemplate
from .services.ai_choreographer import AIEventChoreographer
from .services.character_library import CharacterLibrary
from .services.face_recognition_service import FaceRecognitionService
from .services.video_engine import VideoInvitationEngine


class VideoTemplateAndProjectModelTests(TestCase):
    """Test suite for VideoTemplate and VideoProject models and computed properties."""

    def setUp(self):
        self.raw_template_data = {
            "templateId": 101,
            "clips": [
                {"clipId": 1, "clipDuration": 5, "title": "Intro Scene"},
                {"clipId": 2, "clipDuration": 8, "title": "Groom & Bride Intro"},
                {"clipId": 3, "clipDuration": 6, "title": "Wedding Details"},
            ],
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
        self.assertEqual(str(self.template), "Royal Rajasthani Palace (ID: 101)")

    def test_video_template_clips_count(self):
        self.assertEqual(self.template.clips_count, 3)

    def test_video_template_total_duration(self):
        self.assertEqual(self.template.total_duration, 19)

    def test_video_template_empty_clips_handling(self):
        empty_template = VideoTemplate.objects.create(
            video_id=102,
            title="Empty Template",
            category="Minimal",
            raw_json={"clips": []},
        )
        self.assertEqual(empty_template.clips_count, 0)
        self.assertEqual(empty_template.total_duration, 0)

        empty_template.raw_json = {}
        empty_template.save()
        self.assertEqual(empty_template.clips_count, 0)
        self.assertEqual(empty_template.total_duration, 0)

    def test_video_project_creation_and_defaults(self):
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


class VideoViewsTests(TestCase):
    """Tests for video catalog and video studio UI routes."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="vviewer", password="password123")
        self.video_template = VideoTemplate.objects.create(
            video_id=201,
            title="Cinematic Golden Mandap",
            category="Luxury",
            description="Grand cinematic mandap scene",
            price=Decimal("599.00"),
            raw_json={"clips": [{"clipId": 1, "clipDuration": 10}]},
            is_active=True,
        )

    def test_video_catalog_view(self):
        VideoTemplate.objects.create(
            video_id=202,
            title="Luxury Mandap 2",
            category="Luxury",
            description="Duplicate category test",
            price=Decimal("499.00"),
            is_active=True,
        )
        response = self.client.get(reverse("video_catalog"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "digital_videos/video_catalog.html")
        self.assertIn("templates", response.context)
        self.assertIn("categories", response.context)
        categories = response.context["categories"]
        self.assertEqual(len(categories), len(set(categories)))

    def test_video_catalog_free_template_badge_and_price(self):
        VideoTemplate.objects.create(
            video_id=3001,
            title="Royal Vedic Vivah (Free Edition)",
            category="Free Video Invitations",
            description="Free edition template",
            price=Decimal("0.00"),
            is_active=True,
            is_featured=True,
            has_caricature=True,
        )
        response = self.client.get(reverse("video_catalog"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'v-badge-free')
        self.assertContains(response, 'FREE ✦')
        self.assertContains(response, '<span style="color:#22c55e;font-weight:700;">FREE</span>')

    def test_video_studio_view_requires_login(self):
        url = reverse("video_studio", kwargs={"video_id": self.video_template.video_id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_video_studio_view_success_authenticated(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("video_studio", kwargs={"video_id": self.video_template.video_id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "digital_videos/video_studio.html")
        self.assertEqual(response.context["template"], self.video_template)
        self.assertIn("clips_json", response.context)
        self.assertIn("template_json", response.context)
        self.assertContains(response, 'id="brideCardBox"')
        self.assertContains(response, 'id="groomCardBox"')
        self.assertContains(response, 'id="caricatureSlotsContainer"')
        self.assertContains(response, 'id="inputDateCalendar"')
        self.assertContains(response, 'openCalendarPicker()')

    def test_video_studio_view_404_for_unknown_template(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("video_studio", kwargs={"video_id": 99999}))
        self.assertEqual(response.status_code, 404)


class VideoAPIEndpointsTests(TestCase):
    """Test suite for Digital Video AJAX / JSON API endpoints."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="apiuser", password="password123")
        self.template = VideoTemplate.objects.create(
            video_id=301,
            title="Animated Vedic Ceremony",
            category="Vedic",
            price=Decimal("399.00"),
            preview_url="https://example.com/preview.mp4",
            raw_json={"clips": [{"clipId": 1, "clipDuration": 6, "textElements": []}]},
            is_active=True,
        )

    def test_api_save_video_project_non_post_rejected(self):
        response = self.client.get(reverse("api_save_video_project"))
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.json()["status"], "error")

    def test_api_save_video_project_requires_login(self):
        payload = {"video_id": self.template.video_id, "clips": []}
        response = self.client.post(
            reverse("api_save_video_project"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "login_required")

    def test_api_save_video_project_creates_new_project(self):
        self.client.force_login(self.user)
        payload = {
            "video_id": self.template.video_id,
            "bride_name": "Radhika",
            "groom_name": "Ananya",
            "wedding_date": "2026-11-25",
            "venue": "Jaipur City Palace",
            "clips": [{"clipId": 1, "clipDuration": 6, "userText": "Radhika weds Ananya"}],
        }
        response = self.client.post(
            reverse("api_save_video_project"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        project = VideoProject.objects.get(pk=data["project_id"])
        self.assertEqual(project.bride_name, "Radhika")
        self.assertEqual(project.groom_name, "Ananya")
        self.assertEqual(project.template, self.template)
        self.assertEqual(len(project.custom_clips_data), 1)

    def test_api_save_video_project_updates_existing_project(self):
        self.client.force_login(self.user)
        project = VideoProject.objects.create(
            template=self.template, bride_name="Original Bride", groom_name="Original Groom", status="draft"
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
        self.assertEqual(response.json()["project_id"], project.pk)
        project.refresh_from_db()
        self.assertEqual(project.bride_name, "Updated Bride")
        self.assertEqual(project.groom_name, "Updated Groom")
        self.assertEqual(project.venue, "Royal Orchid")

    def test_api_video_project_status_endpoint(self):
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
        response = self.client.get(reverse("api_video_project_status", kwargs={"project_id": 99999}))
        self.assertEqual(response.status_code, 404)

    def test_api_upload_face_dual_roles(self):
        self.client.force_login(self.user)
        dummy_base64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
        b_res = self.client.post(
            reverse("api_upload_face"),
            data=json.dumps({"image": dummy_base64, "role": "bride"}),
            content_type="application/json",
        )
        self.assertEqual(b_res.status_code, 200)
        b_data = b_res.json()
        self.assertEqual(b_data["status"], "success")
        self.assertEqual(b_data["role"], "bride")
        self.assertIn("bride_", b_data["url"])

        g_res = self.client.post(
            reverse("api_upload_face"),
            data=json.dumps({"image": dummy_base64, "role": "groom"}),
            content_type="application/json",
        )
        self.assertEqual(g_res.status_code, 200)
        g_data = g_res.json()
        self.assertEqual(g_data["status"], "success")
        self.assertEqual(g_data["role"], "groom")
        self.assertIn("groom_", g_data["url"])

    def test_api_save_video_project_persists_bride_and_groom_faces(self):
        self.client.force_login(self.user)
        payload = {
            "video_id": self.template.video_id,
            "bride_name": "Priya",
            "groom_name": "Sumit",
            "bride_face_url": "/media/face_cutouts/bride_1_cutout.png",
            "groom_face_url": "/media/face_cutouts/groom_1_cutout.png",
            "clips": [{"clipId": 1, "clipDuration": 5}],
        }
        res = self.client.post(
            reverse("api_save_video_project"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        proj = VideoProject.objects.get(pk=res.json()["project_id"])
        self.assertEqual(proj.bride_face_url, "/media/face_cutouts/bride_1_cutout.png")
        self.assertEqual(proj.groom_face_url, "/media/face_cutouts/groom_1_cutout.png")

    def test_api_render_video_project_requires_login(self):
        project = VideoProject.objects.create(template=self.template, status="draft")
        response = self.client.post(
            reverse("api_render_video_project", kwargs={"project_id": project.pk}),
            data=json.dumps({"type": "draft"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "login_required")

    def test_api_render_video_project(self):
        self.client.force_login(self.user)
        project = VideoProject.objects.create(template=self.template, status="draft")
        response = self.client.post(
            reverse("api_render_video_project", kwargs={"project_id": project.pk}),
            data=json.dumps({"type": "draft"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "processing")
        self.assertEqual(data["project_id"], project.pk)
        project.refresh_from_db()
        self.assertEqual(project.status, "processing")
        self.assertTrue(project.is_watermarked)

    def test_skcards123_full_download_free_and_unwatermarked(self):
        sk_user, _ = User.objects.get_or_create(username="skcards123", defaults={"email": "skcards@gmail.com"})
        self.client.force_login(sk_user)
        project = VideoProject.objects.create(user=sk_user, template=self.template, status="draft", is_watermarked=True)

        res = self.client.post(
            reverse("api_render_video_project", kwargs={"project_id": project.pk}),
            data=json.dumps({"type": "draft"}),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        project.refresh_from_db()
        self.assertFalse(project.is_watermarked)

        studio_res = self.client.get(reverse("video_studio", kwargs={"video_id": self.template.video_id}))
        self.assertEqual(studio_res.status_code, 200)
        self.assertContains(studio_res, "FREE (skcards123)")

        detail_res = self.client.get(reverse("video_project_detail", kwargs={"project_id": project.pk}))
        self.assertEqual(detail_res.status_code, 200)
        self.assertNotContains(detail_res, "Draft (Watermarked)")


class VideoInvitationEngineTests(TestCase):
    """Comprehensive test suite for VideoInvitationEngine."""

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
                            {"name": "S1_T1", "text": "Shree Ganeshay Namah", "top": 400, "left": 540, "fontSize": 52, "color": "#d4af37", "textAlign": "center"}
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
        clip_data = {
            "textList": [
                {"text": "Aarav weds Diya", "top": 800, "left": 540, "fontSize": 60, "color": "#ffffff", "textAlign": "center"},
                {"text": "November 28, 2026", "top": 920, "left": 540, "fontSize": 40, "color": "#ffd700", "textAlign": "center"},
            ]
        }
        overlay = VideoInvitationEngine.render_text_overlay(clip_data, canvas_width=1080, canvas_height=1920)
        self.assertEqual(overlay.size, (1080, 1920))
        self.assertEqual(overlay.mode, "RGBA")
        self.assertGreater(overlay.split()[-1].getextrema()[1], 0)

    def test_face_cutout_overlay_compositing(self):
        face_img = Image.new("RGBA", (200, 200), (220, 160, 120, 255))
        face_path = os.path.join(settings.MEDIA_ROOT, "test_face_cutout.png")
        os.makedirs(os.path.dirname(face_path), exist_ok=True)
        face_img.save(face_path, "PNG")
        self.created_files.append(face_path)

        clip_data = {
            "characterList": [
                {"role": "bride", "left": 300, "top": 600, "width": 180, "height": 180, "rotate": 0, "face_url": face_path}
            ]
        }
        overlay = VideoInvitationEngine.render_face_cutout_overlay(
            clip_data, bride_face_url=face_path, canvas_width=1080, canvas_height=1920
        )
        self.assertEqual(overlay.size, (1080, 1920))
        self.assertEqual(overlay.mode, "RGBA")
        self.assertGreater(overlay.split()[-1].getextrema()[1], 0)

    def test_watermark_generator(self):
        base_img = Image.new("RGB", (1080, 1920), (20, 25, 40))
        watermarked = VideoInvitationEngine.apply_watermark(base_img, "Arts By Graphic Preview")
        self.assertEqual(watermarked.size, (1080, 1920))
        self.assertNotEqual(base_img.tobytes(), watermarked.tobytes())

    def test_render_scene_composite_watermarked_and_clean(self):
        clip_data = {
            "clipDuration": 2,
            "textList": [{"text": "Grand Wedding Ceremony", "top": 500, "left": 540, "fontSize": 48, "color": "#d4af37"}],
        }
        comp_watermarked = VideoInvitationEngine.render_scene_composite(clip_data, self.project, is_watermarked=True)
        self.assertEqual(comp_watermarked.size, (1080, 1920))

        comp_clean = VideoInvitationEngine.render_scene_composite(clip_data, self.project, is_watermarked=False)
        self.assertEqual(comp_clean.size, (1080, 1920))

    def test_render_project_synchronous_flow_and_disk_file_existence(self):
        self.project.custom_clips_data = [
            {"name": "Scene 1", "clipDuration": 1, "textList": [{"text": "Aarav & Diya", "top": 900, "left": 540, "fontSize": 56, "color": "#d4af37"}]}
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
        self.assertTrue(os.path.exists(expected_file))
        self.assertGreater(os.path.getsize(expected_file), 0)

    def test_api_render_video_project_endpoint(self):
        response = self.client.post(
            reverse("api_render_video_project", kwargs={"project_id": self.project.pk}),
            data=json.dumps({"type": "draft"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "processing")
        self.assertEqual(data["project_id"], self.project.pk)

    def test_api_video_project_status_endpoint(self):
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
            wishes_message="Wishing you both all the happiness in the world!",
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


class RSVPEndpointsTests(TestCase):
    """Test suite for Guest RSVP submission API."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="enguser", password="password123")
        self.client.force_login(self.user)
        self.template = VideoTemplate.objects.create(video_id=401, title="Royal Palace Video", price=Decimal("399.00"), is_active=True)
        self.project = VideoProject.objects.create(
            template=self.template, bride_name="Pooja Sharma", groom_name="Rohan Mehra",
            wedding_date="December 20, 2026", venue="Jagmandir Island Palace, Udaipur",
        )

    def test_api_submit_rsvp_json_success(self):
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
        response = self.client.post(reverse("api_submit_rsvp"), data=json.dumps(payload), content_type="application/json")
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
        form_data = {
            "guest_name": "Meera Sen", "phone": "9876543210", "email": "meera@example.com",
            "attendance_status": "declined", "party_size": "1", "events_attending": "[]",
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
        response = self.client.post(
            reverse("api_submit_rsvp"),
            data=json.dumps({"guest_name": "   ", "party_size": 2}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["status"], "error")

    def test_api_submit_rsvp_clamps_party_size(self):
        res1 = self.client.post(reverse("api_submit_rsvp"), data=json.dumps({"guest_name": "Large Group", "party_size": 99}), content_type="application/json")
        self.assertEqual(GuestRSVP.objects.get(pk=res1.json()["rsvp_id"]).party_size, 10)
        res2 = self.client.post(reverse("api_submit_rsvp"), data=json.dumps({"guest_name": "Zero Group", "party_size": -5}), content_type="application/json")
        self.assertEqual(GuestRSVP.objects.get(pk=res2.json()["rsvp_id"]).party_size, 1)

    def test_api_submit_rsvp_rejects_get(self):
        self.assertEqual(self.client.get(reverse("api_submit_rsvp")).status_code, 405)


class AIEventChoreographerTests(SimpleTestCase):
    """Test suite for AIEventChoreographer service."""

    def test_haldi_ceremony_mapping(self):
        result = AIEventChoreographer.choreograph_scene("Haldi Ceremony")
        self.assertEqual(result['motion_preset'], 'seated_haldi')
        self.assertEqual(result['particle_preset'], 'marigold_shower')
        self.assertEqual(result['lighting_mood'], 'warm_amber')
        self.assertGreaterEqual(result['motion_intensity'], 1.0)
        self.assertTrue(result['verse'])

    def test_mehendi_ceremony_mapping(self):
        result = AIEventChoreographer.choreograph_scene("Bridal Mehendi")
        self.assertEqual(result['motion_preset'], 'gentle_sway')
        self.assertEqual(result['particle_preset'], 'fairy_sparkles')
        self.assertEqual(result['lighting_mood'], 'festive_pink')
        self.assertTrue(result['verse'])

    def test_sangeet_dance_mapping(self):
        result = AIEventChoreographer.choreograph_scene("Sangeet & Garba Night")
        self.assertEqual(result['motion_preset'], 'sangeet_bounce')
        self.assertEqual(result['particle_preset'], 'gold_confetti')
        self.assertEqual(result['lighting_mood'], 'festive_pink')
        self.assertGreaterEqual(result['motion_intensity'], 1.4)

    def test_varmala_pheras_mapping(self):
        result = AIEventChoreographer.choreograph_scene("Varmala & Saat Phere")
        self.assertEqual(result['motion_preset'], 'varmala_lean')
        self.assertEqual(result['particle_preset'], 'rose_petals')
        self.assertEqual(result['lighting_mood'], 'mandap_warmth')

    def test_reception_mapping(self):
        result = AIEventChoreographer.choreograph_scene("Grand Wedding Reception")
        self.assertEqual(result['motion_preset'], 'royal_namaste')
        self.assertEqual(result['particle_preset'], 'gold_confetti')
        self.assertEqual(result['lighting_mood'], 'royal_gold')

    def test_ganesh_auspicious_mapping(self):
        result = AIEventChoreographer.choreograph_scene("Ganesh Vandana")
        self.assertEqual(result['motion_preset'], 'gentle_sway')
        self.assertEqual(result['particle_preset'], 'fairy_sparkles')
        self.assertEqual(result['lighting_mood'], 'royal_gold')

    def test_default_fallback_mapping(self):
        result = AIEventChoreographer.choreograph_scene("Save The Date")
        self.assertEqual(result['motion_preset'], 'gentle_sway')
        self.assertEqual(result['particle_preset'], 'rose_petals')
        self.assertEqual(result['lighting_mood'], 'royal_gold')


class SeedFreeVideoTemplatesCommandTests(TestCase):
    """Test suite for seed_free_video_templates management command."""

    def test_seed_free_video_templates_execution(self):
        call_command("seed_free_video_templates")
        expected_ids = [3001, 3002, 3003, 3004]
        for vid in expected_ids:
            tpl = VideoTemplate.objects.get(video_id=vid)
            self.assertEqual(tpl.category, "Free Video Invitations")
            self.assertEqual(tpl.price, Decimal("0.00"))
            self.assertTrue(tpl.has_caricature)
            self.assertTrue(tpl.is_featured)
            self.assertTrue(tpl.is_active)

            clips = tpl.raw_json.get("clips", [])
            self.assertEqual(len(clips), 4)
            sc2 = clips[1]
            chars = sc2.get("characterList", [])
            self.assertEqual(len(chars), 2)
            bride = next(c for c in chars if c["role"] == "bride")
            groom = next(c for c in chars if c["role"] == "groom")
            self.assertEqual((bride["left"], bride["top"], bride["width"], bride["height"]), (340, 635, 175, 185))
            self.assertEqual((groom["left"], groom["top"], groom["width"], groom["height"]), (595, 635, 185, 185))

            self.assertTrue("motionPreset" in clips[2] or "characterMotion" in clips[2])
            self.assertTrue("particlePreset" in clips[2] or "particleEffect" in clips[2])
            self.assertTrue("motionPreset" in clips[3] or "characterMotion" in clips[3])
            self.assertTrue("particlePreset" in clips[3] or "particleEffect" in clips[3])

        call_command("seed_free_video_templates")
        self.assertEqual(VideoTemplate.objects.filter(video_id__in=expected_ids).count(), 4)


class FaceRecognitionServiceTests(TestCase):
    """Unit tests for YuNet Face Recognition and Head Cutout Extraction Service."""

    def setUp(self):
        self.user = User.objects.create_user(username="face_tester", email="face_tester@example.com", password="testpassword123")
        self.bride_face = "media/faces/bride_1.png"
        self.groom_face = "media/faces/groom_1.png"

    def test_detect_face_yunet_bride(self):
        res = FaceRecognitionService.detect_face(self.bride_face)
        self.assertIsNotNone(res)
        self.assertEqual(res["detected_by"], "yunet")
        self.assertGreater(res["confidence"], 0.7)
        for k in ("x", "y", "w", "h"):
            self.assertIn(k, res["bbox"])
        for point in ("right_eye", "left_eye", "nose", "right_mouth", "left_mouth"):
            self.assertEqual(len(res["landmarks"][point]), 2)

    def test_detect_face_yunet_groom(self):
        res = FaceRecognitionService.detect_face(self.groom_face)
        self.assertIsNotNone(res)
        self.assertEqual(res["detected_by"], "yunet")
        self.assertGreater(res["confidence"], 0.7)

    def test_detect_face_fallback_on_plain_canvas(self):
        plain_img = Image.new("RGB", (300, 300), (240, 240, 240))
        res = FaceRecognitionService.detect_face(plain_img)
        self.assertIsNotNone(res)
        self.assertEqual(res["detected_by"], "fallback_heuristic")

    def test_extract_head_cutout_proportions_and_alpha(self):
        cutout = FaceRecognitionService.extract_head_cutout(self.bride_face, output_size=(400, 450), role="bride")
        self.assertEqual(cutout.size, (400, 450))
        self.assertEqual(cutout.mode, "RGBA")
        alpha_data = list(cutout.split()[-1].getdata())
        self.assertTrue(any(a == 0 for a in alpha_data))
        self.assertTrue(any(0 < a < 255 for a in alpha_data))
        self.assertTrue(any(a == 255 for a in alpha_data))

    def test_api_auto_detect_face_endpoint(self):
        self.client.force_login(self.user)
        dummy_base64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
        response = self.client.post(
            reverse("api_auto_detect_face"),
            data=json.dumps({"image": dummy_base64, "role": "bride"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertIn("bbox", data)
        self.assertIn("landmarks", data)
        self.assertIn("cutout_url", data)
        self.assertEqual(data["role"], "bride")

    def test_api_auto_detect_face_requires_authentication(self):
        response = self.client.post(
            reverse("api_auto_detect_face"),
            data=json.dumps({"image": "dummy", "role": "groom"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "login_required")

    def test_api_auto_detect_face_rejects_get(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("api_auto_detect_face")).status_code, 405)


class CharacterLibraryTests(SimpleTestCase):
    """Unit tests for Indian Wedding Character Body Library and Rigging Service."""

    def test_get_couple_body_catalog_and_fallback(self):
        preset = CharacterLibrary.get_couple_body('royal_vedic')
        self.assertEqual(preset['key'], 'ROYAL_VEDIC')
        self.assertEqual(preset['reference_size'], (1080, 1920))
        self.assertEqual(preset['bride_socket'], {'left': 340, 'top': 635, 'width': 175, 'height': 185})
        self.assertEqual(preset['groom_socket'], {'left': 595, 'top': 635, 'width': 185, 'height': 185})
        self.assertIn('couple_royal_vedic.png', preset['file'])

        fallback = CharacterLibrary.get_couple_body('unknown_futuristic_theme')
        self.assertEqual(fallback['key'], 'ROYAL_VEDIC')
        self.assertIn('ROYAL_VEDIC', CharacterLibrary.list_presets())

    def test_character_assets_exist_and_dimensions(self):
        for rel in ('media/characters/couple_royal_vedic.png', 'media/characters/bride_royal_lehenga.png', 'media/characters/groom_royal_sherwani.png'):
            path = os.path.join(settings.BASE_DIR, rel)
            self.assertTrue(os.path.isfile(path), f"Missing {path}")
            with Image.open(path) as im:
                self.assertEqual(im.size, (1080, 1920))
                self.assertEqual(im.mode, 'RGBA')

    def test_dock_faces_onto_body(self):
        dummy_face = Image.new('RGBA', (300, 300), (220, 180, 140, 255))
        dummy_body = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
        result = CharacterLibrary.dock_faces_onto_body(body_image=dummy_body, bride_head=dummy_face, groom_head=dummy_face)
        self.assertEqual(result.size, (1080, 1920))
        self.assertEqual(result.mode, 'RGBA')
        self.assertGreater(result.getpixel((420, 725))[3], 0)
        self.assertGreater(result.getpixel((685, 725))[3], 0)

    def test_composite_couple_on_background(self):
        bg = Image.new('RGB', (1080, 1920), (30, 40, 60))
        couple = Image.new('RGBA', (1080, 1920), (255, 0, 0, 255))
        comp = CharacterLibrary.composite_couple_on_background(background=bg, couple_image=couple, position=(0, 0), scale=1.0)
        self.assertEqual(comp.size, (1080, 1920))
        self.assertEqual(comp.getpixel((540, 960)), (255, 0, 0))
        comp_scaled = CharacterLibrary.composite_couple_on_background(background=bg, couple_image=couple, position=(100, 200), scale=0.5)
        self.assertEqual(comp_scaled.size, (1080, 1920))


class FastVideoPreviewAPITests(TestCase):
    """Test suite for Fast Preview API and Character Injection on Canvas/Scenes."""

    def setUp(self):
        self.user = User.objects.create_user(username="previewuser", password="password123")
        self.template = VideoTemplate.objects.create(
            video_id=9901,
            title="Fast Preview Vedic Template",
            category="Traditional",
            description="High-speed preview test template",
            price=Decimal("0.00"),
            has_caricature=True,
            raw_json={
                "clips": [
                    {
                        "name": "Scene 1 - Sacred Invocations",
                        "image": "/media/video_templates/scene1_royal_arch.jpg",
                        "clipDuration": 4,
                        "motionPreset": "gentle_sway",
                        "particlePreset": "rose_petals",
                        "text": [{"text": "|| Shri Ganeshay Namah ||", "top": 280, "left": 540, "fontSize": 48}],
                    },
                    {
                        "name": "Scene 2 - Couple Face Swap",
                        "image": "/media/video_templates/scene2_couple_caricature.jpg",
                        "clipDuration": 5,
                        "motionPreset": "gentle_sway",
                        "particlePreset": "rose_petals",
                        "text": [{"text": "Pooja weds Aryan", "top": 450, "left": 540, "fontSize": 52}],
                    },
                ]
            },
        )
        self.project = VideoProject.objects.create(
            user=self.user,
            template=self.template,
            title="Pooja & Aryan Video Invitation",
            bride_name="Pooja",
            groom_name="Aryan",
            wedding_date="Sunday, 14th December 2026",
            venue="The Taj Palace",
            bride_face_url="/media/face_cutouts/bride_1_cutout.png",
            groom_face_url="/media/face_cutouts/groom_1_cutout.png",
            custom_clips_data=self.template.raw_json["clips"],
            status="processing",
            is_watermarked=False,
        )
        self.client = Client()

    def test_api_video_preview_frame_image_direct(self):
        response = self.client.get(reverse("api_video_preview_frame", kwargs={"project_id": self.project.pk}), SERVER_NAME="127.0.0.1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("Content-Type"), "image/jpeg")
        im = Image.open(io.BytesIO(response.content))
        self.assertEqual((im.format, im.size), ("JPEG", (540, 960)))

    def test_api_video_preview_frame_json_format(self):
        response = self.client.get(f"{reverse('api_video_preview_frame', kwargs={'project_id': self.project.pk})}?format=json", SERVER_NAME="127.0.0.1")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual((data.get("status"), data.get("type"), data.get("project_id")), ("success", "instant_preview", self.project.pk))
        self.assertIn("preview_url", data)

    def test_api_video_preview_frame_scene_selection(self):
        r0 = self.client.get(f"{reverse('api_video_preview_frame', kwargs={'project_id': self.project.pk})}?scene=0", SERVER_NAME="127.0.0.1")
        r1 = self.client.get(f"{reverse('api_video_preview_frame', kwargs={'project_id': self.project.pk})}?scene=1", SERVER_NAME="127.0.0.1")
        self.assertEqual((r0.status_code, r1.status_code), (200, 200))

    def test_api_video_preview_frame_animated_webp(self):
        response = self.client.get(f"{reverse('api_video_preview_frame', kwargs={'project_id': self.project.pk})}?animated=1", SERVER_NAME="127.0.0.1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("Content-Type"), "image/webp")
        im = Image.open(io.BytesIO(response.content))
        self.assertEqual(im.format, "WEBP")

    def test_video_engine_render_fast_preview_direct(self):
        img_bytes, mime = VideoInvitationEngine.render_fast_preview(project_id=self.project.pk, scene_index=0, width=540, height=960)
        self.assertEqual(mime, "image/jpeg")
        self.assertEqual(Image.open(io.BytesIO(img_bytes)).size, (540, 960))

    def test_empty_background_displays_couple_body(self):
        s1_clip = self.project.custom_clips_data[0]
        self.assertTrue(CharacterLibrary.is_empty_background(s1_clip.get("image"), s1_clip))
        comp = VideoInvitationEngine.render_scene_composite(s1_clip, self.project, is_watermarked=False)
        self.assertEqual((comp.size, comp.mode), ((1080, 1920), "RGB"))


class TemplateIsolationAndSceneDifferentiationTests(TestCase):
    """Tests ensuring each category template seeds distinct scene artwork and respects has_characters."""

    def setUp(self):
        self.user = User.objects.create_user(username="tplviewer", password="password123")
        VideoTemplate.objects.create(video_id=2226, title="Bengali Wedding Invitation Video | AI-2226", category="Bengali Wedding", price=Decimal("399.00"))
        VideoTemplate.objects.create(video_id=1417, title="Gujarati Wedding Invitation Video | AI-1417", category="Gujarati Wedding", price=Decimal("399.00"))
        VideoTemplate.objects.create(video_id=1220, title="Jain Wedding Video Invitation | AI-1220", category="Jain Wedding", price=Decimal("399.00"))
        VideoTemplate.objects.create(video_id=1409, title="Buddhist Wedding Invitation Video | AI-1409", category="Buddhist Wedding", price=Decimal("399.00"))
        call_command("seed_video_templates")

    def test_categories_receive_distinct_scene_images(self):
        bengali = VideoTemplate.objects.get(video_id=2226)
        gujarati = VideoTemplate.objects.get(video_id=1417)
        jain = VideoTemplate.objects.get(video_id=1220)
        buddhist = VideoTemplate.objects.get(video_id=1409)
        punjabi = VideoTemplate.objects.get(video_id=3003)

        self.assertEqual(bengali.raw_json["clips"][2]["image"], "/media/video_templates/scene_bengali_alpona.jpg")
        self.assertEqual(gujarati.raw_json["clips"][0]["image"], "/media/video_templates/scene_gujarati_bandhani.jpg")
        self.assertEqual(jain.raw_json["clips"][2]["image"], "/media/video_templates/scene_jain_pavilion.jpg")
        self.assertEqual(buddhist.raw_json["clips"][0]["image"], "/media/video_templates/scene_buddhist_prayer.jpg")
        self.assertEqual(punjabi.thumbnail_url, "/media/video_templates/scene_punjabi_dhol.jpg")

    def test_has_characters_explicit_gating(self):
        bengali = VideoTemplate.objects.get(video_id=2226)
        clips = bengali.raw_json["clips"]
        self.assertFalse(VideoInvitationEngine._clip_has_characters(clips[0]))
        self.assertTrue(VideoInvitationEngine._clip_has_characters(clips[1]))
        self.assertTrue(VideoInvitationEngine._clip_has_characters(clips[2]))
        self.assertFalse(VideoInvitationEngine._clip_has_characters(clips[3]))

    def test_video_studio_renders_template_timeline_framing(self):
        client = Client()
        client.force_login(self.user)
        response = client.get(reverse("video_studio", kwargs={"video_id": 1417}), SERVER_NAME="127.0.0.1")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "timeline-template-tag")
        self.assertContains(response, "isClipCharacterScene")
        self.assertContains(response, "scene_gujarati_bandhani.jpg")
