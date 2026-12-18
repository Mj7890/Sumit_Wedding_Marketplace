import io
import json
import logging
import time
import uuid

from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from .models import GuestRSVP, VideoProject, VideoTemplate
from .services.face_recognition_service import FaceRecognitionService
from .services.video_engine import VideoInvitationEngine

logger = logging.getLogger(__name__)


def video_catalog(request):
    """Browse animated video invitation templates."""
    templates = VideoTemplate.objects.filter(is_active=True)
    selected_cat = request.GET.get('category', '').strip()
    search = request.GET.get('q', '').strip()

    if selected_cat:
        templates = templates.filter(category=selected_cat)
    if search:
        templates = templates.filter(
            Q(title__icontains=search) | Q(description__icontains=search) | Q(category__icontains=search)
        )

    categories = sorted([
        c.strip() for c in set(VideoTemplate.objects.filter(is_active=True).values_list('category', flat=True))
        if c and c.strip()
    ])

    return render(request, 'digital_videos/video_catalog.html', {
        'templates': templates,
        'categories': categories,
        'selected_category': selected_cat,
        'search': search,
    })


def _can_access_video_project(request, project):
    """Checks ownership/staff permission for a VideoProject; unowned drafts remain accessible."""
    if project.user_id is None:
        return True
    return request.user.is_authenticated and (
        project.user_id == request.user.id
        or request.user.is_staff
        or request.user.is_superuser
    )


@login_required(login_url='login')
def video_studio(request, video_id):
    """
    Digital Video Invitation coordinate visual authoring environment.
    Normalized 1080x1920 canvas with real-time text and timeline editing.
    """
    template = get_object_or_404(VideoTemplate, video_id=video_id, is_active=True)
    raw_data = template.raw_json or {}
    clips = raw_data.get('clips', [])

    project_id = request.GET.get('project_id')
    project = None
    if project_id:
        try:
            project = VideoProject.objects.get(pk=project_id)
            if not _can_access_video_project(request, project):
                return render(request, '403.html', status=403)
            if project.custom_clips_data:
                clips = project.custom_clips_data
        except VideoProject.DoesNotExist:
            pass

    return render(request, 'digital_videos/video_studio.html', {
        'template': template,
        'clips_data': clips,
        'clips_json': json.dumps(clips),
        'template_json': json.dumps(raw_data),
        'project': project,
        'bride_face_url': project.bride_face_url if project else '',
        'groom_face_url': project.groom_face_url if project else '',
    })


