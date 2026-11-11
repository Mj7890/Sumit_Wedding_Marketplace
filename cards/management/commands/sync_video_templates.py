import time
import requests
from django.core.management.base import BaseCommand
from cards.models import VideoTemplate


class Command(BaseCommand):
    help = 'Sync wedding video invitation templates into the Digital Video Invitation Engine'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=25, help='Number of templates to import (default: 25)')
        parser.add_argument('--category', type=str, default='', help='Specific category filter (e.g. "Wedding")')

    def handle(self, *args, **options):
        limit = options['limit']
        filter_cat = options['category'].lower()

        self.stdout.write(self.style.NOTICE('Connecting to Video Template catalog...'))
        try:
            r = requests.get('https://invitoai.com/invito/api/video_list.php', timeout=15)
            r.raise_for_status()
            data = r.json()
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Failed to fetch video list: {e}'))
            return

        cat_list = data.get('result', {}).get('data', [])
        target_categories = [
            'Wedding', 'Haldi - Mehendi Ceremony', 'Sangeet Ceremony',
            'Engagement | Ring Ceremony', 'Reception Party', 'Rajasthani Wedding',
            'Sikh Wedding', 'Muslim Wedding', 'South Indian Wedding',
            'Bengali Wedding', 'Marathi Wedding', 'Christian Wedding',
            'Jain Wedding', 'Gujarati Wedding'
        ]

        imported_count = 0
        skipped_count = 0

        for cat_obj in cat_list:
            cat_name = cat_obj.get('category', '')
            if filter_cat:
                if filter_cat not in cat_name.lower():
                    continue
            else:
                if not any(tc.lower() in cat_name.lower() for tc in target_categories):
                    continue

            videos = cat_obj.get('videos', [])
            self.stdout.write(f"\nProcessing category: {cat_name} ({len(videos)} videos available)")

            for v in videos:
                if limit and imported_count >= limit:
                    break

                vid = v.get('videoId')
                if not vid:
                    continue

                # Check if already imported
                existing = VideoTemplate.objects.filter(video_id=vid).first()
                if existing:
                    skipped_count += 1
                    continue

                title = v.get('title', f'Wedding Video-{vid}').replace('\t', ' ')
                desc = v.get('description', '')
                price = v.get('price', 399)
                link = v.get('link', '')

                thumb_url = ''
                preview_url = ''
                if '|' in link:
                    parts = link.split('|')
                    thumb_url = parts[0].strip()
                    preview_url = parts[1].strip()
                elif link:
                    thumb_url = link.strip()

                try:
                    time.sleep(0.15)
                    det_r = requests.get(f'https://invitoai.com/invito/api/video_details.php?videoId={vid}', timeout=10)
                    if det_r.status_code == 200:
                        det_data = det_r.json()
                        v_obj = det_data.get('result', {}).get('video', {})
                        raw_json = v_obj.get('json', {})
                        has_caricature = raw_json.get('caricature', False)
                    else:
                        raw_json = {}
                        has_caricature = False
                except Exception as ex:
                    self.stdout.write(self.style.WARNING(f"  Warning fetching details for {vid}: {ex}"))
                    raw_json = {}
                    has_caricature = False

                VideoTemplate.objects.create(
                    video_id=vid,
                    title=title,
                    category=cat_name,
                    description=desc,
                    thumbnail_url=thumb_url,
                    preview_url=preview_url,
                    price=price,
                    has_caricature=has_caricature,
                    raw_json=raw_json,
                    is_active=True,
                    is_featured=(imported_count < 4),
                )
                imported_count += 1
                self.stdout.write(self.style.SUCCESS(f"  [+] Imported: {title} (ID: {vid})"))

        self.stdout.write(self.style.SUCCESS(
            f"\nSync complete: {imported_count} imported, {skipped_count} skipped."
        ))
