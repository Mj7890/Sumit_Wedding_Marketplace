import secrets
from urllib.parse import urlencode

import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout as auth_logout, views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.cache import cache
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from cards.models import Customization
from orders.models import CartItem, Order, PrinterCardOrder

from .forms import UserRegistrationForm
from .models import EmailOTP
from .services import (
    build_google_auth_url,
    exchange_google_code_for_userinfo,
    get_or_create_google_user,
    is_google_oauth_configured,
    send_otp_email,
)


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account is ready.')
            return redirect('home')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})


def register_step1(request):
    """Step 1 — collect email & send OTP."""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        if not email:
            return render(request, 'registration/register_step1.html', {'error': 'Please enter a valid email.'})
        if User.objects.filter(email=email).exists():
            return render(
                request,
                'registration/register_step1.html',
                {'error': 'This email is already registered. Please login.'},
            )
        otp_code = EmailOTP.generate_otp(email)
        try:
            send_otp_email(email, otp_code)
        except Exception:
            pass
        request.session['pending_email'] = email
        messages.info(request, f'A 6-digit OTP has been sent to {email}. Please check your inbox (and spam folder).')
        return redirect('register_step2')
    return render(request, 'registration/register_step1.html')


def register_step2(request):
    """Step 2 — verify OTP (enforces 5-attempt lockout & single-use verification)."""
    email = request.session.get('pending_email')
    if not email:
        return redirect('register_step1')

    attempts_key = f'otp_attempts:{email}'

    if request.method == 'POST':
        entered_otp = request.POST.get('otp', '').strip()
        attempts = cache.get(attempts_key, 0)
        if attempts >= 5:
            EmailOTP.objects.filter(email=email).delete()
            request.session.pop('pending_email', None)
            messages.error(request, 'Too many incorrect OTP attempts. Please request a new OTP.')
            return redirect('register_step1')

        try:
            record = EmailOTP.objects.get(email=email, is_verified=False)
            if record.is_expired():
                messages.error(request, 'OTP has expired. Please request a new one.')
                return redirect('register_step1')
            if not secrets.compare_digest(record.otp, entered_otp):
                attempts += 1
                cache.set(attempts_key, attempts, timeout=600)
                if attempts >= 5:
                    EmailOTP.objects.filter(email=email).delete()
                    request.session.pop('pending_email', None)
                    messages.error(request, 'Too many incorrect OTP attempts. Please request a new OTP.')
                    return redirect('register_step1')
                return render(
                    request,
                    'registration/register_step2.html',
                    {'email': email, 'error': 'Incorrect OTP. Please try again.'},
                )
            cache.delete(attempts_key)
            record.is_verified = True
            record.save()
            request.session['otp_verified_email'] = email
            return redirect('register_step3')
        except EmailOTP.DoesNotExist:
            messages.error(request, 'OTP record not found. Please start again.')
            return redirect('register_step1')

    return render(request, 'registration/register_step2.html', {'email': email})


def resend_otp(request):
    """Resend OTP to the pending email with a 30-second cooldown."""
    email = request.session.get('pending_email')
    if email:
        cooldown_key = f'otp_resend_cd:{email}'
        if cache.get(cooldown_key):
            messages.warning(request, 'Please wait 30 seconds before requesting another OTP.')
            return redirect('register_step2')
        cache.set(cooldown_key, 1, timeout=30)
        cache.delete(f'otp_attempts:{email}')
        otp_code = EmailOTP.generate_otp(email)
        try:
            send_otp_email(email, otp_code)
        except Exception:
            pass
        messages.success(request, f'New OTP sent to {email}.')
    return redirect('register_step2')


def register_step3(request):
    """Step 3 — set username & password, create account."""
    email = request.session.get('otp_verified_email')
    if not email:
        messages.error(request, 'Session expired. Please start registration again.')
        return redirect('register_step1')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = email
            user.is_active = True
            user.save()

            EmailOTP.objects.filter(email=email).delete()
            request.session.pop('pending_email', None)
            request.session.pop('otp_verified_email', None)
            raw_pw = form.cleaned_data['password1']
            auth_user = authenticate(request, username=user.username, password=raw_pw)
            login(request, auth_user if auth_user else user)

            messages.success(request, f'🎉 Welcome, {user.username}! Your account is ready.')
            return redirect('home')
    else:
        form = UserRegistrationForm()

    return render(request, 'registration/register_step3.html', {
        'form': form,
        'email': email,
    })


