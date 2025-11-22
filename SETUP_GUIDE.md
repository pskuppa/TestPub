# Dr. NN Astro Engine - Complete Setup Guide

## What You Need to Execute the Code

### 1. System Requirements

✅ **Operating System**: Linux, macOS, or Windows
✅ **Python**: Version 3.8 or higher
✅ **Disk Space**: Minimum 100 MB
✅ **Internet**: Required for Panchang API (optional) and notifications

### 2. Dependencies Installation

All required Python packages are listed in `requirements.txt`.

---

## Step-by-Step Setup

### Step 1: Verify Python Installation

```bash
python3 --version
```

You should see Python 3.8 or higher. If not, install Python from https://www.python.org/

### Step 2: Navigate to Project Directory

```bash
cd /path/to/TestPub
```

### Step 3: Create Virtual Environment (Highly Recommended)

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

Your terminal prompt should now show `(venv)`.

### Step 4: Install All Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- `pyswisseph` - Swiss Ephemeris for planetary calculations
- `sqlalchemy` - Database ORM
- `APScheduler` - Task scheduler
- `click` - CLI framework
- `requests` - HTTP library
- `pyyaml` - Configuration parser
- `twilio` - WhatsApp support (optional)
- `python-telegram-bot` - Telegram support (optional)
- And other supporting libraries

### Step 5: Initialize Configuration

```bash
# Copy the default config
cp config.yaml config.local.yaml
```

Edit `config.local.yaml` with your settings (explained below).

### Step 6: Initialize Database

```bash
python astro.py init-db
```

Expected output:
```
✓ Database initialized successfully!
```

This creates:
- `dr_nn_astro/data/` directory
- `astro_engine.db` SQLite database file

---

## Configuration Explained

### Basic Configuration (config.local.yaml)

```yaml
# Database Configuration
database:
  url: "sqlite:///dr_nn_astro/data/astro_engine.db"
  # You can use PostgreSQL or MySQL if needed:
  # url: "postgresql://user:pass@localhost/astro_db"

# Scheduler Settings
scheduler:
  daily_snapshot_time: "03:00"  # 24-hour format (HH:MM)
  timezone: "Europe/London"     # Your timezone

# Ayanamsa (Zodiacal Offset)
ayanamsa:
  default: "LAHIRI"  # Options: LAHIRI, KP, RAMAN

# Panchang API (Optional but recommended)
panchang_api:
  provider: "vedic_rishi"  # or "astrology_api", "divine_api"
  api_key: ""              # Leave empty to use fallback calculator
  base_url: "https://api.vedicrishi.com/v1"

# Notifications (Optional)
notifications:
  email:
    enabled: false  # Set to true to enable
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    sender_email: "your-email@gmail.com"
    sender_password: "your-app-password"  # Use app-specific password

  whatsapp:
    enabled: false  # Set to true to enable
    twilio_account_sid: ""
    twilio_auth_token: ""
    twilio_whatsapp_number: "+14155238886"

  telegram:
    enabled: false  # Set to true to enable
    bot_token: ""

  webhook:
    enabled: false  # Set to true to enable
    url: ""

# Default Location (for persons without explicit location)
defaults:
  location:
    name: "London, UK"
    lat: 51.5074
    lon: -0.1278
    timezone: "Europe/London"
```

---

## First Run - Adding Yourself

### Option 1: Using CLI (Recommended)

```bash
python astro.py person add \
  --name "Your Name" \
  --gender "Male" \
  --dob "1985-05-15" \
  --tob "10:30:00" \
  --place "Your Birth City, Country" \
  --lat 17.6868 \
  --lon 83.2185 \
  --tz "Asia/Kolkata" \
  --ayanamsa "LAHIRI" \
  --use-kp \
  --primary \
  --daily-tracked
```

