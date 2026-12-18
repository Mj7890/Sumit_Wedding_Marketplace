from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q, Value
from django.db.models.functions import Coalesce
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.text import slugify
from PIL import Image, UnidentifiedImageError

from orders.models import CartItem, OrderItem

from .forms import CustomizationForm, ReviewForm
from .models import Category, WeddingCard


SORT_OPTIONS = [
    ('newest', 'Newest First'),
    ('featured', 'Featured & Recommended'),
    ('popular', 'Most Popular'),
    ('top_rated', 'Top Rated (★)'),
    ('price_asc', 'Price: Low → High'),
    ('price_desc', 'Price: High → Low'),
    ('name_asc', 'Name: A → Z'),
    ('name_desc', 'Name: Z → A'),
    ('oldest', 'Oldest First'),
]


def _parse_decimal(raw_val):
    if not raw_val:
        return None
    try:
        val = Decimal(str(raw_val).strip())
        return val if val >= 0 else None
    except (InvalidOperation, ValueError):
        return None


def _build_marketplace_url(params_dict):
    base_url = reverse('marketplace')
    cleaned = {k: v for k, v in params_dict.items() if v not in (None, '')}
    if not cleaned:
        return base_url
    return f'{base_url}?{urlencode(cleaned)}'


def marketplace(request):
    cards = WeddingCard.objects.filter(is_active=True)
    category_slug = (request.GET.get('category') or '').strip()
    palette = (request.GET.get('palette') or '').strip()
    search = (request.GET.get('q') or '').strip()
    sort = (request.GET.get('sort') or 'newest').strip()
    if sort not in dict(SORT_OPTIONS):
        sort = 'newest'

    featured_only = (request.GET.get('featured') or '').strip().lower() in ('1', 'true', 'on', 'yes')
    budget = (request.GET.get('budget') or '').strip()
    min_price_raw = (request.GET.get('min_price') or '').strip()
    max_price_raw = (request.GET.get('max_price') or '').strip()

    if budget and not min_price_raw and not max_price_raw:
        if budget == '0-10':
            max_price_raw = '10'
        elif budget == '11-50':
            min_price_raw, max_price_raw = '11', '50'
        elif budget == '51-100':
            min_price_raw, max_price_raw = '51', '100'
        elif budget == '101-':
            min_price_raw = '101'

    min_price = _parse_decimal(min_price_raw)
    max_price = _parse_decimal(max_price_raw)

    if category_slug:
        cards = cards.filter(category__slug=category_slug)
    if palette:
        cards = cards.filter(palette=palette)
    if featured_only:
        cards = cards.filter(is_featured=True)
    if min_price is not None:
        cards = cards.filter(price__gte=min_price)
    if max_price is not None:
        cards = cards.filter(price__lte=max_price)
    if search:
        cards = cards.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(category__name__icontains=search)
        )

    cards = cards.annotate(
        avg_rating=Coalesce(Avg('reviews__rating'), Value(0.0)),
        review_count=Count('reviews', distinct=True),
        order_count=Count('orderitem', distinct=True),
    )

    if sort == 'featured':
        cards = cards.order_by('-is_featured', '-avg_rating', '-created_at', '-id')
    elif sort == 'popular':
        cards = cards.order_by('-order_count', '-review_count', '-avg_rating', '-created_at', '-id')
    elif sort == 'top_rated':
        cards = cards.order_by('-avg_rating', '-review_count', '-created_at', '-id')
    elif sort == 'price_asc':
        cards = cards.order_by('price', '-created_at', '-id')
    elif sort == 'price_desc':
        cards = cards.order_by('-price', '-created_at', '-id')
    elif sort == 'name_asc':
        cards = cards.order_by('name', 'id')
    elif sort == 'name_desc':
        cards = cards.order_by('-name', 'id')
    elif sort == 'oldest':
        cards = cards.order_by('created_at', 'id')
    else:
        cards = cards.order_by('-created_at', '-id')

    categories = list(Category.objects.all())
    palettes = WeddingCard.PALETTE_CHOICES

    base_params = {
        'q': search,
        'category': category_slug,
        'palette': palette,
        'min_price': min_price_raw,
        'max_price': max_price_raw,
        'featured': '1' if featured_only else '',
        'sort': sort if sort != 'newest' else '',
    }

    all_cards_url = _build_marketplace_url({**base_params, 'category': ''})
    category_links = []
    for cat in categories:
        category_links.append({
            'cat': cat,
            'url': _build_marketplace_url({**base_params, 'category': cat.slug}),
            'active': category_slug == cat.slug,
        })

    sort_pills = []
    sort_icons = {
        'newest': '🆕',
        'featured': '✨',
        'popular': '🔥',
        'top_rated': '⭐',
        'price_asc': '₹↑',
        'price_desc': '₹↓',
        'name_asc': 'A–Z',
        'name_desc': 'Z–A',
        'oldest': '🕰',
    }
    for val, label in SORT_OPTIONS:
        sort_pills.append({
            'value': val,
            'label': label,
            'icon': sort_icons.get(val, ''),
            'url': _build_marketplace_url({**base_params, 'sort': '' if val == 'newest' else val}),
            'active': sort == val,
        })

    palette_dict = dict(palettes)
    active_filters = []
    if category_slug:
        cat_label = next((c.name for c in categories if c.slug == category_slug), category_slug.title())
        active_filters.append({
            'label': f'Category: {cat_label}',
            'remove_url': _build_marketplace_url({**base_params, 'category': ''}),
        })
    if palette:
        active_filters.append({
            'label': f'Style: {palette_dict.get(palette, palette)}',
            'remove_url': _build_marketplace_url({**base_params, 'palette': ''}),
        })
    if featured_only:
        active_filters.append({
            'label': 'Featured Only',
            'remove_url': _build_marketplace_url({**base_params, 'featured': ''}),
        })
    if min_price_raw or max_price_raw:
        price_lbl = (
            f'Price: ₹{min_price_raw or "0"} – ₹{max_price_raw}'
            if max_price_raw
            else f'Price: ₹{min_price_raw}+'
        )
        active_filters.append({
            'label': price_lbl,
            'remove_url': _build_marketplace_url({**base_params, 'min_price': '', 'max_price': ''}),
        })
    if search:
        active_filters.append({
            'label': f'Search: "{search}"',
            'remove_url': _build_marketplace_url({**base_params, 'q': ''}),
        })
    if sort != 'newest':
        active_filters.append({
            'label': f'Sort: {dict(SORT_OPTIONS).get(sort, sort)}',
            'remove_url': _build_marketplace_url({**base_params, 'sort': ''}),
        })

    advanced_filter_count = sum([
        1 if palette else 0,
        1 if (min_price_raw or max_price_raw) else 0,
        1 if featured_only else 0,
    ])

    return render(request, 'cards/marketplace.html', {
        'cards': cards,
        'categories': categories,
        'category_links': category_links,
        'all_cards_url': all_cards_url,
        'palettes': palettes,
        'sort_options': SORT_OPTIONS,
        'sort_pills': sort_pills,
        'selected_category': category_slug,
        'selected_palette': palette,
        'selected_min_price': min_price_raw,
        'selected_max_price': max_price_raw,
        'selected_budget': budget,
        'featured_only': featured_only,
        'search': search,
        'sort': sort,
        'active_filters': active_filters,
        'advanced_filter_count': advanced_filter_count,
    })


