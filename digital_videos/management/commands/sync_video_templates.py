from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = 'Sync and refresh owned wedding video invitation templates in Digital Video Invitation Engine'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Synchronizing owned video templates...'))
        call_command('seed_video_templates')
        self.stdout.write(self.style.SUCCESS('Video templates synchronization complete.'))