@require_POST
def custom_logout(request):
    """Handles logout strictly via POST to prevent CSRF logout attacks."""
    auth_logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


def login_view(request):
    """Renders Django LoginView with rate limiting and Google OAuth availability context."""
    client_ip = request.META.get('REMOTE_ADDR', 'unknown')
    rate_key = f'login_fail:{client_ip}'
    if request.method == 'POST' and cache.get(rate_key, 0) >= 10:
        messages.error(request, 'Too many login attempts. Please wait a few minutes and try again.')
        return render(
            request,
            'registration/login.html',
            {'google_oauth_enabled': is_google_oauth_configured()},
            status=429,
        )

    response = auth_views.LoginView.as_view(
        template_name='registration/login.html',
        extra_context={'google_oauth_enabled': is_google_oauth_configured()},
    )(request)

    if request.method == 'POST':
        if request.user.is_authenticated:
            cache.delete(rate_key)
        else:
            cache.set(rate_key, cache.get(rate_key, 0) + 1, timeout=300)
    return response


def _resolve_google_redirect_uri(request):
    configured = getattr(settings, 'GOOGLE_OAUTH_REDIRECT_URI', '').strip()
    if configured:
        return configured
    return request.build_absolute_uri(reverse('google_login_callback'))


def google_login_start(request):
    """Initiates Google OAuth 2.0 login and stores CSRF state + safe next URL in session."""
    next_url = request.GET.get('next', '').strip()
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        request.session['google_oauth_next'] = next_url
    else:
        request.session.pop('google_oauth_next', None)

    if not is_google_oauth_configured():
        messages.warning(
            request,
            'Google Sign-In is not configured yet. Set GOOGLE_OAUTH_CLIENT_ID and GOOGLE_OAUTH_CLIENT_SECRET.',
        )
        login_url = reverse('login')
        if next_url and request.session.get('google_oauth_next'):
            return redirect(f"{login_url}?{urlencode({'next': next_url})}")
        return redirect(login_url)

    state = secrets.token_urlsafe(32)
    request.session['google_oauth_state'] = state
    auth_url = build_google_auth_url(_resolve_google_redirect_uri(request), state)
    return redirect(auth_url)


def google_login_callback(request):
    """Validates Google OAuth 2.0 callback, authenticates/provisions user, and logs in."""
    oauth_error = request.GET.get('error')
    if oauth_error:
        messages.error(request, 'Google sign-in was cancelled or denied. Please try again.')
        return redirect('login')

    code = request.GET.get('code', '').strip()
    returned_state = request.GET.get('state', '')
    expected_state = request.session.pop('google_oauth_state', '')

    if not code or not expected_state or not secrets.compare_digest(returned_state, expected_state):
        messages.error(request, 'Invalid Google login state. Please try signing in again.')
        return redirect('login')

    try:
        userinfo = exchange_google_code_for_userinfo(code, _resolve_google_redirect_uri(request))
    except (requests.RequestException, ValueError, KeyError):
        messages.error(request, 'Could not verify your Google account. Please try again.')
        return redirect('login')

    user, created = get_or_create_google_user(userinfo)
    if not user.is_active:
        messages.error(request, 'This account is inactive. Please contact support.')
        return redirect('login')

    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    display_name = user.first_name or user.username
    if created:
        messages.success(request, f'🎉 Welcome to Arts By Graphic, {display_name}! Account created with Google.')
    else:
        messages.success(request, f'Welcome back, {display_name}! Signed in with Google.')

    next_url = request.session.pop('google_oauth_next', '')
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect('home')


@login_required
def dashboard(request):
    user = request.user
    total_orders = Order.objects.filter(user=user).count()
    total_spent = Order.objects.filter(user=user).aggregate(t=Sum('total'))['t'] or 0
    print_orders = PrinterCardOrder.objects.filter(user=user).count()
    customizations = Customization.objects.filter(user=user).count()

    recent_orders = Order.objects.filter(user=user).order_by('-created_at')[:5]
    recent_print = PrinterCardOrder.objects.filter(user=user).order_by('-created_at')[:4]
    recent_custom = Customization.objects.filter(user=user).select_related('card').order_by('-created_at')[:4]
    cart_items = CartItem.objects.filter(user=user).select_related('card')

    return render(request, 'accounts/dashboard.html', {
        'total_orders': total_orders,
        'total_spent': total_spent,
        'print_orders': print_orders,
        'customizations': customizations,
        'recent_orders': recent_orders,
        'recent_print': recent_print,
        'recent_custom': recent_custom,
        'cart_items': cart_items,
    })
