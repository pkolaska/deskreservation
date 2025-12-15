from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.utils.timezone import now
from datetime import datetime
from .models import Desk, Reservation

def index(request):
    desks = Desk.objects.all()
    
    # Get filter parameters
    selected_date = request.GET.get('date', '')
    selected_start = request.GET.get('start_time', '')
    selected_end = request.GET.get('end_time', '')
    
    # Check availability for each desk
    desk_availability = []
    for desk in desks:
        is_available = True
        reservation_info = None
        
        if selected_date and selected_start and selected_end:
            # Check for collisions with confirmed, non-released reservations
            collision = Reservation.objects.filter(
                desk=desk,
                date=selected_date,
                start_time__lt=selected_end,
                end_time__gt=selected_start,
                released=False
            ).first()
            
            if collision:
                is_available = False
                reservation_info = collision
        
        desk_availability.append({
            'desk': desk,
            'is_available': is_available,
            'reservation': reservation_info,
        })
    
    return render(request, "index.html", {
        "desk_availability": desk_availability,
        "selected_date": selected_date,
        "selected_start": selected_start,
        "selected_end": selected_end,
        "has_filter": bool(selected_date and selected_start and selected_end),
    })


def reserve_desk(request, desk_code):
    desk = get_object_or_404(Desk, code=desk_code)

    if request.method == "POST":
        email = request.POST["email"]
        date = request.POST["date"]
        start = request.POST["start_time"]
        end = request.POST["end_time"]

        start_dt = datetime.strptime(start, "%H:%M")
        end_dt = datetime.strptime(end, "%H:%M")

        if (end_dt - start_dt).seconds > 10 * 3600:
            return render(request, "error.html", {
                "title": "Błąd rezerwacji",
                "message": "Maksymalny czas rezerwacji to 10 godzin."
            })

        # Only check non-released reservations for collisions
        collision = Reservation.objects.filter(
            desk=desk,
            date=date,
            start_time__lt=end,
            end_time__gt=start,
            released=False
        ).exists()

        if collision:
            return render(request, "error.html", {
                "title": "Biurko zajęte",
                "message": "To biurko jest już zarezerwowane w wybranym terminie. Wybierz inny termin lub inne biurko."
            })

        reservation = Reservation.objects.create(
            desk=desk,
            email=email,
            date=date,
            start_time=start,
            end_time=end
        )

        print(
            f"Confirm: http://127.0.0.1:8080/confirm/{reservation.confirmation_token}"
        )

        return render(request, "reservation_created.html", {"reservation": reservation})

    # Pre-fill from query parameters if coming from filtered index
    prefill_date = request.GET.get('date', '')
    prefill_start = request.GET.get('start_time', '')
    prefill_end = request.GET.get('end_time', '')
    
    return render(request, "reserve.html", {
        "desk": desk,
        "prefill_date": prefill_date,
        "prefill_start": prefill_start,
        "prefill_end": prefill_end,
    })


def confirm_reservation(request, token):
    reservation = get_object_or_404(
        Reservation,
        confirmation_token=token
    )

    if reservation.released:
        return render(request, "error.html", {
            "title": "Rezerwacja zwolniona",
            "message": "Ta rezerwacja została zwolniona z powodu braku potwierdzenia lub check-inu."
        })

    if now() > reservation.confirmation_deadline:
        return render(request, "error.html", {
            "title": "Termin minął",
            "message": "Czas na potwierdzenie rezerwacji już minął. Rezerwacja nie jest już aktywna."
        })

    reservation.confirmed = True
    reservation.save()

    # Print check-in link (will be sent 2h after reservation starts)
    print(
        f"Check-in link (send 2h after start): http://127.0.0.1:8080/checkin/{reservation.checkin_token}"
    )

    return render(request, "confirmed.html", {"reservation": reservation})


def checkin_reservation(request, token):
    """Handle check-in for a reservation"""
    reservation = get_object_or_404(
        Reservation,
        checkin_token=token
    )

    if reservation.released:
        return render(request, "checkin_failed.html", {
            "message": "Ta rezerwacja została zwolniona z powodu braku check-inu.",
            "reservation": reservation
        })

    if not reservation.confirmed:
        return render(request, "checkin_failed.html", {
            "message": "Ta rezerwacja nie została potwierdzona.",
            "reservation": reservation
        })

    if now() > reservation.checkin_deadline:
        reservation.released = True
        reservation.save()
        return render(request, "checkin_failed.html", {
            "message": "Czas na check-in minął. Rezerwacja została zwolniona.",
            "reservation": reservation
        })

    if reservation.checked_in:
        return render(request, "checkin_success.html", {
            "message": "Już wcześniej zrobiłeś check-in!",
            "reservation": reservation
        })

    reservation.checked_in = True
    reservation.save()

    return render(request, "checkin_success.html", {
        "message": "Check-in zakończony pomyślnie! Biurko jest Twoje.",
        "reservation": reservation
    })
