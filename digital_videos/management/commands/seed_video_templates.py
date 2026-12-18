from django.core.management.base import BaseCommand
from digital_videos.models import VideoTemplate

OWNED_DIGITAL_TEMPLATES = {
    'royal_arch': '/media/video_templates/scene1_royal_arch.jpg',
    'couple_caricature': '/media/video_templates/scene2_couple_caricature.jpg',
    'celebration': '/media/video_templates/scene3_festive_celebration.jpg',
    'royal_mandap': '/media/video_templates/scene4_royal_mandap.jpg',
    'floral_garden': '/media/video_templates/scene_floral_garden.jpg',
    'bengali_alpona': '/media/video_templates/scene_bengali_alpona.jpg',
    'gujarati_bandhani': '/media/video_templates/scene_gujarati_bandhani.jpg',
    'jain_pavilion': '/media/video_templates/scene_jain_pavilion.jpg',
    'buddhist_prayer': '/media/video_templates/scene_buddhist_prayer.jpg',
    'punjabi_dhol': '/media/video_templates/scene_punjabi_dhol.jpg',
    'modern_lovestory': '/media/video_templates/scene_modern_lovestory.jpg',
}

CATEGORY_THEMES = {
    'Custom Love Story Wedding': {
        'thumb': '/media/video_templates/thumb_custom_love_story.jpg',
        'sc1': OWNED_DIGITAL_TEMPLATES['modern_lovestory'],
        'sc2': OWNED_DIGITAL_TEMPLATES['couple_caricature'],
        'sc3': OWNED_DIGITAL_TEMPLATES['celebration'],
        'sc4': OWNED_DIGITAL_TEMPLATES['royal_arch'],
        'heading': 'THE BEGINNING OF FOREVER',
        'blessing': 'Every love story is beautiful, but ours is our favorite',
        'tagline': 'TWO HEARTS • ONE SOUL',
        'couples': ['Ananya & Rohan', 'Meera & Siddharth', 'Tara & Kabir'],
        'sub': 'Are getting married!',
        'event1': '🍸 Sundowner & Cocktail Night: 6:00 PM',
        'event2': '✨ Sangeet & Starlight Gala: 8:30 PM',
        'venue': 'The Glasshouse Conservatory\nAerocity, New Delhi',
        'rsvp': 'RSVP: Malhotra & Kapoor Families • +91 93157 05376',
        'accent': '#ffd700',
        'particle_s1': 'fairy_sparkles',
        'particle_s3': 'gold_confetti',
    },
    'Christian Wedding': {
        'thumb': '/media/video_templates/thumb_christian_wedding.jpg',
        'sc1': OWNED_DIGITAL_TEMPLATES['floral_garden'],
        'sc2': OWNED_DIGITAL_TEMPLATES['modern_lovestory'],
        'sc3': OWNED_DIGITAL_TEMPLATES['floral_garden'],
        'sc4': OWNED_DIGITAL_TEMPLATES['modern_lovestory'],
        'heading': 'HEAVENLY BLESSINGS',
        'blessing': 'What God has joined together, let no one separate',
        'tagline': 'TWO HEARTS • ONE LIFETIME',
        'couples': ['Grace & Jonathan', 'Clara & Matthew', 'Hannah & Daniel'],
        'sub': 'Request the honor of your presence at their wedding',
        'event1': '💍 Nuptial Mass & Vows: 4:30 PM',
        'event2': '🥂 Cathedral Reception & Toast: 7:30 PM',
        'venue': "St. Mary's Cathedral & Conservatory\nRichmond Hill, Bengaluru",
        'rsvp': "RSVP: D'Souza & Fernandes Families • +91 98450 12345",
        'accent': '#fde68a',
        'particle_s1': 'fairy_sparkles',
        'particle_s3': 'rose_petals',
    },
    'Bengali Wedding': {
        'thumb': '/media/video_templates/thumb_bengali_wedding.jpg',
        'sc1': OWNED_DIGITAL_TEMPLATES['bengali_alpona'],
        'sc2': OWNED_DIGITAL_TEMPLATES['couple_caricature'],
        'sc3': OWNED_DIGITAL_TEMPLATES['bengali_alpona'],
        'sc4': OWNED_DIGITAL_TEMPLATES['royal_mandap'],
        'heading': '॥ শুভ বিবাহ ॥ SHUBHO BIYE',
        'blessing': 'With the blessings of Maa Durga and our beloved elders',
        'tagline': 'SHUBHO DRISHTI • SAAT PAAK',
        'couples': ['Roshni & Anirban', 'Subhashree & Sourav', 'Rituparna & Debashis'],
        'sub': 'Warmly invite you to celebrate their Bengali Wedding',
        'event1': '🌼 Aiburo Bhaat & Gaye Holud: 10:30 AM',
        'event2': '🌺 Sindoor Daan & Bou Bhaat: 7:30 PM',
        'venue': 'Rajbari Heritage Courtyard\nPark Street, Kolkata',
        'rsvp': 'RSVP: Chatterjee & Banerjee Families • +91 98300 44120',
        'accent': '#ffd700',
        'particle_s1': 'rose_petals',
        'particle_s3': 'marigold_shower',
    },
    'Gujarati Wedding': {
        'thumb': '/media/video_templates/thumb_gujarati_wedding.jpg',
        'sc1': OWNED_DIGITAL_TEMPLATES['gujarati_bandhani'],
        'sc2': OWNED_DIGITAL_TEMPLATES['couple_caricature'],
        'sc3': OWNED_DIGITAL_TEMPLATES['gujarati_bandhani'],
        'sc4': OWNED_DIGITAL_TEMPLATES['royal_mandap'],
        'heading': '॥ શ્રી ગણેશાય નમઃ ॥',
        'blessing': 'With the divine blessings of Kuldevi and our elders',
        'tagline': 'SHUBH LAGNA • HASTAMELAP',
        'couples': ['Kajal & Harsh', 'Drashti & Parth', 'Bhumi & Devansh'],
        'sub': 'Cordially invite you to celebrate their Gujarati Vivah',
        'event1': '🪔 Mandap Muhurat & Haldi: 10:00 AM',
        'event2': '💃 Garba & Dandiya Raas Night: 8:00 PM',
        'venue': 'Lakshmi Vilas Heritage Haveli\nUdaipur / Ahmedabad',
        'rsvp': 'RSVP: Patel & Desai Families • +91 98250 77410',
        'accent': '#fbbf24',
        'particle_s1': 'marigold_shower',
        'particle_s3': 'gold_confetti',
    },
    'Jain Wedding': {
        'thumb': '/media/video_templates/thumb_jain_wedding.jpg',
        'sc1': OWNED_DIGITAL_TEMPLATES['jain_pavilion'],
        'sc2': OWNED_DIGITAL_TEMPLATES['couple_caricature'],
        'sc3': OWNED_DIGITAL_TEMPLATES['jain_pavilion'],
        'sc4': OWNED_DIGITAL_TEMPLATES['royal_mandap'],
        'heading': '॥ णमो अरिहंताणं ॥ SHUBH LAGNA',
        'blessing': 'With the sacred Navkar Mantra blessings of our ancestors',
        'tagline': 'LAGNA PATRIKA • SACRED BOND',
        'couples': ['Nidhi & Arihant', 'Prachi & Jinay', 'Komal & Rishabh'],
        'sub': 'Joyfully invite you to their serene Jain Wedding',
        'event1': '🌿 Chaak, Mehendi & Bhakti Sangeet: 11:00 AM',
        'event2': '✨ Haldi & Swaruchi Bhoj: 7:00 PM',
        'venue': 'Shwetambar Marble Courtyard\nJaipur, Rajasthan',
        'rsvp': 'RSVP: Oswal & Kothari Families • +91 98290 61234',
        'accent': '#fef3c7',
        'particle_s1': 'fairy_sparkles',
        'particle_s3': 'rose_petals',
    },
    'Buddhist Wedding': {
        'thumb': '/media/video_templates/thumb_buddhist_wedding.jpg',
        'sc1': OWNED_DIGITAL_TEMPLATES['buddhist_prayer'],
        'sc2': OWNED_DIGITAL_TEMPLATES['buddhist_prayer'],
        'sc3': OWNED_DIGITAL_TEMPLATES['celebration'],
        'sc4': OWNED_DIGITAL_TEMPLATES['buddhist_prayer'],
        'heading': 'OM MANI PADME HUM',
        'blessing': 'With serene blessings of harmony, peace and compassion',
        'tagline': 'HARMONIOUS SOULS • SACRED UNION',
        'couples': ['Tenzin & Dorje', 'Pema & Sonam', 'Karmila & Nawang'],
        'sub': 'Invite you to witness their Himalayan wedding vows',
        'event1': '🪷 Morning Tea Blessing & Prayers: 9:30 AM',
        'event2': '✨ Candlelight Celebration Banquet: 6:30 PM',
        'venue': 'Serene Monastery Terrace Gardens\nGangtok, Sikkim',
        'rsvp': 'RSVP: Bhutia & Sherpa Families • +91 94340 55890',
        'accent': '#fde68a',
        'particle_s1': 'fairy_sparkles',
        'particle_s3': 'rose_petals',
    },
}

