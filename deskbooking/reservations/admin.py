from django.contrib import admin
from .models import Desk, Reservation

@admin.register(Desk)
class DeskAdmin(admin.ModelAdmin):
    list_display = ("code", "floor")

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "desk", "date", "start_time", "end_time", 
        "email", "confirmed", "checked_in", "released"
    )
    list_filter = ("date", "confirmed", "checked_in", "released")
    search_fields = ("email", "desk__code")
    readonly_fields = (
        "id", "confirmation_token", "checkin_token", 
        "confirmation_deadline", "checkin_deadline", "created_at"
    )
    fieldsets = (
        ("Rezerwacja", {
            "fields": ("desk", "email", "date", "start_time", "end_time")
        }),
        ("Status potwierdzenia", {
            "fields": ("confirmed", "confirmation_token", "confirmation_deadline")
        }),
        ("Status check-in", {
            "fields": ("checked_in", "checkin_token", "checkin_deadline", "checkin_reminder_sent")
        }),
        ("Status rezerwacji", {
            "fields": ("released", "created_at")
        }),
    )