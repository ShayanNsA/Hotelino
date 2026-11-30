
import secrets
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST


User = get_user_model()

OTP_TTL_SECONDS = 5 * 60


def profile_is_complete(user):
    return bool(user.first_name and user.last_name)


def get_safe_next_url(url):
    """
    فقط مسیرهای داخلی سایت را قبول می‌کنیم.
    """
    if url and url.startswith("/") and not url.startswith("//"):
        return url

    return None


def login_view(request):

    next_url = get_safe_next_url(
        request.GET.get("next") or request.POST.get("next")
    )

    if next_url:
        request.session["auth_next"] = next_url

    if request.user.is_authenticated:

        saved_next = request.session.pop("auth_next", None)

        if saved_next:
            return redirect(saved_next)

        return redirect("hotels:home")

    phone = request.GET.get("phone", "")

    if request.method == "POST":

        phone = request.POST.get("phone_number", "").strip()

        if len(phone) < 10:
            messages.error(request, "شماره موبایل معتبر وارد کنید.")

            return render(
                request,
                "accounts/login.html",
                {"phone": phone},
            )

        now_timestamp = int(timezone.now().timestamp())

        last_phone = request.session.get("otp_phone")
        last_requested_at = request.session.get("otp_requested_at")

        # جلوگیری از درخواست مجدد تا ۵ دقیقه
        if (
            last_phone == phone
            and last_requested_at
            and now_timestamp - last_requested_at < OTP_TTL_SECONDS
        ):

            remaining = OTP_TTL_SECONDS - (
                now_timestamp - last_requested_at
            )

            messages.error(
                request,
                f"برای درخواست کد جدید باید {remaining} ثانیه صبر کنید."
            )

            return render(
                request,
                "accounts/login.html",
                {
                    "phone": phone,
                    "remaining": remaining,
                },
            )

        # ساخت کد شش رقمی
        otp_code = f"{secrets.randbelow(1000000):06d}"

        expires_at = timezone.now() + timedelta(
            seconds=OTP_TTL_SECONDS
        )

        request.session["otp_phone"] = phone
        request.session["otp_code"] = otp_code
        request.session["otp_requested_at"] = now_timestamp
        request.session["otp_expires_at"] = int(
            expires_at.timestamp()
        )

        # نمایش کد در ترمینال
        print("=" * 45)
        print("HOTELINO OTP")
        print(f"Phone: {phone}")
        print(f"OTP: {otp_code}")
        print(f"Expires at: {expires_at}")
        print("=" * 45)

        return redirect("accounts:verify_otp")

    return render(
        request,
        "accounts/login.html",
        {"phone": phone},
    )


def verify_otp(request):

    phone = request.session.get("otp_phone")
    saved_code = request.session.get("otp_code")
    expires_at = request.session.get("otp_expires_at")

    if not phone or not saved_code or not expires_at:

        messages.error(
            request,
            "ابتدا شماره موبایل خود را وارد کنید."
        )

        return redirect("accounts:login")

    remaining = max(
        0,
        expires_at - int(timezone.now().timestamp())
    )

    if request.method == "POST":

        entered_code = request.POST.get(
            "otp_code",
            ""
        ).strip()

        # بررسی انقضای OTP
        if int(timezone.now().timestamp()) >= expires_at:

            messages.error(
                request,
                "کد شما منقضی شده است. دوباره درخواست کد بدهید."
            )

            return redirect(
                f"/accounts/login/?phone={phone}"
            )

        # بررسی صحت OTP
        if entered_code != saved_code:

            messages.error(
                request,
                "کد واردشده صحیح نیست."
            )

            return render(
                request,
                "accounts/verify_otp.html",
                {
                    "phone": phone,
                    "remaining": remaining,
                },
            )

        # ایجاد کاربر در اولین ورود
        user, created = User.objects.get_or_create(
            phone_number=phone,
            defaults={
                "username": phone,
            },
        )

        # ورود کاربر
        login(request, user)

        # پاک کردن اطلاعات OTP از Session
        for key in (
            "otp_phone",
            "otp_code",
            "otp_requested_at",
            "otp_expires_at",
        ):
            request.session.pop(key, None)

        # اگر پروفایل کامل نیست، ابتدا به پروفایل برود
        if not profile_is_complete(user):
            return redirect("accounts:profile")

        # بازگشت به صفحه قبلی
        next_url = request.session.pop("auth_next", None)

        if next_url:
            return redirect(next_url)

        return redirect("hotels:home")

    return render(
        request,
        "accounts/verify_otp.html",
        {
            "phone": phone,
            "remaining": remaining,
        },
    )


@login_required
def profile_view(request):

    if request.method == "POST":

        request.user.first_name = request.POST.get(
            "first_name",
            ""
        ).strip()

        request.user.last_name = request.POST.get(
            "last_name",
            ""
        ).strip()

        request.user.email = request.POST.get(
            "email",
            ""
        ).strip()

        if not request.user.first_name or not request.user.last_name:

            messages.error(
                request,
                "نام و نام خانوادگی الزامی هستند."
            )

        else:

            request.user.save(
                update_fields=[
                    "first_name",
                    "last_name",
                    "email",
                ]
            )

            messages.success(
                request,
                "اطلاعات پروفایل ذخیره شد."
            )

            # بازگشت به صفحه‌ای که کاربر از آن وارد شده بود
            next_url = request.session.pop("auth_next", None)

            if next_url:
                return redirect(next_url)

            return redirect("hotels:home")

    return render(
        request,
        "accounts/profile.html"
    )


@login_required
@require_POST
def logout_view(request):

    logout(request)

    return redirect("hotels:home")
