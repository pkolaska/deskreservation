# 🖥️ DeskBooking System

A Django-based desk reservation system for office space management. Users can browse available desks, make reservations, confirm them, and check-in when they arrive at the office.

## 📋 Features

- **Browse Desks** - View all available desks with date/time filtering
- **Make Reservations** - Book a desk for a specific date and time range (max 10 hours)
- **Email Confirmation** - Confirm reservation before it starts
- **Office Check-in** - Check-in within 2 hours of reservation start
- **Auto-release** - Unconfirmed or no-show reservations are automatically released
- **Admin Panel** - Full Django admin for managing desks and reservations

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

1. **Clone/navigate to the project:**
   ```powershell
   cd c:\hcktn-rerserv\deskbooking
   ```

2. **Install dependencies:**
   ```powershell
   pip install django
   ```

3. **Run migrations:**
   ```powershell
   python manage.py migrate
   ```

4. **Create admin user (optional):**
   ```powershell
   python manage.py createsuperuser
   ```

5. **Run the server:**
   ```powershell
   python manage.py runserver 8080
   ```

6. **Open in browser:**
   - Main app: http://127.0.0.1:8080/
   - Admin panel: http://127.0.0.1:8080/admin/

## 📖 How It Works

### Reservation Flow

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  1. Reserve     │────▶│  2. Confirm     │────▶│  3. Check-in    │────▶│  4. Done! ✓     │
│  (create)       │     │  (before start) │     │  (within 2h)    │     │  (desk is yours)│
└─────────────────┘     └─────────────────┘     └─────────────────┘     └─────────────────┘
                                │                        │
                                ▼                        ▼
                        ┌───────────────┐        ┌───────────────┐
                        │ ❌ Released   │        │ ❌ Released   │
                        │ (deadline     │        │ (no check-in) │
                        │  passed)      │        │               │
                        └───────────────┘        └───────────────┘
```

### Step-by-Step

1. **User creates reservation**
   - Selects desk, date, and time range
   - Confirmation link printed in server console (in production: sent via email)

2. **User confirms reservation**
   - Must confirm before reservation start time
   - If not confirmed → reservation is released

3. **Check-in at office**
   - When reservation starts, check-in link is available
   - User has **2 hours** from start time to check-in
   - If no check-in → reservation is released (desk becomes available)

4. **Reservation complete**
   - User has confirmed presence
   - Desk is reserved for the full time period

## 🗄️ Database Models

### Desk
| Field | Type | Description |
|-------|------|-------------|
| `code` | CharField | Primary key, e.g., "A1", "B2" |
| `floor` | IntegerField | Floor number |

### Reservation
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Unique identifier |
| `desk` | ForeignKey | Reference to Desk |
| `email` | EmailField | User's email |
| `date` | DateField | Reservation date |
| `start_time` | TimeField | Start time |
| `end_time` | TimeField | End time |
| `confirmed` | Boolean | Has user confirmed? |
| `confirmation_deadline` | DateTime | Deadline to confirm |
| `confirmation_token` | UUID | Token for confirm link |
| `checked_in` | Boolean | Has user checked in? |
| `checkin_deadline` | DateTime | Deadline for check-in (start + 2h) |
| `checkin_token` | UUID | Token for check-in link |
| `checkin_reminder_sent` | Boolean | Was reminder sent? |
| `released` | Boolean | Was reservation cancelled? |
| `created_at` | DateTime | When reservation was created |

## 🔗 URL Endpoints

| URL | Description |
|-----|-------------|
| `/` | Main page - desk list with availability filter |
| `/reserve/<desk_code>/` | Reservation form for specific desk |
| `/confirm/<token>/` | Confirm reservation |
| `/checkin/<token>/` | Check-in for reservation |
| `/admin/` | Django admin panel |

## ⚙️ Background Tasks

To process check-in reminders and release expired reservations, run:

```powershell
python manage.py process_reservations
```

**Recommended:** Set up a scheduled task (Windows Task Scheduler or cron) to run this every 5-10 minutes.

### What it does:
- Sends check-in reminders for started reservations
- Releases reservations that missed check-in deadline

## 📁 Project Structure

```
deskbooking/
├── deskbooking/           # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── reservations/          # Main app
│   ├── models.py          # Desk, Reservation models
│   ├── views.py           # View functions
│   ├── urls.py            # URL routing
│   ├── admin.py           # Admin configuration
│   ├── tasks.py           # Background task functions
│   ├── templates/         # HTML templates
│   │   ├── index.html
│   │   ├── reserve.html
│   │   ├── reservation_created.html
│   │   ├── confirmed.html
│   │   ├── checkin_success.html
│   │   ├── checkin_failed.html
│   │   └── error.html
│   └── management/
│       └── commands/
│           └── process_reservations.py
├── db.sqlite3             # SQLite database
├── manage.py
└── README.md
```

## 🎨 UI Features

- Modern dark theme with gradient background
- Glassmorphism card design
- Responsive layout (mobile-friendly)
- Animated status indicators
- Color-coded availability (green/red/yellow)

## 📝 Notes

- **Development mode:** Confirmation and check-in links are printed to the server console
- **Production:** Implement actual email sending in `tasks.py`
- **Time zone:** Currently uses server's local time (configure `TIME_ZONE` in settings.py)
- **Max reservation:** 10 hours per booking

## 🛠️ Adding Desks

Via Django Admin:
1. Go to http://127.0.0.1:8080/admin/
2. Click "Desks" → "Add Desk"
3. Enter code (e.g., "A1") and floor number

Or via Django shell:
```powershell
python manage.py shell
```
```python
from reservations.models import Desk
Desk.objects.create(code="A1", floor=1)
Desk.objects.create(code="A2", floor=1)
Desk.objects.create(code="B1", floor=2)
```

---

© 2025 DeskBooking System

