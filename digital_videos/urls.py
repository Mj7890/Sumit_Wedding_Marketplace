from django.urls import path
from . import views

urlpatterns = [
    path('video-invitations/', views.video_catalog, name='video_catalog'),
    path('video-studio/<int:video_id>/', views.video_studio, name='video_studio'),
    path('video-projects/<int:project_id>/', views.video_project_detail, name='video_project_detail'),
    path('api/video/save-project/', views.api_save_video_project, name='api_save_video_project'),
    path('api/video/render/<int:project_id>/', views.api_render_video_project, name='api_render_video_project'),
    path('api/video/project/<int:project_id>/status/', views.api_video_project_status, name='api_video_project_status'),
    path('api/video/project/<int:project_id>/preview-frame/', views.api_video_preview_frame, name='api_video_preview_frame'),
    path('api/video/project-status/<int:project_id>/', views.api_video_project_status, name='api_video_project_status_alias'),
    path('api/video/upload-face/', views.api_upload_face, name='api_upload_face'),
    path('api/video/auto-detect-face/', views.api_auto_detect_face, name='api_auto_detect_face'),
    path('api/rsvp/', views.api_submit_rsvp, name='api_submit_rsvp'),
]
