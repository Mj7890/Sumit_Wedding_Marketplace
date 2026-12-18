import re
from urllib.parse import urlencode

import requests
from django.conf import settings
from django.contrib.auth.models import User
from django.core.mail import send_mail

GOOGLE_AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token'
GOOGLE_USERINFO_URL = 'https://openidconnect.googleapis.com/v1/userinfo'


def send_otp_email(email, otp_code):
    """
    Send OTP via Mailbuster API (free tier).
    Falls back to Django email backend (console in dev) if API key is not configured.
    """
    print(f"\n{'='*50}")
    print(f"  OTP for {email}: {otp_code}")
    print(f"{'='*50}\n")

    api_key = getattr(settings, 'MAILBUSTER_API_KEY', None)
    if not api_key:
        subject = 'Your Arts By Graphic Verification Code'
        body = (
            f"Welcome to Arts By Graphic!\n\n"
            f"Your verification code is: {otp_code}\n\n"
            f"Valid for 10 minutes. Do not share this code.\n\n"
            f"— Arts By Graphic Team"
        )
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=True)
        return

    html_body = f"""
    <div style="font-family:Arial,sans-serif;max-width:500px;margin:0 auto;padding:30px;background:#faf6f0;border-radius:8px;">
      <div style="text-align:center;margin-bottom:20px;">
        <h2 style="color:#3b2a2a;font-size:24px;margin:0;">Arts By Graphic</h2>
        <p style="color:#b8935a;font-size:13px;letter-spacing:2px;text-transform:uppercase;">Email Verification</p>
      </div>
      <p style="color:#4a3728;font-size:15px;">Hello,</p>
      <p style="color:#4a3728;font-size:15px;">Your verification code is:</p>
      <div style="background:#1a0a28;border-radius:10px;padding:24px;text-align:center;margin:24px 0;">
        <span style="font-size:42px;font-weight:bold;letter-spacing:12px;color:#f0d080;font-family:monospace;">
          {otp_code}
        </span>
      </div>
      <p style="color:#666;font-size:13px;">This code expires in <strong>10 minutes</strong>.</p>
      <p style="color:#666;font-size:13px;">If you didn't request this, please ignore this email.</p>
      <hr style="border:none;border-top:1px solid #e8e0d8;margin:20px 0;">
      <p style="color:#aaa;font-size:12px;text-align:center;">
        © Arts By Graphic · Loni, Ghaziabad
      </p>
    </div>
    """

    payload = {
        "api_key": api_key,
        "to": email,
        "from_email": getattr(settings, 'MAILBUSTER_FROM_EMAIL', 'noreply@artsbygraphic.com'),
        "from_name": getattr(settings, 'MAILBUSTER_FROM_NAME', 'Arts By Graphic'),
        "subject": "Your Verification Code — Arts By Graphic",
        "html_body": html_body,
        "text_body": f"Your Arts By Graphic verification code is: {otp_code}\nValid for 10 minutes.",
    }

    try:
        resp = requests.post(
            "https://api.mailbuster.io/api/send-email",
            json=payload,
            timeout=10,
        )
        resp.raise_for_status()
        print(f"  [Mailbuster] Email sent successfully to {email}")
    except requests.exceptions.RequestException as e:
        print(f"  [Mailbuster] ERROR sending email: {e}")


def is_google_oauth_configured():
    """Returns True when Google OAuth client ID and secret are both configured."""
    return bool(
        getattr(settings, 'GOOGLE_OAUTH_CLIENT_ID', '').strip()
        and getattr(settings, 'GOOGLE_OAUTH_CLIENT_SECRET', '').strip()
    )


def build_google_auth_url(redirect_uri, state):
    """Builds the Google OAuth 2.0 authorization consent URL."""
    params = {
        'client_id': settings.GOOGLE_OAUTH_CLIENT_ID,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state,
        'access_type': 'online',
        'prompt': 'select_account',
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"


def exchange_google_code_for_userinfo(code, redirect_uri):
    """
    Exchanges an authorization code for a Google access token and returns
    the verified OpenID userinfo dict. Raises ValueError on invalid responses.
    """
    token_resp = requests.post(
        GOOGLE_TOKEN_URL,
        data={
            'code': code,
            'client_id': settings.GOOGLE_OAUTH_CLIENT_ID,
            'client_secret': settings.GOOGLE_OAUTH_CLIENT_SECRET,
            'redirect_uri': redirect_uri,
            'grant_type': 'authorization_code',
        },
        timeout=10,
    )
    token_resp.raise_for_status()
    access_token = token_resp.json().get('access_token')
    if not access_token:
        raise ValueError('Google token response did not include an access_token.')

    info_resp = requests.get(
        GOOGLE_USERINFO_URL,
        headers={'Authorization': f'Bearer {access_token}'},
        timeout=10,
    )
    info_resp.raise_for_status()
    userinfo = info_resp.json()
    if not userinfo.get('email') or userinfo.get('email_verified') is False:
        raise ValueError('Google account does not provide a verified email address.')
    return userinfo


def get_or_create_google_user(userinfo):
    """
    Finds an existing user by email without altering credentials, or creates
    a new user with an unusable password and unique username.
    """
    email = userinfo['email'].strip().lower()
    existing = User.objects.filter(email__iexact=email).first()
    if existing:
        return existing, False

    base_name = re.sub(r'[^a-zA-Z0-9_]', '', email.split('@')[0]) or 'google_user'
    base_name = base_name[:140]
    username = base_name
    suffix = 1
    while User.objects.filter(username__iexact=username).exists():
        username = f"{base_name}_{suffix}"
        suffix += 1

    user = User(
        username=username,
        email=email,
        first_name=(userinfo.get('given_name') or '')[:30],
        last_name=(userinfo.get('family_name') or '')[:150],
        is_active=True,
    )
    user.set_unusable_password()
    user.save()
    return user, True