def api_save_video_project(request):
    """Saves user project draft state (Requires user login + CSRF + ownership)."""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'POST required'}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({
            'status': 'error',
            'code': 'login_required',
            'message': 'Please log in to save and customize your video invitation.',
            'login_url': '/login/',
        }, status=401)

    try:
        data = json.loads(request.body)
        video_id = data.get('video_id')
        project_id = data.get('project_id')
        clips_data = data.get('clips', [])
        if not isinstance(clips_data, list) or len(clips_data) > 50:
            return JsonResponse({'status': 'error', 'message': 'Invalid clips data.'}, status=400)
        bride_name = str(data.get('bride_name', ''))[:150]
        groom_name = str(data.get('groom_name', ''))[:150]
        wedding_date = str(data.get('wedding_date', ''))[:100]
        venue = str(data.get('venue', ''))[:250]
        bride_face_url = str(data.get('bride_face_url', ''))[:400]
        groom_face_url = str(data.get('groom_face_url', ''))[:400]

        template = get_object_or_404(VideoTemplate, video_id=video_id)
        user = request.user

        if project_id:
            project = get_object_or_404(VideoProject, pk=project_id)
            if not _can_access_video_project(request, project):
                return JsonResponse({'status': 'error', 'message': 'Permission denied.'}, status=403)
            if project.user_id is None:
                project.user = user
            project.custom_clips_data = clips_data
            project.bride_name = bride_name
            project.groom_name = groom_name
            project.wedding_date = wedding_date
            project.venue = venue
            if bride_face_url:
                project.bride_face_url = bride_face_url
            if groom_face_url:
                project.groom_face_url = groom_face_url
            project.save()
        else:
            title = (
                f"{bride_name} & {groom_name} Video Invitation"
                if bride_name and groom_name
                else f"Video Invitation - {template.title}"
            )
            project = VideoProject.objects.create(
                user=user,
                template=template,
                title=title,
                bride_name=bride_name,
                groom_name=groom_name,
                wedding_date=wedding_date,
                venue=venue,
                bride_face_url=bride_face_url,
                groom_face_url=groom_face_url,
                custom_clips_data=clips_data,
                status='draft',
            )

        return JsonResponse({
            'status': 'success',
            'project_id': project.pk,
            'redirect_url': f'/video-projects/{project.pk}/',
        })
    except (ValueError, KeyError, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Invalid project payload.'}, status=400)


def api_render_video_project(request, project_id):
    """
    Triggers native Digital Video Invitation rendering engine asynchronously.
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'POST required'}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({
            'status': 'error',
            'code': 'login_required',
            'message': 'Please log in to render your video invitation.',
            'login_url': '/login/',
        }, status=401)

    try:
        data = json.loads(request.body) if request.body else {}
        order_type = data.get('type', 'order')

        project = get_object_or_404(VideoProject, pk=project_id)
        if not _can_access_video_project(request, project):
            return JsonResponse({'status': 'error', 'message': 'Permission denied.'}, status=403)
        if project.user_id is None:
            project.user = request.user
        project.status = 'processing'
        is_skuser = request.user.is_authenticated and request.user.username == 'skcards123'
        project.is_watermarked = (
            order_type == 'draft'
            and not is_skuser
            and not request.user.is_staff
            and not request.user.is_superuser
        )
        project.save()

        VideoInvitationEngine.render_project_async(project.pk, order_type)

        return JsonResponse({
            'status': 'processing',
            'project_id': project.pk,
            'redirect_url': f'/video-projects/{project.pk}/',
            'message': 'Rendering initiated',
        })
    except (ValueError, KeyError, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Invalid render payload.'}, status=400)


def api_video_project_status(request, project_id):
    """Status polling endpoint reporting render progress, stage, and output URL."""
    project = get_object_or_404(VideoProject, pk=project_id)
    if not _can_access_video_project(request, project):
        return JsonResponse({'status': 'error', 'message': 'Permission denied.'}, status=403)
    progress_info = VideoInvitationEngine.get_project_progress(project.pk)

    stage = progress_info.get('stage') or getattr(project, 'render_stage', '')
    if not stage:
        stage = 'completed' if project.status == 'completed' else project.status

    if progress_info.get('progress') is not None:
        progress = progress_info.get('progress')
    else:
        progress = getattr(project, 'render_progress', 100 if project.status == 'completed' else 0)

    video_url = progress_info.get('video_url') or project.rendered_video_url

    return JsonResponse({
        'status': project.status,
        'stage': stage,
        'progress': progress,
        'progress_percentage': progress,
        'is_watermarked': project.is_watermarked,
        'video_url': video_url,
        'title': project.title,
    })


def api_video_preview_frame(request, project_id):
    """Lightweight, high-speed preview composite API (< 250ms)."""
    t_start = time.time()
    try:
        project = get_object_or_404(VideoProject, pk=project_id)
        if project.status == 'draft' and not _can_access_video_project(request, project):
            return JsonResponse({'status': 'error', 'message': 'Permission denied.'}, status=403)
        try:
            scene_idx = max(0, int(request.GET.get('scene', 0)))
        except (TypeError, ValueError):
            scene_idx = 0
        is_animated = request.GET.get('animated', '').lower() in ('1', 'true', 'yes')
        fmt = request.GET.get('format', '').lower()
        is_watermarked = project.is_watermarked

        wants_json = (fmt == 'json') or (
            'application/json' in request.headers.get('Accept', '') and fmt != 'image'
        )

        if wants_json and not request.GET.get('render_image'):
            img_url = f"/api/video/project/{project.pk}/preview-frame/?scene={scene_idx}"
            if is_animated:
                img_url += "&animated=1"
            return JsonResponse({
                'status': 'success',
                'type': 'instant_preview',
                'project_id': project.pk,
                'scene_index': scene_idx,
                'preview_url': img_url,
                'is_watermarked': is_watermarked,
                'status_display': 'Instant Preview (Ready < 250ms)',
                'full_render_status': project.status,
                'full_render_progress': getattr(project, 'render_progress', 0),
            })

        img_bytes, mime = VideoInvitationEngine.render_fast_preview(
            project_id=project.pk,
            scene_index=scene_idx,
            width=540,
            height=960,
            is_watermarked=is_watermarked,
            animated=is_animated,
        )

        response = HttpResponse(img_bytes, content_type=mime)
        response['Cache-Control'] = 'public, max-age=15'
        response['X-Render-Time-Ms'] = f"{(time.time() - t_start)*1000:.1f}"
        return response

    except VideoProject.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Project not found'}, status=404)
    except Exception as e:
        logger.error(f"api_video_preview_frame error: {e}", exc_info=True)
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


def api_upload_face(request):
    """Receives face portrait photo, extracts head cutout, and saves to media/face_cutouts/."""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'POST required'}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({
            'status': 'error',
            'code': 'login_required',
            'message': 'Please log in to upload face cutout photos.',
            'login_url': '/login/',
        }, status=401)

    if len(request.body or b'') > 5 * 1024 * 1024:
        return JsonResponse({'status': 'error', 'message': 'Upload exceeds 5 MB limit.'}, status=413)

    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
            img_data = data.get('image', '')
            role_raw = str(data.get('role', 'cutout')).lower()
        else:
            img_data = request.FILES.get('image') or request.POST.get('image', '')
            role_raw = str(request.POST.get('role', 'cutout')).lower()

        role = 'bride' if 'bride' in role_raw else ('groom' if 'groom' in role_raw else 'cutout')
        cutout_img = FaceRecognitionService.extract_head_cutout(img_data, output_size=(400, 450), role=role)

        buffer = io.BytesIO()
        cutout_img.save(buffer, format='PNG')
        filename = f"face_cutouts/{role}_{uuid.uuid4().hex}.png"
        saved_path = default_storage.save(filename, ContentFile(buffer.getvalue()))
        file_url = default_storage.url(saved_path)

        return JsonResponse({
            'status': 'success',
            'url': file_url,
            'cutout_url': file_url,
            'role': role,
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


def api_auto_detect_face(request):
    """Automated YuNet facial detection & head cutout extraction endpoint."""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'POST required'}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({
            'status': 'error',
            'code': 'login_required',
            'message': 'Please log in to use face auto-detection.',
            'login_url': '/login/',
        }, status=401)

    if len(request.body or b'') > 5 * 1024 * 1024:
        return JsonResponse({'status': 'error', 'message': 'Upload exceeds 5 MB limit.'}, status=413)

    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
            img_data = data.get('image', '')
            role_raw = str(data.get('role', 'bride')).lower()
        else:
            img_data = request.FILES.get('image') or request.POST.get('image', '')
            role_raw = str(request.POST.get('role', 'bride')).lower()

        role = 'bride' if 'bride' in role_raw else ('groom' if 'groom' in role_raw else 'cutout')
        detection = FaceRecognitionService.detect_face(img_data)
        cutout_img = FaceRecognitionService.extract_head_cutout(img_data, output_size=(400, 450), role=role)

        buffer = io.BytesIO()
        cutout_img.save(buffer, format='PNG')
        filename = f"face_cutouts/{role}_{uuid.uuid4().hex}.png"
        saved_path = default_storage.save(filename, ContentFile(buffer.getvalue()))
        file_url = default_storage.url(saved_path)

        return JsonResponse({
            'status': 'success',
            'bbox': detection['bbox'] if detection else None,
            'landmarks': detection['landmarks'] if detection else None,
            'confidence': detection['confidence'] if detection else 0.0,
            'detected_by': detection.get('detected_by', 'yunet') if detection else 'none',
            'cutout_url': file_url,
            'url': file_url,
            'role': role,
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


def video_project_detail(request, project_id):
    """Renders finished video invitation preview, download, and WhatsApp share page."""
    project = get_object_or_404(VideoProject, pk=project_id)
    if (
        request.user.is_authenticated
        and (request.user.username == 'skcards123' or request.user.is_staff or request.user.is_superuser)
    ) or (project.user and project.user.username == 'skcards123'):
        if project.is_watermarked:
            project.is_watermarked = False
            project.save(update_fields=['is_watermarked'])

    share_msg = (
        f"💍 You're warmly invited to our Wedding Celebration! "
        f"Check out our video invitation here: {request.build_absolute_uri()}"
    )

    return render(request, 'digital_videos/video_project_detail.html', {
        'project': project,
        'whatsapp_msg': share_msg,
    })


@require_POST
def api_submit_rsvp(request):
    """AJAX endpoint for guests to submit RSVPs from the Bento Itinerary page."""
    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = request.POST

        guest_name = data.get('guest_name', '').strip()
        if not guest_name:
            return JsonResponse({'status': 'error', 'message': 'Please provide your full name.'}, status=400)

        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        attendance_status = data.get('attendance_status', 'attending')
        if attendance_status not in ['attending', 'declined', 'tentative']:
            attendance_status = 'attending'

        try:
            party_size = int(data.get('party_size', 1))
            party_size = max(1, min(party_size, 10))
        except (ValueError, TypeError):
            party_size = 1

        events_attending = data.get('events_attending', [])
        if isinstance(events_attending, str):
            try:
                events_attending = json.loads(events_attending)
            except Exception:
                events_attending = [e.strip() for e in events_attending.split(',') if e.strip()]

        dietary_preference = data.get('dietary_preference', '').strip()
        wishes_message = data.get('wishes_message', '').strip()

        project_id = data.get('project_id')
        project = None
        if project_id:
            project = VideoProject.objects.filter(pk=project_id).first()

        rsvp = GuestRSVP.objects.create(
            project=project,
            guest_name=guest_name,
            phone=phone,
            email=email,
            attendance_status=attendance_status,
            party_size=party_size,
            events_attending=events_attending,
            dietary_preference=dietary_preference,
            wishes_message=wishes_message,
        )

        status_display = rsvp.get_attendance_status_display()
        return JsonResponse({
            'status': 'success',
            'message': f'Thank you, {guest_name}! Your response ({status_display}) has been recorded.',
            'rsvp_id': rsvp.id,
            'guest_name': rsvp.guest_name,
            'attendance_status': rsvp.attendance_status,
            'status_display': status_display,
            'party_size': rsvp.party_size,
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
