from decimal import Decimal
from django.core.management.base import BaseCommand
from digital_videos.models import VideoTemplate

FREE_TEMPLATES_DATA = [
    {
        "video_id": 3001,
        "title": "Royal Vedic Vivah (Free Edition)",
        "category": "Free Video Invitations",
        "description": "Sacred Vedic Vivah video invitation featuring royal palace arches, Sanskrit shlokas, couple face swap, marigold shower haldi, and royal mandap varmala pheras.",
        "thumbnail_url": "/media/video_templates/thumb_royal_wedding.jpg",
        "preview_url": "",
        "price": Decimal("0.00"),
        "has_caricature": True,
        "is_featured": True,
        "is_active": True,
        "raw_json": {
            "videoId": "3001",
            "price": 0,
            "caricature": True,
            "clips": [
                {
                    "name": "Scene 1 - Sacred Invocations",
                    "image": "/media/video_templates/scene1_royal_arch.jpg",
                    "clipDuration": 5,
                    "has_characters": False,
                    "motionPreset": "royal_namaste",
                    "particlePreset": "fairy_sparkles",
                    "text": [
                        {"name": "S1_Heading", "text": "|| श्री गणेशाय नमः ||", "top": 280, "left": 540, "fontSize": 56, "color": "#ffd700", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S1_Sub", "text": "वक्रतुण्ड महाकाय सूर्यकोटि समप्रभ\nनिर्विघ्नं कुरु मे देव सर्वकार्येषु सर्वदा", "top": 400, "left": 540, "fontSize": 32, "color": "#fef3c7", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S1_Blessing", "text": "With the heavenly blessings of our beloved ancestors and elders,\nwe warmly invite you to celebrate the holy union", "top": 1400, "left": 540, "fontSize": 30, "color": "#ffd97d", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 2 - Couple Story & Face Swap",
                    "image": "/media/video_templates/scene2_couple_caricature.jpg",
                    "clipDuration": 8,
                    "has_characters": True,
                    "motionPreset": "gentle_sway",
                    "particlePreset": "rose_petals",
                    "characterList": [
                        {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                        {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                    ],
                    "text": [
                        {"name": "S2_Tagline", "text": "TWO SOULS • UNITED IN DESTINY", "top": 230, "left": 540, "fontSize": 38, "color": "#ffd97d", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S2_Couple", "text": "Pooja & Aryan", "top": 450, "left": 540, "fontSize": 68, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S2_Sub", "text": "Are beginning their lifelong journey of love & companionship", "top": 550, "left": 540, "fontSize": 32, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 3 - Celebrations & Haldi-Sangeet",
                    "image": "/media/video_templates/scene3_festive_celebration.jpg",
                    "clipDuration": 6,
                    "has_characters": True,
                    "motionPreset": "seated_haldi",
                    "particlePreset": "marigold_shower",
                    "characterList": [
                        {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                        {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                    ],
                    "text": [
                        {"name": "S3_Event1", "text": "🌼 Shubh Haldi: 10:00 AM | Rangoli Courtyard", "top": 480, "left": 540, "fontSize": 38, "color": "#ffd700", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S3_Event2", "text": "✨ Sangeet & Mehendi: 7:00 PM | Royal Ballroom", "top": 680, "left": 540, "fontSize": 38, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S3_Date", "text": "Friday, 18th December 2026", "top": 930, "left": 540, "fontSize": 46, "color": "#fde68a", "fontFamily": "Cinzel", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 4 - Shubh Vivah Mandap",
                    "image": "/media/video_templates/scene4_royal_mandap.jpg",
                    "clipDuration": 6,
                    "has_characters": False,
                    "motionPreset": "varmala_lean",
                    "particlePreset": "rose_petals",
                    "text": [
                        {"name": "S4_Heading", "text": "SHUBH VIVAH & MANDAP PHERAS", "top": 380, "left": 540, "fontSize": 48, "color": "#ffd700", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S4_Time", "text": "Hastamelap & Varmala: 11:30 AM", "top": 470, "left": 540, "fontSize": 34, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S4_Venue", "text": "The Rajvilas Palace Heritage Resort\nJaipur, Rajasthan", "top": 720, "left": 540, "fontSize": 42, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S4_Rsvp", "text": "Warm regards: Sharma & Trivedi Families\nRSVP: +91 93157 05376", "top": 1380, "left": 540, "fontSize": 30, "color": "#fef3c7", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                }
            ]
        }
    },
    {
        "video_id": 3002,
        "title": "Pastel Floral Christian Nuptials (Free Edition)",
        "category": "Free Video Invitations",
        "description": "Botanical pastel garden wedding invitation with delicate blush roses, cathedral arches, couple face swap, cocktails celebration, and sacred holy matrimony vows.",
        "thumbnail_url": "/media/video_templates/thumb_christian_wedding.jpg",
        "preview_url": "",
        "price": Decimal("0.00"),
        "has_caricature": True,
        "is_featured": True,
        "is_active": True,
        "raw_json": {
            "videoId": "3002",
            "price": 0,
            "caricature": True,
            "clips": [
                {
                    "name": "Scene 1 - Heavenly Blessings",
                    "image": "/media/video_templates/scene_floral_garden.jpg",
                    "clipDuration": 5,
                    "has_characters": False,
                    "motionPreset": "royal_namaste",
                    "particlePreset": "fairy_sparkles",
                    "text": [
                        {"name": "S1_Heading", "text": "HEAVENLY BLESSINGS", "top": 280, "left": 540, "fontSize": 52, "color": "#ffd700", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S1_Scripture", "text": "“Therefore what God has joined together,\nlet no one separate.” — Mark 10:9", "top": 390, "left": 540, "fontSize": 32, "color": "#fef3c7", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S1_Blessing", "text": "Together with their families, invite you to share in their joy\nas they exchange vows of everlasting love", "top": 1400, "left": 540, "fontSize": 30, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 2 - Couple Story & Face Swap",
                    "image": "/media/video_templates/scene2_couple_caricature.jpg",
                    "clipDuration": 8,
                    "has_characters": True,
                    "motionPreset": "gentle_sway",
                    "particlePreset": "rose_petals",
                    "characterList": [
                        {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                        {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                    ],
                    "text": [
                        {"name": "S2_Tagline", "text": "TWO HEARTS • ONE LIFETIME", "top": 230, "left": 540, "fontSize": 38, "color": "#ffd97d", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S2_Couple", "text": "Grace & Jonathan", "top": 450, "left": 540, "fontSize": 68, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S2_Sub", "text": "Request the honor of your presence at their wedding", "top": 550, "left": 540, "fontSize": 32, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 3 - Celebrations (Cocktails & Rings)",
                    "image": "/media/video_templates/scene_floral_garden.jpg",
                    "clipDuration": 6,
                    "has_characters": True,
                    "motionPreset": "sangeet_bounce",
                    "particlePreset": "gold_confetti",
                    "characterList": [
                        {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                        {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                    ],
                    "text": [
                        {"name": "S3_Event1", "text": "💍 Ring Ceremony: 4:30 PM | Cathedral Nave", "top": 480, "left": 540, "fontSize": 38, "color": "#ffd700", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S3_Event2", "text": "🥂 Cocktails & Toast: 6:30 PM | Pine Grove Lawn", "top": 680, "left": 540, "fontSize": 38, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S3_Date", "text": "Saturday, 19th December 2026", "top": 930, "left": 540, "fontSize": 44, "color": "#fde68a", "fontFamily": "Cinzel", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 4 - Holy Matrimony Vows",
                    "image": "/media/video_templates/scene_modern_lovestory.jpg",
                    "clipDuration": 6,
                    "has_characters": False,
                    "motionPreset": "varmala_lean",
                    "particlePreset": "rose_petals",
                    "text": [
                        {"name": "S4_Heading", "text": "HOLY MATRIMONY & BANQUET", "top": 380, "left": 540, "fontSize": 48, "color": "#ffd700", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S4_Venue", "text": "St. Mary's Cathedral & Gardens\nRichmond Hill, Bangalore", "top": 680, "left": 540, "fontSize": 42, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S4_Rsvp", "text": "RSVP: D'Souza & Fernandes Families\nContact: +91 98450 12345", "top": 1380, "left": 540, "fontSize": 30, "color": "#fef3c7", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                }
            ]
        }
    },
    {
        "video_id": 3003,
        "title": "Punjabi Dhol & Sangeet Celebration (Free Edition)",
        "category": "Free Video Invitations",
        "description": "High-energy Punjabi wedding video invitation with dhol beats, festive marigold decor, bhangra dance bounce, and Anand Karaj wedding ceremony.",
        "thumbnail_url": "/media/video_templates/scene_punjabi_dhol.jpg",
        "preview_url": "",
        "price": Decimal("0.00"),
        "has_caricature": True,
        "is_featured": True,
        "is_active": True,
        "raw_json": {
            "videoId": "3003",
            "price": 0,
            "caricature": True,
            "clips": [
                {
                    "name": "Scene 1 - Shubh Shuruaat",
                    "image": "/media/video_templates/scene_punjabi_dhol.jpg",
                    "clipDuration": 5,
                    "has_characters": False,
                    "motionPreset": "royal_namaste",
                    "particlePreset": "marigold_shower",
                    "text": [
                        {"name": "S1_Heading", "text": "ੴ ਸਤਿਨਾਮੁ ਵਾਹਿਗੁਰੂ", "top": 270, "left": 540, "fontSize": 54, "color": "#ffd700", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S1_Sub", "text": "With the divine grace of Almighty Waheguru Ji", "top": 370, "left": 540, "fontSize": 34, "color": "#fef3c7", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S1_Blessing", "text": "Grewal & Dhillon families cordially invite you\nto celebrate the joyous wedding celebrations", "top": 1400, "left": 540, "fontSize": 30, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 2 - Couple Story & Face Swap",
                    "image": "/media/video_templates/scene2_couple_caricature.jpg",
                    "clipDuration": 8,
                    "has_characters": True,
                    "motionPreset": "gentle_sway",
                    "particlePreset": "gold_confetti",
                    "characterList": [
                        {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                        {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                    ],
                    "text": [
                        {"name": "S2_Tagline", "text": "SOHNI JODI • SHAADI DI RAUNAQAAN", "top": 230, "left": 540, "fontSize": 36, "color": "#ffd97d", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S2_Couple", "text": "Simran & Harpreet", "top": 450, "left": 540, "fontSize": 68, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S2_Sub", "text": "Are tying the knot with smiles, music & love!", "top": 550, "left": 540, "fontSize": 32, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 3 - Sangeet & Bhangra Night",
                    "image": "/media/video_templates/scene_punjabi_dhol.jpg",
                    "clipDuration": 6,
                    "has_characters": True,
                    "motionPreset": "sangeet_bounce",
                    "particlePreset": "gold_confetti",
                    "characterList": [
                        {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                        {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                    ],
                    "text": [
                        {"name": "S3_Event1", "text": "🥁 Jaggo & Sangeet Night: 7:30 PM", "top": 480, "left": 540, "fontSize": 40, "color": "#ffd700", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S3_Event2", "text": "✨ Dhol Beats, Boliyan & Bhangra All Night", "top": 680, "left": 540, "fontSize": 38, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S3_Date", "text": "Friday, 18th December 2026", "top": 930, "left": 540, "fontSize": 46, "color": "#fde68a", "fontFamily": "Cinzel", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 4 - Anand Karaj",
                    "image": "/media/video_templates/scene4_royal_mandap.jpg",
                    "clipDuration": 6,
                    "has_characters": False,
                    "motionPreset": "varmala_lean",
                    "particlePreset": "rose_petals",
                    "text": [
                        {"name": "S4_Heading", "text": "ANAND KARAJ & RECEPTION", "top": 380, "left": 540, "fontSize": 48, "color": "#ffd700", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S4_Time", "text": "Lavan Ceremony: 10:00 AM | Gurudwara Sahib", "top": 470, "left": 540, "fontSize": 34, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S4_Venue", "text": "The Grand Heritage Club & Farms\nGT Road, Ludhiana, Punjab", "top": 720, "left": 540, "fontSize": 42, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S4_Rsvp", "text": "RSVP: Sardar Gurdeep Singh Dhillon\n+91 98140 88221", "top": 1380, "left": 540, "fontSize": 30, "color": "#fef3c7", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                }
            ]
        }
    },
    {
        "video_id": 3004,
        "title": "Modern Minimalist Love Story (Free Edition)",
        "category": "Free Video Invitations",
        "description": "Contemporary aesthetic video wedding invitation with clean typography, chic couple caricatures, dinner & cocktails, and modern rooftop reception.",
        "thumbnail_url": "/media/video_templates/thumb_custom_love_story.jpg",
        "preview_url": "",
        "price": Decimal("0.00"),
        "has_caricature": True,
        "is_featured": True,
        "is_active": True,
        "raw_json": {
            "videoId": "3004",
            "price": 0,
            "caricature": True,
            "clips": [
                {
                    "name": "Scene 1 - The Beginning",
                    "image": "/media/video_templates/scene_modern_lovestory.jpg",
                    "clipDuration": 5,
                    "has_characters": False,
                    "motionPreset": "royal_namaste",
                    "particlePreset": "fairy_sparkles",
                    "text": [
                        {"name": "S1_Heading", "text": "THE BEGINNING OF FOREVER", "top": 280, "left": 540, "fontSize": 48, "color": "#ffd700", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S1_Sub", "text": "“Every love story is beautiful, but ours is our favorite.”", "top": 370, "left": 540, "fontSize": 32, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S1_Blessing", "text": "We cordially invite you to join us as we begin\nour journey together as husband and wife", "top": 1400, "left": 540, "fontSize": 30, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 2 - Couple Story & Face Swap",
                    "image": "/media/video_templates/scene2_couple_caricature.jpg",
                    "clipDuration": 8,
                    "has_characters": True,
                    "motionPreset": "gentle_sway",
                    "particlePreset": "gold_confetti",
                    "characterList": [
                        {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                        {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                    ],
                    "text": [
                        {"name": "S2_Tagline", "text": "TOGETHER IS A BEAUTIFUL PLACE TO BE", "top": 230, "left": 540, "fontSize": 36, "color": "#ffd97d", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S2_Couple", "text": "Tara & Kabir", "top": 450, "left": 540, "fontSize": 68, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S2_Sub", "text": "Save the date to celebrate and dance the night away", "top": 550, "left": 540, "fontSize": 32, "color": "#fde68a", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 3 - Dinner & Cocktails",
                    "image": "/media/video_templates/scene_modern_lovestory.jpg",
                    "clipDuration": 6,
                    "has_characters": True,
                    "motionPreset": "sangeet_bounce",
                    "particlePreset": "gold_confetti",
                    "characterList": [
                        {"role": "bride", "left": 340, "top": 635, "width": 175, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/bride_1_cutout.png"},
                        {"role": "groom", "left": 595, "top": 635, "width": 185, "height": 185, "rotate": 0, "face_url": "/media/face_cutouts/groom_1_cutout.png"}
                    ],
                    "text": [
                        {"name": "S3_Event1", "text": "🍸 Sunset Cocktails & Canapés: 6:00 PM", "top": 480, "left": 540, "fontSize": 36, "color": "#ffd700", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S3_Event2", "text": "🎵 Live Acoustic & Gourmet Dinner: 8:00 PM", "top": 680, "left": 540, "fontSize": 36, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S3_Date", "text": "Saturday, 19th December 2026", "top": 930, "left": 540, "fontSize": 44, "color": "#fde68a", "fontFamily": "Cinzel", "textAlign": "center"}
                    ]
                },
                {
                    "name": "Scene 4 - Reception & Forever",
                    "image": "/media/video_templates/scene1_royal_arch.jpg",
                    "clipDuration": 6,
                    "has_characters": False,
                    "motionPreset": "varmala_lean",
                    "particlePreset": "rose_petals",
                    "text": [
                        {"name": "S4_Heading", "text": "THE WEDDING & AFTER-PARTY", "top": 380, "left": 540, "fontSize": 48, "color": "#ffd700", "fontFamily": "Cinzel", "textAlign": "center"},
                        {"name": "S4_Venue", "text": "The Glasshouse Conservatory\nAerocity, New Delhi", "top": 680, "left": 540, "fontSize": 42, "color": "#ffffff", "fontFamily": "Georgia", "textAlign": "center"},
                        {"name": "S4_Rsvp", "text": "RSVP: Tara & Kabir\ntaraandkabir@example.com · +91 99887 76655", "top": 1380, "left": 540, "fontSize": 30, "color": "#fef3c7", "fontFamily": "Georgia", "textAlign": "center"}
                    ]
                }
            ]
        }
    }
]


class Command(BaseCommand):
    help = "Seed 4 Free Digital Video Templates (₹0.00 / FREE) into Video Invitation Catalog safely."

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Seeding Free Digital Video Invitation Templates..."))
        seeded_count = 0

        for tpl_data in FREE_TEMPLATES_DATA:
            vid_id = tpl_data["video_id"]
            defaults = {
                "title": tpl_data["title"],
                "category": tpl_data["category"],
                "description": tpl_data["description"],
                "thumbnail_url": tpl_data["thumbnail_url"],
                "preview_url": tpl_data["preview_url"],
                "price": tpl_data["price"],
                "has_caricature": tpl_data["has_caricature"],
                "is_featured": tpl_data["is_featured"],
                "is_active": tpl_data["is_active"],
                "raw_json": tpl_data["raw_json"],
            }
            obj, created = VideoTemplate.objects.update_or_create(
                video_id=vid_id,
                defaults=defaults,
            )
            action_str = "Created" if created else "Updated"
            self.stdout.write(
                self.style.SUCCESS(
                    f"  [{action_str}] ID: {obj.video_id} — '{obj.title}' (Price: ₹{obj.price}, Category: '{obj.category}')"
                )
            )
            seeded_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully seeded {seeded_count} Free Digital Video Invitation Templates without modifying existing records!"
            )
        )