def card_detail(request, slug):
    card = get_object_or_404(WeddingCard, slug=slug, is_active=True)
    reviews = card.reviews.all().order_by('-created_at')
    review_form = ReviewForm()
    customization_form = CustomizationForm(initial={
        'palette': card.palette,
        'ornament': card.ornament,
    })

    has_purchased = False
    has_reviewed = False
    if request.user.is_authenticated:
        has_purchased = OrderItem.objects.filter(
            order__user=request.user,
            card=card,
        ).exclude(order__status='cancelled').exists()
        has_reviewed = card.reviews.filter(user=request.user).exists()

    if request.method == 'POST' and request.user.is_authenticated:
        if 'review_submit' in request.POST:
            if not has_purchased:
                messages.error(request, 'Verified purchase required: only customers who purchased this card can leave a review.')
                return render(request, '403.html', status=403)
            if has_reviewed:
                messages.warning(request, 'You have already submitted a review for this card.')
                return redirect('card_detail', slug=slug)
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.card = card
                review.user = request.user
                review.save()
                messages.success(request, 'Review submitted!')
                return redirect('card_detail', slug=slug)
        elif 'design_only_order' in request.POST or 'blank_card_order' in request.POST:
            cart_item, created = CartItem.objects.get_or_create(
                user=request.user,
                card=card,
                customization=None,
                is_design_only=True,
                defaults={'quantity': 1},
            )
            if not created and cart_item.quantity != 1:
                cart_item.quantity = 1
                cart_item.save()
            if created:
                messages.success(
                    request,
                    f'Added "{card.name}" Design Only (Without Print) — ₹{card.price:.0f} to cart!',
                )
            else:
                messages.info(
                    request,
                    f'"{card.name}" Design Only (Without Print) is already in your cart!',
                )
            return redirect('cart')

    return render(request, 'cards/card_detail.html', {
        'card': card,
        'reviews': reviews,
        'review_form': review_form,
        'customization_form': customization_form,
        'has_purchased': has_purchased,
        'has_reviewed': has_reviewed,
    })


@login_required
def customize_card(request, slug):
    card = get_object_or_404(WeddingCard, slug=slug, is_active=True)

    if request.method == 'POST':
        form = CustomizationForm(request.POST)
        if form.is_valid():
            custom = form.save(commit=False)
            custom.user = request.user
            custom.card = card
            custom.save()
            try:
                qty = int(request.POST.get('quantity', 100))
            except (TypeError, ValueError):
                qty = 100
            qty = max(100, min(qty, 100000))
            cart_item, created = CartItem.objects.get_or_create(
                user=request.user,
                card=card,
                customization=custom,
                defaults={'quantity': qty},
            )
            if not created:
                cart_item.quantity = qty
                cart_item.save()
            messages.success(request, f'"{card.name}" added to cart — {qty} cards!')
            return redirect('cart')
    else:
        form = CustomizationForm(initial={'palette': card.palette, 'ornament': card.ornament})

    return render(request, 'cards/customize.html', {
        'card': card,
        'form': form,
        'preset_qtys': [100, 150, 200, 250, 300, 500],
    })


