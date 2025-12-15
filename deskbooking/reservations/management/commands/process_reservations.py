"""
Management command to process reservations.
Run this periodically (e.g., every 5 minutes via cron or Task Scheduler).

Usage:
    python manage.py process_reservations

This command will:
1. Send check-in reminders for reservations that have started
2. Release reservations that haven't checked in past their deadline
"""
from django.core.management.base import BaseCommand
from reservations.tasks import (
    send_pending_checkin_reminders,
    release_expired_reservations
)


class Command(BaseCommand):
    help = 'Process reservations: send check-in reminders and release expired ones'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Processing reservations...'))
        
        # Send check-in reminders
        reminders_sent = send_pending_checkin_reminders()
        if reminders_sent > 0:
            self.stdout.write(
                self.style.SUCCESS(f'✉️  Sent {reminders_sent} check-in reminder(s)')
            )
        
        # Release expired reservations
        released_count = release_expired_reservations()
        if released_count > 0:
            self.stdout.write(
                self.style.WARNING(f'🔓 Released {released_count} expired reservation(s)')
            )
        
        if reminders_sent == 0 and released_count == 0:
            self.stdout.write(self.style.SUCCESS('✓ No pending actions'))
        
        self.stdout.write(self.style.SUCCESS('Done!'))

