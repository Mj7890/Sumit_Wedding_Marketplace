from django.core.management.base import BaseCommand
from django.utils.text import slugify
from cards.models import Category, WeddingCard


CATEGORIES = [
    ('Hindu',        'hindu'),
    ('South Indian', 'south-indian'),
    ('Muslim',       'muslim'),
    ('Christian',    'christian'),
    ('Marathi',      'marathi'),
    ('Bengali',      'bengali'),
    ('Sikh',         'sikh'),
    ('Rajasthani',   'rajasthani'),
    ('Generic',      'generic'),
]

SAMPLE_CARDS = [
    # (name, cat_slug, palette, ornament, price, featured, image)
    ('Sacred Ganesh',       'hindu',        'gold',      '🕉',  1499, True,  'card_images/sacred-vedic-ganesh-heritage-card.jpg'),
    ('Vedic Bloom',         'hindu',        'floral',    '❦',   1299, True,  'card_images/blushing-pastel-floral-garden-romance.jpg'),
    ('Kolam Elegance',      'south-indian', 'botanical', '🌸',  1599, True,  'card_images/temple-gopuram-kolam-elegance.jpg'),
    ('Temple Gold',         'south-indian', 'gold',      '⚜',  1799, True,  'card_images/royal-farman-scroll-palace-suite.jpg'),
    ('Crescent & Stars',    'muslim',       'classic',   '✦',  1399, True,  'card_images/emerald-green-dholki-sangeet-folio.jpg'),
    ('Nikah Invitation',    'muslim',       'minimal',   '✿',  1199, False, 'card_images/classic-ivory-gold-leaf-suite.jpg'),
    ('Cross & Roses',       'christian',    'minimal',   '✝',  1299, False, 'card_images/subtle-pearl-minimalist-card.jpg'),
    ('Divine Grace',        'christian',    'floral',    '🌹',  1099, False, 'card_images/blushing-pastel-floral-garden-romance.jpg'),
    ('Warli Art',           'marathi',      'rustic',    '🌾',  1199, False, 'card_images/artisanal-kolkata-frescoes-suite.jpg'),
    ('Puneri Classic',      'marathi',      'gold',      '⚜',  1499, False, 'card_images/sacred-hindu-rites-shlok-card.jpg'),
    ('Alpona Design',       'bengali',      'botanical', '🌺',  1399, False, 'card_images/artisanal-kolkata-frescoes-suite.jpg'),
    ('Durga Blessing',      'bengali',      'floral',    '❦',   1299, False, 'card_images/dancing-ganesha-royal-folio.jpg'),
    ('Ik Onkar',            'sikh',         'gold',      '☬',  1599, False, 'card_images/royal-rajputana-palace-story.jpg'),
    ('Anand Karaj',         'sikh',         'minimal',   '✦',  1399, False, 'card_images/classic-ivory-gold-leaf-suite.jpg'),
    ('Rajputana Royale',    'rajasthani',   'rustic',    '🏰',  1999, True,  'card_images/jaipuri-miniature-palace-pavilion.jpg'),
    ('Jaipuri Miniature',   'rajasthani',   'gold',      '⚜',  1799, True,  'card_images/jaipuri-miniature-palace-pavilion.jpg'),
    ('Simple Elegance',     'generic',      'minimal',   '✦',   999, False, 'card_images/subtle-pearl-minimalist-card.jpg'),
    ('Classic Gold',        'generic',      'gold',      '❦',  1299, False, 'card_images/dancing-ganesha-royal-folio.jpg'),
]


class Command(BaseCommand):
    help = 'Seed correct categories and sample wedding cards'

    def handle(self, *args, **kwargs):
        # 1. Remove old incorrect categories
        old_slugs = ['floral', 'minimal', 'luxury', 'classic', 'rustic', 'botanical']
        deleted = Category.objects.filter(slug__in=old_slugs).delete()
        self.stdout.write(f'Removed old categories: {deleted}')

        # 2. Create correct categories
        cats = {}
        for name, slug in CATEGORIES:
            cat, created = Category.objects.get_or_create(
                slug=slug, defaults={'name': name}
            )
            cats[slug] = cat
            status = 'created' if created else 'exists'
            self.stdout.write(f'  ✔ {name} ({status})')

        self.stdout.write(self.style.SUCCESS(f'✔ {len(CATEGORIES)} categories ready'))

        # 3. Seed sample cards
        count = 0
        for name, cat_slug, palette, ornament, price, featured, image_rel in SAMPLE_CARDS:
            slug = slugify(name)
            card, created = WeddingCard.objects.get_or_create(
                slug=slug,
                defaults={
                    'name':        name,
                    'category':    cats[cat_slug],
                    'palette':     palette,
                    'ornament':    ornament,
                    'price':       price,
                    'is_featured': featured,
                    'is_active':   True,
                    'image':       image_rel,
                    'description': f'Beautiful {cats[cat_slug].name} wedding invitation card.',
                }
            )
            if created:
                count += 1
            elif not card.image:
                card.image = image_rel
                card.save()

        self.stdout.write(self.style.SUCCESS(f'✔ {count} new cards seeded!'))
