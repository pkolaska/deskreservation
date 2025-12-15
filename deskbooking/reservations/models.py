from django.db import models
from datetime import datetime, time, timedelta, date as date_type
import uuid

class Desk(models.Model):
    code = models.CharField(max_length=10, primary_key=True)
    floor = models.IntegerField(default=1)

    def __str__(self):
        return self.code


class Reservation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    desk = models.ForeignKey(Desk, on_delete=models.CASCADE)

    email = models.EmailField()
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    # Confirmation fields
    confirmed = models.BooleanField(default=False)
    confirmation_deadline = models.DateTimeField(null=True, blank=True)
    confirmation_token = models.UUIDField(default=uuid.uuid4)

    # Check-in fields
    checked_in = models.BooleanField(default=False)
    checkin_token = models.UUIDField(default=uuid.uuid4)
    checkin_deadline = models.DateTimeField(null=True, blank=True)
    checkin_reminder_sent = models.BooleanField(default=False)

    # Status
    released = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Convert date string to date object if needed
        reservation_date = self.date
        if isinstance(reservation_date, str):
            reservation_date = datetime.strptime(reservation_date, "%Y-%m-%d").date()
        
        # Convert start_time string to time object if needed
        start_time_obj = self.start_time
        if isinstance(start_time_obj, str):
            start_time_obj = datetime.strptime(start_time_obj, "%H:%M").time()
        
        start_datetime = datetime.combine(reservation_date, start_time_obj)
        
        # Confirmation deadline: 15 min before reservation starts
        # (but at least 15 min from now for immediate bookings)
        if not self.confirmation_deadline:
            deadline_before_start = start_datetime - timedelta(minutes=15)
            min_deadline = datetime.now() + timedelta(minutes=15)
            self.confirmation_deadline = max(deadline_before_start, min_deadline)
        
        # Check-in deadline: 2 hours after reservation starts
        # (check-in email sent when reservation begins)
        if not self.checkin_deadline:
            self.checkin_deadline = start_datetime + timedelta(hours=2)
        super().save(*args, **kwargs)

    @property
    def is_active(self):
        """Reservation is active if confirmed, checked-in, and not released"""
        return self.confirmed and not self.released

    def __str__(self):
        return f"{self.desk.code} - {self.date} ({self.start_time}-{self.end_time})"