ALT_SCENE4_BY_VARIANT = [
    None,
    OWNED_DIGITAL_TEMPLATES['royal_arch'],
    OWNED_DIGITAL_TEMPLATES['floral_garden'],
]


class Command(BaseCommand):
    help = 'Seed owned wedding video invitation templates with category-distinct scenes and couple face swap'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Seeding category-distinct wedding video templates...'))
        updated = 0
        for vt in VideoTemplate.objects.exclude(category='Free Video Invitations'):
            cat = vt.category or 'Custom Love Story Wedding'
            theme = CATEGORY_THEMES.get(cat, CATEGORY_THEMES['Custom Love Story Wedding'])
            variant = int(vt.video_id) % len(theme['couples'])
            couple_name = theme['couples'][variant]
            sc1_img = theme['sc1']
            sc4_img = ALT_SCENE4_BY_VARIANT[variant] or theme['sc4']
            accent = theme['accent']

            vt.thumbnail_url = theme['thumb']
            vt.has_caricature = True
            vt.raw_json = {
                "videoId": str(vt.video_id),
                "price": int(vt.price) if vt.price is not None else 399,
                "caricature": True,
                "clips": [
                    {
                        "name": f"Scene 1 - {cat.replace(' Wedding', '')} Welcome",
                        "image": sc1_img,
                        "clipDuration": 5,
                        "has_characters": False,
                        "motionPreset": "royal_namaste",
                        "particlePreset": theme['particle_s1'],
                        "text": [
                            {"name": "S1_Heading", "text": theme['heading'], "top": 300, "left": 540, "fontSize": 52, "color": accent, "fontFamily": "Cinzel", "textAlign": "center"},
                            {"name": "S1_Blessing", "text": theme['blessing'], "top": 1380, "left": 540, "fontSize": 34, "color": "#fef3c7", "fontFamily": "Georgia", "textAlign": "center"}
                        ]
                    },
                    {
                        "name": "Scene 2 - Couple Story & Face Swap",
                        "image": theme['sc2'],
                        "clipDuration": 8,
                        "has_characters": True,
                        "motionPreset": "gentle_sway",
                        "particlePreset": "rose_petals",
                        "characterList": [
                            {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                            {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                        ],
                        "text": [
                            {"name": "S2_Tagline", "text": theme['tagline'], "top": 240, "left": 540, "fontSize": 40, "color": accent, "fontFamily": "Cinzel", "textAlign": "center"},
                            {"name": "S2_Couple", "text": couple_name, "top": 460, "left": 540, "fontSize": 66, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                            {"name": "S2_Sub", "text": theme['sub'], "top": 560, "left": 540, "fontSize": 34, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"}
                        ]
                    },
                    {
                        "name": "Scene 3 - Ceremonies & Auspicious Dates",
                        "image": theme['sc3'],
                        "clipDuration": 6,
                        "has_characters": True,
                        "motionPreset": "sangeet_bounce",
                        "particlePreset": theme['particle_s3'],
                        "characterList": [
                            {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                            {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                        ],
                        "text": [
                            {"name": "S3_Event1", "text": theme['event1'], "top": 490, "left": 540, "fontSize": 38, "color": accent, "fontFamily": "Georgia", "textAlign": "center"},
                            {"name": "S3_Event2", "text": theme['event2'], "top": 680, "left": 540, "fontSize": 38, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                            {"name": "S3_Date", "text": "Friday, 18th December 2026", "top": 930, "left": 540, "fontSize": 46, "color": "#fde68a", "fontFamily": "Cinzel", "textAlign": "center"}
                        ]
                    },
                    {
                        "name": "Scene 4 - Sacred Ceremony & Venue",
                        "image": sc4_img,
                        "clipDuration": 6,
                        "has_characters": False,
                        "motionPreset": "varmala_lean",
                        "particlePreset": "rose_petals",
                        "text": [
                            {"name": "S4_Heading", "text": f"{cat.upper()} • VENUE", "top": 400, "left": 540, "fontSize": 48, "color": accent, "fontFamily": "Cinzel", "textAlign": "center"},
                            {"name": "S4_Venue", "text": theme['venue'], "top": 690, "left": 540, "fontSize": 44, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                            {"name": "S4_Rsvp", "text": theme['rsvp'], "top": 1380, "left": 540, "fontSize": 30, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"}
                        ]
                    }
                ]
            }
            vt.save()
            updated += 1

        self.stdout.write(self.style.SUCCESS(f'Successfully seeded {updated} owned video templates with category-distinct scenes!'))
        from django.core.management import call_command
        call_command('seed_free_video_templates')
