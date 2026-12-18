import html
from urllib.parse import quote

import requests
from django.conf import settings
from django.core.mail import send_mail

SHOP_WHATSAPP_NUMBER = '919315705376'
SHOP_EMAIL = 'info@artsbygraphic.com'


def build_printer_order_summary(order):
    """Formats a PrinterCardOrder into a clean bilingual text summary for WhatsApp and email."""
    is_bride = order.card_type == 'bride'
    type_label = 'लड़की का कार्ड (Bride)' if is_bride else 'लड़के का कार्ड (Groom)'
    primary_label = 'लड़की का नाम' if is_bride else 'लड़के का नाम'
    primary_addr_label = 'लड़की का पता' if is_bride else 'लड़के का पता'
    secondary_label = 'लड़के का नाम' if is_bride else 'लड़की का नाम'
    secondary_addr_label = 'लड़के का पता' if is_bride else 'लड़की का पता'

    lines = [
        f"*धंनजय प्रिन्टर्स एण्ड कार्ड — ऑर्डर #{order.pk}*",
        f"कार्ड प्रकार: {type_label}",
        "",
        f"*{primary_label}:* {order.primary_name}",
        f"पिता का नाम: {order.primary_father_name}",
    ]
    if order.primary_dada_name:
        lines.append(f"दादा का नाम: {order.primary_dada_name}")
    lines.append(f"{primary_addr_label}: {order.primary_address}")

    lines.extend([
        "",
        f"*{secondary_label}:* {order.secondary_name}",
        f"पिता का नाम: {order.secondary_father_name}",
        f"{secondary_addr_label}: {order.secondary_address}",
        "",
    ])

    if order.sagaai_date or order.sagaai_time or order.sagaai_preetibhoj:
        sagaai_parts = [
            order.sagaai_date,
            f"समय: {order.sagaai_time}" if order.sagaai_time else "",
            f"प्रीतिभोज: {order.sagaai_preetibhoj}" if order.sagaai_preetibhoj else "",
        ]
        lines.append("सगाई: " + " | ".join(p for p in sagaai_parts if p))

    if order.shaadi_date:
        shaadi_parts = [f"शादी की तारीख: {order.shaadi_date}"]
        if is_bride:
            if order.barat_swagat:
                shaadi_parts.append(f"बारात स्वागत: {order.barat_swagat}")
            if order.shaadi_preetibhoj:
                shaadi_parts.append(f"प्रीतिभोज: {order.shaadi_preetibhoj}")
        else:
            if order.ghudchadi_time:
                shaadi_parts.append(f"घुड़चढ़ी: {order.ghudchadi_time}")
            if order.barat_prasthan:
                shaadi_parts.append(f"बारात प्रस्थान: {order.barat_prasthan}")
        lines.append(" | ".join(shaadi_parts))

    if is_bride and order.vivah_sthal:
        lines.append(f"विवाह स्थल: {order.vivah_sthal}")
    if not is_bride and order.barat_destination:
        lines.append(f"बारात कहाँ जाएगी: {order.barat_destination}")
    if not is_bride and (order.reception_date or order.reception_preetibhoj or order.reception_sthal):
        rec_parts = [
            order.reception_date,
            f"प्रीतिभोज: {order.reception_preetibhoj}" if order.reception_preetibhoj else "",
            f"स्थल: {order.reception_sthal}" if order.reception_sthal else "",
        ]
        lines.append("रिशेप्शन: " + " | ".join(p for p in rec_parts if p))

    if order.bal_aakanksha:
        lines.append(f"बाल आकांक्षा: {order.bal_aakanksha}")
    if order.darshanaabhilashi:
        lines.append(f"दर्शनाभिलाषी: {order.darshanaabhilashi}")
    if order.vineet:
        lines.append(f"विनीत: {order.vineet}")
    if order.extra_info:
        lines.append(f"अतिरिक्त जानकारी: {order.extra_info}")
    if order.phone:
        lines.append(f"फोन नं.: {order.phone}")

    return "\n".join(lines)


def build_whatsapp_url(order, phone_number=SHOP_WHATSAPP_NUMBER):
    """Returns a wa.me URL pre-filled with the formatted printer card order summary."""
    text = build_printer_order_summary(order)
    return f"https://wa.me/{phone_number}?text={quote(text)}"


def build_mailto_url(order, to_email=SHOP_EMAIL):
    """Returns a mailto URL pre-filled with subject and printer card order summary."""
    subject = f"Printer Card Order #{order.pk} — {order.primary_name} & {order.secondary_name}"
    body = build_printer_order_summary(order).replace("*", "")
    return f"mailto:{to_email}?subject={quote(subject)}&body={quote(body)}"


def send_printer_order_email(order, recipient_email=None):
    """
    Dispatches formatted PrinterCardOrder details to the studio email and an optional
    customer email via Mailbuster API or Django's configured email backend.
    """
    summary = build_printer_order_summary(order).replace("*", "")
    subject = f"Printer Card Order #{order.pk} — {order.primary_name} & {order.secondary_name}"
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@artsbygraphic.com')

    targets = [SHOP_EMAIL]
    cleaned_extra = (recipient_email or '').strip()
    if cleaned_extra and cleaned_extra.lower() != SHOP_EMAIL.lower():
        targets.append(cleaned_extra)

    api_key = getattr(settings, 'MAILBUSTER_API_KEY', None)
    if not api_key:
        send_mail(subject, summary, from_email, targets, fail_silently=True)
        return True, targets

    escaped_html = "<br>".join(html.escape(line) for line in summary.splitlines())
    html_body = (
        '<div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;padding:24px;'
        'background:#fffdf7;border:1px solid #d4af37;border-radius:8px;color:#1a1008;">'
        '<h2 style="color:#8b1a1a;margin-top:0;">धंनजय प्रिन्टर्स एण्ड कार्ड — New Card Proof</h2>'
        f'<p style="line-height:1.7;font-size:14px;">{escaped_html}</p>'
        '</div>'
    )

    sent_any = False
    for target in targets:
        payload = {
            "api_key": api_key,
            "to": target,
            "from_email": getattr(settings, 'MAILBUSTER_FROM_EMAIL', 'noreply@artsbygraphic.com'),
            "from_name": getattr(settings, 'MAILBUSTER_FROM_NAME', 'Arts By Graphic'),
            "subject": subject,
            "html_body": html_body,
            "text_body": summary,
        }
        try:
            resp = requests.post("https://api.mailbuster.io/api/send-email", json=payload, timeout=10)
            resp.raise_for_status()
            sent_any = True
        except requests.exceptions.RequestException:
            continue

    if not sent_any:
        send_mail(subject, summary, from_email, targets, fail_silently=True)
    return True, targets
