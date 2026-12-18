import json
import re
from urllib.parse import quote

from django.conf import settings as django_settings
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from cards.models import Category, WeddingCard
from digital_videos.models import VideoTemplate


def home(request):
    all_cards = list(
        WeddingCard.objects.filter(is_active=True)
        .select_related('category')
        .order_by('-is_featured', '-created_at')
    )
    carousel_cards = all_cards[:10]
    grid_cards = all_cards[:12]
    step_brackets = [
        (0, 5), (6, 10), (11, 20), (21, 30), (31, 40), (41, 50),
        (51, 60), (61, 70), (71, 80), (81, 90), (91, 100), (101, None),
    ]
    price_showcase_cards = []
    seen_ids = set()
    for card in all_cards[:3]:
        if card.id not in seen_ids:
            seen_ids.add(card.id)
            price_showcase_cards.append(card)
    for lo, hi in step_brackets:
        matches = [
            c for c in all_cards
            if c.price >= lo and (hi is None or c.price <= hi)
        ][:3]
        for card in matches:
            if card.id not in seen_ids:
                seen_ids.add(card.id)
                price_showcase_cards.append(card)
    price_tier_counts = {
        'tier_10': sum(1 for c in all_cards if c.price <= 10),
        'tier_50': sum(1 for c in all_cards if 10 < c.price <= 50),
        'tier_100': sum(1 for c in all_cards if 50 < c.price <= 100),
        'tier_more': sum(1 for c in all_cards if c.price > 100),
    }
    video_templates = list(
        VideoTemplate.objects.filter(is_active=True).order_by('-is_featured', '-id')[:8]
    )
    categories = Category.objects.all()

    return render(request, 'core/home.html', {
        'featured_cards': grid_cards,
        'carousel_cards': carousel_cards,
        'price_showcase_cards': price_showcase_cards,
        'price_tier_counts': price_tier_counts,
        'video_templates': video_templates,
        'categories': categories,
        'total_cards': len(all_cards),
    })


def about(request):
    return render(request, 'core/about.html')


def about_us(request):
    return render(request, 'core/about.html')