**Parameters Explained:**
- `--name`: Your full name
- `--gender`: Male/Female/Other
- `--dob`: Date of birth in YYYY-MM-DD format
- `--tob`: Time of birth in HH:MM:SS format (24-hour)
- `--place`: Birth place as text
- `--lat`: Latitude (use Google Maps to find)
- `--lon`: Longitude (use Google Maps to find)
- `--tz`: Timezone (find yours: https://en.wikipedia.org/wiki/List_of_tz_database_time_zones)
- `--ayanamsa`: LAHIRI (most common) or KP or RAMAN
- `--use-kp`: Enables KP system calculations
- `--primary`: Marks you as the primary user
- `--daily-tracked`: Enables automatic daily snapshots

### Option 2: Using Python Script

Create `add_me.py`:

```python
from dr_nn_astro.models import init_db, session_scope, Person

init_db()

with session_scope() as session:
    person = Person(
        full_name="Your Name",
        gender="Male",
        dob="1985-05-15",
        tob="10:30:00",
        birth_place="Your City, Country",
        lat=17.6868,
        lon=83.2185,
        timezone_birth="Asia/Kolkata",
        ayanamsa="LAHIRI",
        use_kp=True,
        is_primary=True,
        daily_tracked=True,
        current_location_name="London, UK",
        current_lat=51.5074,
        current_lon=-0.1278,
        current_timezone="Europe/London"
    )
    session.add(person)
    session.commit()
    print(f"✓ Added person with ID: {person.person_id}")
```

Run:
```bash
python add_me.py
```

---

## Testing - Generate Your First Snapshot

### Generate Snapshot for Today

```bash
python astro.py snapshot generate 1
```

You should see output like:

```
================================================================================
# Your Name Daily Astro Snapshot
Date: 2025-11-22
Location: London, UK (51.51N, -0.13W), TZ: Europe/London

[1] Vimshottari (Lahiri/KP)
- Mahadasha: Jupiter, 2020-05-15 → 2036-05-15
- Antardasha: Saturn, 2024-09-10 → 2027-03-22
- Pratyantardasha: Mercury, 2025-10-01 → 2026-02-15
- Sookshma: Venus, 2025-11-20 → 2025-12-05

[2] Key Transits (Sidereal)
- Saturn: Pisces 12.45°
- Jupiter: Cancer 8.32°
...

[3] Panchanga (Drik style)
- Weekday: Friday
- Tithi: Shukla Dasami
...
================================================================================

✓ Snapshot saved with ID: 1
```

---

## Running the Scheduler

### Test Run (Once)

```bash
python -m dr_nn_astro.scheduler --config config.local.yaml --once
```

This will:
1. Find all persons with `daily_tracked=True`
2. Generate snapshots for each
3. Send notifications if configured
4. Exit

### Continuous Run

```bash
python -m dr_nn_astro.scheduler --config config.local.yaml
```

This will:
1. Run continuously
2. Execute daily at the time specified in config (default: 03:00)
3. Keep running until you press Ctrl+C

---

## Common Execution Requirements

### To Find Your Birth Coordinates

1. Go to Google Maps: https://www.google.com/maps
2. Search for your birth city
3. Right-click on the exact location
4. Click the coordinates (they'll be copied)
5. Format: First number is Latitude, Second is Longitude

Example: `17.6868, 83.2185`

### To Find Your Timezone

Visit: https://en.wikipedia.org/wiki/List_of_tz_database_time_zones

Examples:
- India: `Asia/Kolkata`
- London: `Europe/London`
- New York: `America/New_York`
- Los Angeles: `America/Los_Angeles`
- Tokyo: `Asia/Tokyo`

### To Verify Installation

```bash
# Check Python version
python3 --version

# Check if pyswisseph is installed
python3 -c "import swisseph; print('Swiss Ephemeris OK')"

# Check if database can be accessed
python3 -c "from dr_nn_astro.models import init_db; init_db(); print('Database OK')"

# List all persons
python astro.py person list
```

---

## Execution Checklist

✅ Python 3.8+ installed
✅ Virtual environment created and activated
✅ Dependencies installed (`pip install -r requirements.txt`)
✅ Configuration file created (`config.local.yaml`)
✅ Database initialized (`python astro.py init-db`)
✅ At least one person added
✅ First snapshot generated successfully

---

## Next Steps

1. **Add Family Members**: Use `python astro.py person add` for each person
2. **Enable Daily Tracking**: Update persons with `--daily-tracked`
3. **Setup Notifications**: Configure email/WhatsApp/Telegram in config
4. **Run Scheduler**: Start the scheduler to automate daily snapshots
5. **Create Horary Charts**: Use `python astro.py horary create` for questions

---

## Troubleshooting

### Error: "ModuleNotFoundError: No module named 'swisseph'"

**Solution:**
```bash
pip install pyswisseph
```

### Error: "Database is locked"

**Solution:** Only one process can write to SQLite at a time. Stop the scheduler before running manual commands.

### Error: "Permission denied"

**Solution:**
```bash
chmod +x astro.py
# Or always use: python astro.py
```

### Swiss Ephemeris Data Files

pyswisseph includes ephemeris files. If you need extended files:
1. Download from: https://www.astro.com/ftp/swisseph/ephe/
2. Place in: `~/.local/share/swisseph/ephe/` (Linux/Mac) or `%APPDATA%\swisseph\ephe\` (Windows)

---

## Performance Notes

- **Snapshot Generation**: ~1-2 seconds per person
- **Memory Usage**: ~50-100 MB
- **Database Size**: ~1 MB per 1000 snapshots
- **CPU Usage**: Minimal (spikes during calculation)

---

## Support & Contact

For technical issues:
1. Check this guide
2. Review `README_ASTRO.md`
3. Check logs in `dr_nn_astro/logs/`
4. Review error messages carefully

---

**You're all set! Enjoy your personal astrology engine! 🌟**