@staff_member_required
def admin_upload_collection(request):
    cards = WeddingCard.objects.all().order_by('-created_at')
    categories = Category.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_card':
            name = request.POST.get('name', '').strip()
            category_id = request.POST.get('category')
            description = request.POST.get('description', '')
            palette = request.POST.get('palette', 'floral')
            ornament = request.POST.get('ornament', '❦')
            price = request.POST.get('price', '999')
            is_featured = request.POST.get('is_featured') == 'on'
            image_file = request.FILES.get('image')

            price_val = _parse_decimal(price)
            if price_val is None or price_val <= 0:
                messages.error(request, 'Please enter a valid positive card price.')
                return redirect('admin_upload_collection')

            if image_file:
                ext = Path(image_file.name).suffix.lower()
                if ext not in {'.jpg', '.jpeg', '.png', '.webp'}:
                    messages.error(request, 'Unsupported image type. Allowed: JPG, JPEG, PNG, WEBP.')
                    return redirect('admin_upload_collection')
                if image_file.size > 5 * 1024 * 1024:
                    messages.error(request, 'Image size must be 5 MB or less.')
                    return redirect('admin_upload_collection')
                try:
                    img = Image.open(image_file)
                    img.verify()
                    image_file.seek(0)
                except (UnidentifiedImageError, OSError, ValueError):
                    messages.error(request, 'Uploaded file is not a valid image.')
                    return redirect('admin_upload_collection')

            if name:
                base_slug = slugify(name)
                slug = base_slug
                counter = 1
                while WeddingCard.objects.filter(slug=slug).exists():
                    slug = f'{base_slug}-{counter}'
                    counter += 1

                card = WeddingCard.objects.create(
                    name=name,
                    slug=slug,
                    category_id=category_id if category_id else None,
                    description=description,
                    palette=palette,
                    ornament=ornament,
                    price=price_val,
                    is_featured=is_featured,
                    is_active=True,
                )
                if image_file:
                    card.image = image_file
                    card.save()
                messages.success(request, f'✅ Card "{name}" added successfully!')
            return redirect('admin_upload_collection')

        elif action == 'add_category':
            cat_name = request.POST.get('cat_name', '').strip()
            if cat_name:
                cat_slug = slugify(cat_name)
                Category.objects.get_or_create(name=cat_name, defaults={'slug': cat_slug})
                messages.success(request, f'Category "{cat_name}" added!')
            return redirect('admin_upload_collection')

        elif action == 'toggle_card':
            card_id = request.POST.get('card_id')
            card = get_object_or_404(WeddingCard, pk=card_id)
            card.is_active = not card.is_active
            card.save()
            messages.success(request, f'Card "{card.name}" {"activated" if card.is_active else "deactivated"}.')
            return redirect('admin_upload_collection')

        elif action == 'toggle_featured':
            card_id = request.POST.get('card_id')
            card = get_object_or_404(WeddingCard, pk=card_id)
            card.is_featured = not card.is_featured
            card.save()
            return redirect('admin_upload_collection')

        elif action == 'delete_card':
            card_id = request.POST.get('card_id')
            card = get_object_or_404(WeddingCard, pk=card_id)
            card_name = card.name
            card.delete()
            messages.success(request, f'Card "{card_name}" deleted.')
            return redirect('admin_upload_collection')

    return render(request, 'cards/admin_upload.html', {
        'cards': cards,
        'categories': categories,
        'palette_choices': WeddingCard.PALETTE_CHOICES,
    })


def search_suggestions(request):
    """AJAX endpoint for nav search live suggestions."""
    q = request.GET.get('q', '').strip()
    if not q or len(q) < 2:
        return JsonResponse({'results': []})
    cards = WeddingCard.objects.filter(is_active=True).filter(
        Q(name__icontains=q) | Q(description__icontains=q)
    ).select_related('category').order_by('-is_featured', '-created_at')[:8]

    results = [{
        'name': c.name,
        'slug': c.slug,
        'ornament': c.ornament,
        'price': str(c.price),
        'category': c.category.name if c.category else '',
        'palette': c.palette,
    } for c in cards]
    return JsonResponse({'results': results})


def search_api(request):
    """Returns JSON card suggestions for the nav search bar."""
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})
    cards = WeddingCard.objects.filter(is_active=True).filter(
        Q(name__icontains=q) | Q(description__icontains=q) | Q(category__name__icontains=q)
    ).select_related('category')[:8]

    results = [{
        'id': card.pk,
        'name': card.name,
        'slug': card.slug,
        'ornament': card.ornament,
        'palette': card.palette,
        'price': str(card.price),
        'category': card.category.name if card.category else '',
        'image': card.image.url if card.image else '',
    } for card in cards]
    return JsonResponse({'results': results})
