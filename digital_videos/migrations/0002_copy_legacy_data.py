from django.db import migrations


def copy_legacy_digital_videos(apps, schema_editor):
    existing_tables = schema_editor.connection.introspection.table_names()
    with schema_editor.connection.cursor() as cursor:
        if 'cards_videotemplate' in existing_tables and 'digital_videos_videotemplate' in existing_tables:
            cursor.execute('SELECT COUNT(*) FROM digital_videos_videotemplate')
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    """
                    INSERT INTO digital_videos_videotemplate (
                        id, video_id, title, category, description,
                        thumbnail_url, preview_url, price, has_caricature,
                        raw_json, is_active, is_featured, created_at
                    )
                    SELECT
                        id, video_id, title, category, description,
                        thumbnail_url, preview_url, price, has_caricature,
                        raw_json, is_active, is_featured, created_at
                    FROM cards_videotemplate
                    """
                )

        if 'cards_videoproject' in existing_tables and 'digital_videos_videoproject' in existing_tables:
            cursor.execute('SELECT COUNT(*) FROM digital_videos_videoproject')
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    """
                    INSERT INTO digital_videos_videoproject (
                        id, title, bride_name, groom_name, wedding_date, venue,
                        custom_clips_data, bride_face_url, groom_face_url, status,
                        render_stage, render_progress, is_watermarked, rendered_video_url,
                        created_at, updated_at, user_id, template_id
                    )
                    SELECT
                        id, title, bride_name, groom_name, wedding_date, venue,
                        custom_clips_data, bride_face_url, groom_face_url, status,
                        render_stage, render_progress, is_watermarked, rendered_video_url,
                        created_at, updated_at, user_id, template_id
                    FROM cards_videoproject
                    """
                )

        if 'cards_guestrsvp' in existing_tables and 'digital_videos_guestrsvp' in existing_tables:
            cursor.execute('SELECT COUNT(*) FROM digital_videos_guestrsvp')
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    """
                    INSERT INTO digital_videos_guestrsvp (
                        id, guest_name, phone, email, attendance_status,
                        party_size, events_attending, dietary_preference,
                        wishes_message, created_at, project_id
                    )
                    SELECT
                        id, guest_name, phone, email, attendance_status,
                        party_size, events_attending, dietary_preference,
                        wishes_message, created_at, project_id
                    FROM cards_guestrsvp
                    """
                )


class Migration(migrations.Migration):

    dependencies = [
        ('digital_videos', '0001_initial'),
        ('cards', '0007_detach_modular_models'),
    ]

    operations = [
        migrations.RunPython(copy_legacy_digital_videos, migrations.RunPython.noop),
    ]
