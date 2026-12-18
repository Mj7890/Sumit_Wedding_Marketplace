from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from payments.services import PaymentService

from .forms import PrinterCardOrderForm
from .models import CartItem, Order, OrderItem, PrinterCardOrder
from .services import (
    SHOP_EMAIL,
    SHOP_WHATSAPP_NUMBER,
    build_mailto_url,
    build_whatsapp_url,
    send_printer_order_email,
)


@login_required
def cart(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_qty':
            try:
                item_id = int(request.POST.get('item_id', ''))
            except (TypeError, ValueError):
                messages.error(request, 'Invalid cart item selected.')
                return redirect('cart')
            item = CartItem.objects.filter(id=item_id, user=request.user).first()
            if item is None:
                messages.error(request, 'Cart item was not found.')
                return redirect('cart')
            if item.is_design_only:
                if item.quantity != 1:
                    item.quantity = 1
                    item.save()
                messages.info(request, 'Design Only (Without Print) covers a single design fee — no physical card quantity needed.')
                return redirect('cart')
            qty_step_raw = request.POST.get('qty_step')
            if qty_step_raw is not None:
                try:
                    delta = int(qty_step_raw)
                except (TypeError, ValueError):
                    delta = 0
                new_qty = item.quantity + delta
            else:
                try:
                    new_qty = int(request.POST.get('quantity', 100))
                except (TypeError, ValueError):
                    messages.error(request, 'Please enter a valid numeric quantity.')
                    return redirect('cart')

            if new_qty < 100:
                messages.error(request, 'Minimum order quantity is 100 cards.')
                new_qty = 100
            elif new_qty > 100000:
                messages.error(request, 'Maximum online order quantity is 100,000 cards.')
                new_qty = 100000
            item.quantity = new_qty
            item.save()
            return redirect('cart')
        elif action == 'clear_cart':
            CartItem.objects.filter(user=request.user).delete()
            messages.success(request, 'All items removed from your cart.')
            return redirect('cart')

    items = CartItem.objects.filter(user=request.user).select_related('card', 'customization')
    total = sum(item.subtotal for item in items)
    return render(request, 'orders/cart.html', {
        'items': items,
        'total': total,
        'min_qty': 100,
    })


@login_required
@require_POST
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')


@login_required
def checkout(request):
    items = CartItem.objects.filter(user=request.user).select_related('card', 'customization')
    if not items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')

    for item in items:
        if item.is_design_only:
            if item.quantity != 1:
                item.quantity = 1
                item.save()
        elif item.quantity < 100:
            item.quantity = 100
            item.save()

    total = sum(item.subtotal for item in items)

    if request.method == 'POST':
        gateway = request.POST.get('gateway', 'demo')
        order = Order.objects.create(user=request.user, total=total, status='confirmed')
        for item in items:
            OrderItem.objects.create(
                order=order,
                card=item.card,
                customization=item.customization,
                is_design_only=item.is_design_only,
                quantity=1 if item.is_design_only else item.quantity,
                price=item.card.price,
            )
        PaymentService.create_order_payment(request.user, order, gateway=gateway, mark_paid=True)
        items.delete()
        messages.success(request, f'Order #{order.pk} placed successfully! 🎉')
        return redirect('order_detail', pk=order.pk)

    return render(request, 'orders/checkout.html', {'items': items, 'total': total})


@login_required
def orders(request):
    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/orders.html', {'orders': user_orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


def printer_card_form(request):
    """Dhananjay Printer card order form — bride or groom selection."""
    card_type = request.GET.get('type', 'bride')
    if card_type not in ('bride', 'groom'):
        card_type = 'bride'

    if request.method == 'POST':
        form = PrinterCardOrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.save()

            if order.user is None:
                allowed_ids = set(request.session.get('printer_order_ids', []))
                allowed_ids.add(order.pk)
                request.session['printer_order_ids'] = list(allowed_ids)

            submit_action = request.POST.get('submit_action', 'save').strip().lower()
            extra_email = request.POST.get('customer_email', '').strip()
            if not extra_email and request.user.is_authenticated:
                extra_email = request.user.email or ''
            send_printer_order_email(order, recipient_email=extra_email or None)

            if submit_action == 'email':
                messages.success(request, 'आपका कार्ड ऑर्डर सबमिट और ईमेल पर भेज दिया गया है! (Order submitted & emailed!)')
            elif submit_action == 'whatsapp':
                messages.success(request, 'ऑर्डर सेव हो गया! अब WhatsApp पर भेजें। (Order saved — opening WhatsApp!)')
            else:
                messages.success(request, 'आपका कार्ड ऑर्डर सफलतापूर्वक सबमिट हो गया! (Order submitted successfully!)')

            success_url = reverse('printer_card_success', kwargs={'pk': order.pk})
            if submit_action in ('whatsapp', 'email'):
                return redirect(f'{success_url}?channel={submit_action}')
            return redirect(success_url)
        else:
            card_type = request.POST.get('card_type', card_type)
    else:
        form = PrinterCardOrderForm(initial={'card_type': card_type})

    return render(request, 'orders/printer_card_form.html', {
        'form': form,
        'card_type': card_type,
    })


def _can_access_printer_order(request, order):
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return True
    if order.user_id is not None:
        return request.user.is_authenticated and order.user_id == request.user.id
    return order.pk in request.session.get('printer_order_ids', [])


def printer_card_success(request, pk):
    """Confirmation page after printer card order is submitted."""
    order = get_object_or_404(PrinterCardOrder, pk=pk)
    if not _can_access_printer_order(request, order):
        return render(request, '403.html', status=403)

    default_email = request.user.email if request.user.is_authenticated else ''
    return render(request, 'orders/printer_card_success.html', {
        'order': order,
        'whatsapp_url': build_whatsapp_url(order),
        'mailto_url': build_mailto_url(order),
        'shop_email': SHOP_EMAIL,
        'shop_whatsapp': SHOP_WHATSAPP_NUMBER,
        'channel': request.GET.get('channel', '').strip().lower(),
        'default_recipient_email': default_email,
    })


@require_POST
def send_printer_order_email_view(request, pk):
    """Sends or re-sends the filled printer card details via email."""
    order = get_object_or_404(PrinterCardOrder, pk=pk)
    if not _can_access_printer_order(request, order):
        return render(request, '403.html', status=403)

    recipient = request.POST.get('recipient_email', '').strip()
    if recipient:
        try:
            validate_email(recipient)
        except ValidationError:
            messages.error(request, 'कृपया सही ईमेल पता दर्ज करें। (Please enter a valid email address.)')
            return redirect('printer_card_success', pk=order.pk)

    _, targets = send_printer_order_email(order, recipient_email=recipient or None)
    messages.success(
        request,
        f'कार्ड विवरण सफलतापूर्वक ईमेल पर भेज दिया गया ({", ".join(targets)})!'
    )
    return redirect(f"{reverse('printer_card_success', kwargs={'pk': order.pk})}?channel=email")


@login_required
def my_printer_orders(request):
    """List all printer card orders for the logged-in user."""
    orders_qs = PrinterCardOrder.objects.filter(user=request.user)
    return render(request, 'orders/printer_card_orders.html', {'orders': orders_qs})
