import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from digital_videos.models import VideoProject
from orders.models import Order

from .models import PaymentTransaction
from .services import PaymentService


@login_required
def payment_history(request):
    transactions = PaymentTransaction.objects.filter(user=request.user).select_related('order', 'video_project')
    return render(request, 'payments/payment_history.html', {
        'transactions': transactions,
    })


@require_POST
def api_initiate_payment(request):
    """Initiates a payment transaction for a card order or HD video unlock."""
    if not request.user.is_authenticated:
        return JsonResponse({
            'status': 'error',
            'code': 'login_required',
            'message': 'Please log in to initiate a payment.',
            'login_url': '/login/',
        }, status=401)

    try:
        data = json.loads(request.body) if request.body else {}
        gateway = data.get('gateway', 'razorpay')
        order_id = data.get('order_id')
        video_project_id = data.get('video_project_id')

        if video_project_id:
            if request.user.is_staff or request.user.is_superuser:
                project = get_object_or_404(VideoProject, pk=video_project_id)
            else:
                project = get_object_or_404(VideoProject, pk=video_project_id, user=request.user)
            tx = PaymentService.create_video_unlock_payment(request.user, project, gateway=gateway)
        elif order_id:
            order = get_object_or_404(Order, pk=order_id, user=request.user)
            tx = PaymentService.create_order_payment(request.user, order, gateway=gateway, mark_paid=False)
        else:
            return JsonResponse({'status': 'error', 'message': 'order_id or video_project_id is required'}, status=400)

        return JsonResponse({
            'status': 'success',
            'transaction_id': tx.pk,
            'gateway_order_id': tx.gateway_order_id,
            'amount': str(tx.amount),
            'currency': tx.currency,
            'payment_status': tx.status,
        })
    except (ValueError, KeyError, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Invalid payment request payload.'}, status=400)


@require_POST
def api_verify_payment(request):
    """Confirms a PaymentTransaction after cryptographic signature verification."""
    if not request.user.is_authenticated:
        return JsonResponse({
            'status': 'error',
            'code': 'login_required',
            'message': 'Please log in to verify payment.',
            'login_url': '/login/',
        }, status=401)

    try:
        data = json.loads(request.body) if request.body else {}
        tx_id = data.get('transaction_id')
        gateway_payment_id = str(data.get('gateway_payment_id', '')).strip()
        provided_signature = (
            data.get('gateway_signature')
            or data.get('razorpay_signature')
            or ''
        )
        tx = get_object_or_404(PaymentTransaction, pk=tx_id, user=request.user)

        if tx.status == 'paid':
            return JsonResponse({
                'status': 'success',
                'transaction_id': tx.pk,
                'payment_status': tx.status,
                'video_unlocked': bool(tx.video_project and not tx.video_project.is_watermarked),
            })

        if not PaymentService.verify_signature(tx, gateway_payment_id, provided_signature):
            return JsonResponse({
                'status': 'error',
                'message': 'Invalid or missing payment verification signature.',
            }, status=403)

        PaymentService.confirm_payment(tx, gateway_payment_id=gateway_payment_id)

        return JsonResponse({
            'status': 'success',
            'transaction_id': tx.pk,
            'payment_status': tx.status,
            'video_unlocked': bool(tx.video_project and not tx.video_project.is_watermarked),
        })
    except (ValueError, KeyError, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Invalid verification payload.'}, status=400)
