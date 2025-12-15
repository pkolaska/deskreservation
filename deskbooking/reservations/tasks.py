"""
Background tasks for reservation management.
These functions handle sending check-in reminders and releasing expired reservations.
"""
from django.core.mail import send_mail
from django.conf import settings
from django.utils.timezone import now
from datetime import datetime, timedelta
from .models import Reservation


def send_checkin_reminder(reservation):
    """
    Send a check-in reminder email for a reservation.
    Called 2 hours after the reservation start time.
    """
    checkin_url = f"http://127.0.0.1:8080/checkin/{reservation.checkin_token}"
    
    subject = f"🔔 Check-in wymagany - Biurko {reservation.desk.code}"
    message = f"""
Cześć!

Twoja rezerwacja biurka {reservation.desk.code} na {reservation.date} rozpoczęła się o {reservation.start_time}.

Aby potwierdzić, że korzystasz z biurka, kliknij w poniższy link:

{checkin_url}

⚠️ Masz czas do {reservation.checkin_deadline.strftime('%H:%M')} na wykonanie check-inu.
Jeśli nie zrobisz check-inu, rezerwacja zostanie automatycznie zwolniona.

Pozdrawiamy,
DeskBooking System
"""
    
    # For development, just print the link
    print(f"\n{'='*50}")
    print(f"📧 CHECK-IN REMINDER for {reservation.email}")
    print(f"Biurko: {reservation.desk.code}")
    print(f"Data: {reservation.date}")
    print(f"Check-in URL: {checkin_url}")
    print(f"Deadline: {reservation.checkin_deadline}")
    print(f"{'='*50}\n")
    
    # In production, uncomment this to send actual email:
    # send_mail(
    #     subject,
    #     message,
    #     settings.DEFAULT_FROM_EMAIL,
    #     [reservation.email],
    #     fail_silently=False,
    # )
    
    reservation.checkin_reminder_sent = True
    reservation.save()
    
    return True


def release_expired_reservations():
    """
    Release reservations that haven't checked in past their deadline.
    """
    current_time = now()
    
    # Find confirmed reservations that:
    # - Haven't checked in
    # - Haven't been released
    # - Check-in deadline has passed
    expired_reservations = Reservation.objects.filter(
        confirmed=True,
        checked_in=False,
        released=False,
        checkin_deadline__lt=current_time
    )
    
    count = 0
    for reservation in expired_reservations:
        reservation.released = True
        reservation.save()
        count += 1
        print(f"🔓 Released reservation: {reservation.desk.code} on {reservation.date} for {reservation.email}")
    
    return count


def send_pending_checkin_reminders():
    """
    Send check-in reminders for reservations that have started
    but haven't received a reminder yet.
    """
    current_time = now()
    current_date = current_time.date()
    current_time_only = current_time.time()
    
    # Find reservations that:
    # - Are confirmed
    # - Haven't checked in yet
    # - Haven't been released
    # - Haven't received a reminder
    # - Have started (start_time is in the past for today's date)
    pending_reminders = Reservation.objects.filter(
        confirmed=True,
        checked_in=False,
        released=False,
        checkin_reminder_sent=False,
        date=current_date,
        start_time__lte=current_time_only
    )
    
    count = 0
    for reservation in pending_reminders:
        send_checkin_reminder(reservation)
        count += 1
    
    return count