def contact(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        wedding_date = request.POST.get('wedding_date', '').strip()
        invitation_type = request.POST.get('invitation_type', '').strip()
        quantity = request.POST.get('quantity', '').strip()
        message = request.POST.get('message', '').strip()
        next_url = request.POST.get('next', '').strip()
        is_ajax = (
            request.headers.get('x-requested-with') == 'XMLHttpRequest'
            or request.POST.get('ajax') == '1'
        )

        if not name or not phone or not message:
            error_msg = 'Please fill in your name, phone number, and wedding enquiry message.'
            if is_ajax:
                return JsonResponse({'success': False, 'error': error_msg}, status=400)
            messages.error(request, error_msg)
            return redirect(next_url or 'contact')

        enquiry_summary = (
            f"=== NEW WEDDING INVITATION ENQUIRY ===\n"
            f"Name:            {name}\n"
            f"Phone:           {phone}\n"
            f"Email:           {email or 'Not provided'}\n"
            f"Wedding Date:    {wedding_date or 'Not specified'}\n"
            f"Invitation Type: {invitation_type or 'General Enquiry'}\n"
            f"Est. Quantity:   {quantity or 'Not specified'}\n"
            f"Message:\n{message}\n"
            f"======================================="
        )
        print(enquiry_summary)

        try:
            if getattr(django_settings, 'DEFAULT_FROM_EMAIL', None):
                send_mail(
                    subject=f"Wedding Card Enquiry from {name} ({invitation_type or 'Wedding Card'})",
                    message=enquiry_summary,
                    from_email=django_settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[django_settings.DEFAULT_FROM_EMAIL],
                    fail_silently=True,
                )
        except Exception as e:
            print(f"[MAIL LOG] Could not send mail: {e}")

        success_msg = (
            f"Thank you {name}! Your enquiry for {invitation_type or 'wedding invitations'} has been received. "
            f"Our master designers will call or WhatsApp you at {phone} within 24 hours."
        )
        if is_ajax:
            return JsonResponse({'success': True, 'message': success_msg})

        messages.success(request, success_msg)
        if next_url:
            return redirect(next_url)
        return redirect('contact')

    return render(request, 'core/contact.html', {'categories': categories})


def design_system_showcase(request):
    """
    Interactive UI/UX Design System Showcase demonstrating all 10 modern design aesthetics.
    """
    return render(request, 'core/design_system.html')


def custom_403(request, exception=None):
    return render(request, '403.html', status=403)


def custom_404(request, exception=None):
    return render(request, '404.html', status=404)


def _serialize_card_suggestion(card):
    return {
        'title': card.name,
        'subtitle': card.category.name if card.category else 'Wedding Card',
        'price': f'₹{card.price:.0f}',
        'url': card.get_absolute_url(),
        'image': card.image.url if card.image else '',
    }


@require_POST
def krishna_chat_api(request):
    """AI Assistant Krishna conversational concierge with live catalog lookup & WhatsApp handoff."""
    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        payload = {}

    raw_msg = (payload.get('message') or request.POST.get('message') or '').strip()
    if not raw_msg:
        return JsonResponse({
            'reply': 'Namaste! I am Krishna, your AI Wedding Concierge. Ask me about cards from ₹5 to ₹100+, digital video invitations, custom printing, or connect directly on WhatsApp.',
            'suggestions': [],
            'quick_actions': [
                {'label': 'Open Marketplace', 'url': reverse('marketplace')},
                {'label': 'Watch Video Invites', 'url': reverse('video_catalog')},
            ],
            'whatsapp_url': 'https://wa.me/919315705376?text=' + quote('Namaste Krishna / Arts By Graphic! I need help choosing wedding invitations.'),
        })

    q_lower = raw_msg.lower()
    wa_url = 'https://wa.me/919315705376?text=' + quote(f'Namaste! (via AI Assistant Krishna) {raw_msg}')
    suggestions = []
    quick_actions = []

    if re.search(r'\b(video|reel|mp4|digital|animate|animation|face|whatsapp video)\b', q_lower):
        videos = list(VideoTemplate.objects.filter(is_active=True).order_by('-is_featured', '-id')[:3])
        for v in videos:
            suggestions.append({
                'title': v.title,
                'subtitle': v.category or 'Digital Video Invite',
                'price': 'Free' if v.price == 0 else f'₹{v.price:.0f}',
                'url': reverse('video_catalog'),
                'image': v.thumbnail.url if getattr(v, 'thumbnail', None) else '',
            })
        reply = (
            'Our 9:16 Full HD Digital Video Invitations include synchronized Indian instrumental music, ceremony details, '
            'and optional face-personalized AI character scenes ready for WhatsApp & Instagram.'
        )
        quick_actions = [{'label': 'Explore Video Invites →', 'url': reverse('video_catalog')}]

    elif re.search(r'\b(moq|minimum|quantity|print|printing|delivery|shipping|days|time|sample|turnaround|courier)\b', q_lower):
        reply = (
            'Print orders typically start from 50–100 cards depending on the suite, with gold-foil / laser-cut crafting in 3–7 business days '
            'and tracked pan-India delivery. Need a custom bulk quote? Tap WhatsApp below to share your guest count!'
        )
        quick_actions = [
            {'label': 'Open Print Order Form', 'url': reverse('printer_card_form')},
            {'label': 'Browse Cards', 'url': reverse('marketplace')},
        ]

    elif re.search(r'(₹|rs|inr|\bprice\b|\bunder\b|\bbelow\b|\babove\b|\b100\+|\bbudget\b|\bcheap\b|\bluxury\b|\b\d{1,4}\b)', q_lower):
        num_match = re.search(r'(\d{1,4})', q_lower)
        cards_qs = WeddingCard.objects.filter(is_active=True).select_related('category')
        if '100+' in q_lower or re.search(r'\b(above|over|more than|luxury)\b', q_lower):
            cards_qs = cards_qs.filter(price__gte=101).order_by('price')
            mp_url = f"{reverse('marketplace')}?min_price=101"
            label_desc = '₹100+ luxury suites'
        elif num_match:
            budget = int(num_match.group(1))
            if budget <= 5:
                cards_qs = cards_qs.filter(price__lte=5).order_by('price')
                mp_url = f"{reverse('marketplace')}?max_price=5"
                label_desc = 'cards up to ₹5'
            else:
                cards_qs = cards_qs.filter(price__lte=budget).order_by('-price')
                mp_url = f"{reverse('marketplace')}?max_price={budget}"
                label_desc = f'cards up to ₹{budget}'
        else:
            cards_qs = cards_qs.order_by('price')
            mp_url = reverse('marketplace')
            label_desc = 'cards across ₹5 to ₹100+ suites'

        suggestions = [_serialize_card_suggestion(c) for c in cards_qs[:3]]
        reply = (
            f'Here are top picks for {label_desc}. Every card can be customized with your names, dates, and foil finish.'
            if suggestions else
            f'We offer invitations from ₹5 value cards up to ₹100+ royal gold-foil suites. Tap below to browse {label_desc} or ask our team on WhatsApp.'
        )
        quick_actions = [{'label': 'View Matching Cards →', 'url': mp_url}]

    elif re.search(r'^\s*(hi|hello|hey|namaste|hlo|krishna|help)\b', q_lower):
        suggestions = [
            _serialize_card_suggestion(c)
            for c in WeddingCard.objects.filter(is_active=True).select_related('category').order_by('-is_featured', '-created_at')[:3]
        ]
        reply = (
            'Namaste! I am Krishna, your AI Wedding Concierge at Arts By Graphic. '
            'I can recommend cards from ₹5 to ₹100+, match traditions (Hindu, Muslim, Sikh, Christian, Modern), '
            'preview video invitations, or connect you straight to WhatsApp.'
        )
        quick_actions = [
            {'label': 'Browse Cards Invitation', 'url': reverse('marketplace')},
            {'label': 'Digital Video Invites', 'url': reverse('video_catalog')},
        ]

    else:
        tokens = [t for t in re.findall(r'[a-zA-Z0-9]+', q_lower) if len(t) > 2]
        q_filter = Q()
        for tok in tokens[:4]:
            q_filter |= Q(name__icontains=tok) | Q(description__icontains=tok) | Q(category__name__icontains=tok)
        matched = list(
            WeddingCard.objects.filter(is_active=True).select_related('category').filter(q_filter).distinct()[:3]
        ) if tokens else []
        if not matched:
            matched = list(
                WeddingCard.objects.filter(is_active=True).select_related('category').order_by('-is_featured', '-created_at')[:3]
            )
            reply = (
                f'I looked up "{raw_msg}" across our collection. Here are featured designs to explore, '
                'or tap Continue on WhatsApp to speak directly with a designer.'
            )
        else:
            reply = f'Here are designs matching "{raw_msg}". Tap any card to preview details or chat with us on WhatsApp for custom pricing.'
        suggestions = [_serialize_card_suggestion(c) for c in matched]
        quick_actions = [{'label': 'Explore All Cards →', 'url': f"{reverse('marketplace')}?q={quote(raw_msg)}"}]

    return JsonResponse({
        'reply': reply,
        'suggestions': suggestions,
        'quick_actions': quick_actions,
        'whatsapp_url': wa_url,
    })
