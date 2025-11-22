# Dr. NN Astro Engine

## Overview

**Dr. NN Astro Engine** is a comprehensive multi-user Vedic/KP astrology system that automatically generates daily astrological snapshots and horary (Prashna) charts.

### Key Features

- ✨ **Multi-Person Support**: Store and track multiple individuals
- 📅 **Daily Automated Snapshots**: Vimshottari Dasha (A/B/C/D), Transits, Panchang
- 🔮 **Horary (Prashna) Charts**: Full KP system with sub-lords
- 🌍 **Swiss Ephemeris**: Accurate sidereal calculations with Lahiri/KP ayanamsa
- 📨 **Notifications**: Email, WhatsApp, Telegram, Webhooks
- 💾 **SQLite Database**: Easy to manage and portable
- 🖥️ **CLI Interface**: User-friendly command-line interface

---

## Table of Contents

1. [Requirements](#requirements)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Quick Start](#quick-start)
5. [Usage Guide](#usage-guide)
6. [Scheduler](#scheduler)
7. [Notifications](#notifications)
8. [Example Outputs](#example-outputs)
9. [Troubleshooting](#troubleshooting)

---

## Requirements

### System Requirements

- Python 3.8 or higher
- Linux, macOS, or Windows
- 100 MB disk space minimum

### Required Python Packages

All dependencies are listed in `requirements.txt`:

```bash
pyswisseph>=2.10.3.2
sqlalchemy>=2.0.23
APScheduler>=3.10.4
click>=8.1.7
requests>=2.31.0
pyyaml>=6.0.1
# ... and more
```

---

## Installation

### Step 1: Clone or Download

```bash
cd /path/to/TestPub
```

### Step 2: Create Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Initialize Database

```bash
python astro.py init-db
```

You should see:
```
✓ Database initialized successfully!
```

---

## Configuration

Copy the default configuration and customize it:

```bash
cp config.yaml config.local.yaml
```

Edit `config.local.yaml`:

```yaml
database:
  url: "sqlite:///dr_nn_astro/data/astro_engine.db"

scheduler:
  daily_snapshot_time: "03:00"  # Time to run daily snapshots
  timezone: "Europe/London"

ayanamsa:
  default: "LAHIRI"  # Options: LAHIRI, KP, RAMAN

panchang_api:
  provider: "vedic_rishi"  # Options: vedic_rishi, astrology_api
  api_key: "YOUR_API_KEY_HERE"  # Optional
  base_url: "https://api.vedicrishi.com/v1"

notifications:
  email:
    enabled: true
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    sender_email: "your-email@gmail.com"
    sender_password: "your-app-password"

  whatsapp:
    enabled: false
    twilio_account_sid: ""
    twilio_auth_token: ""
    twilio_whatsapp_number: ""

  telegram:
    enabled: false
    bot_token: ""

defaults:
  location:
    name: "London, UK"
    lat: 51.5074
    lon: -0.1278
    timezone: "Europe/London"
```

---

## Quick Start

### 1. Add Your First Person

```bash
python astro.py person add \
  --name "Dr. Nutan Naidu" \
  --gender "Male" \
  --dob "1985-05-15" \
  --tob "10:30:00" \
  --place "Visakhapatnam, India" \
  --lat 17.6868 \
  --lon 83.2185 \
  --tz "Asia/Kolkata" \
  --ayanamsa "LAHIRI" \
  --use-kp \
  --primary \
  --daily-tracked
```

### 2. Generate a Snapshot

```bash
python astro.py snapshot generate 1
```

### 3. View All Persons

```bash
python astro.py person list
```

### 4. Create a Horary Question

```bash
python astro.py horary create 1 137 \
  --question "Will my project be successful this year?"
```

---

## Usage Guide

### Person Management

#### Add a Person

```bash
python astro.py person add \
  --name "John Doe" \
  --gender "Male" \
  --dob "1990-01-01" \
  --tob "12:00:00" \
  --place "New York, USA" \
  --lat 40.7128 \
  --lon -74.0060 \
  --tz "America/New_York" \
  --daily-tracked
```

#### List All Persons

```bash
python astro.py person list
```

#### Show Person Details

```bash
python astro.py person show 1
```

#### Update Person

```bash
# Enable daily tracking
python astro.py person update 1 --daily-tracked

# Update current location
python astro.py person update 1 \
  --location "London, UK" \
  --lat 51.5074 \
  --lon -0.1278 \
  --tz "Europe/London"
```

### Snapshot Management

#### Generate Snapshot for Today

```bash
python astro.py snapshot generate 1
```

#### Generate Snapshot for Specific Date

```bash
python astro.py snapshot generate 1 --date "2025-12-25"
```

#### List Recent Snapshots

```bash
python astro.py snapshot list --person-id 1 --limit 10
```

#### Show Specific Snapshot

```bash
python astro.py snapshot show 1
```

### Horary Questions

#### Create Horary

```bash
python astro.py horary create <person-id> <number-1-249> \
  --question "Your question here"
```

Example:

```bash
python astro.py horary create 1 42 \
  --question "When will I get married?"
```

#### List Horaries

```bash
python astro.py horary list --person-id 1
```

#### Show Horary

```bash
python astro.py horary show 1
```

---

## Scheduler

### Running the Daily Scheduler

The scheduler automatically generates snapshots for all persons with `daily_tracked=True`.

#### Start Scheduler (runs continuously)

```bash
python -m dr_nn_astro.scheduler --config config.local.yaml
```

The scheduler will:
- Run at the time specified in `config.local.yaml` (default: 03:00)
- Generate snapshots for all daily-tracked persons
- Send notifications if configured
- Log all activities to `dr_nn_astro/logs/scheduler.log`

#### Run Once (for testing)

```bash
python -m dr_nn_astro.scheduler --config config.local.yaml --once
```

#### Running as a Background Service

**Using systemd (Linux):**

Create `/etc/systemd/system/astro-scheduler.service`:

```ini
[Unit]
Description=Dr. NN Astro Engine Scheduler
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/TestPub
Environment="PATH=/path/to/TestPub/venv/bin"
ExecStart=/path/to/TestPub/venv/bin/python -m dr_nn_astro.scheduler --config config.local.yaml
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable astro-scheduler
sudo systemctl start astro-scheduler
sudo systemctl status astro-scheduler
```

**Using cron:**

```bash
crontab -e
```

Add:

```
0 3 * * * cd /path/to/TestPub && /path/to/TestPub/venv/bin/python -m dr_nn_astro.scheduler --config config.local.yaml --once
```

---

## Notifications

### Email Setup (Gmail)

1. Enable 2-Factor Authentication in your Google Account
2. Generate an App Password: https://myaccount.google.com/apppasswords
3. Update `config.local.yaml`:

```yaml
notifications:
  email:
    enabled: true
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    sender_email: "your-email@gmail.com"
    sender_password: "your-app-password"
```

4. Enable email for a person:

```bash
python astro.py person update 1 --email your-email@gmail.com
# Note: You'll need to manually set notify_email=True in the database
```

### WhatsApp Setup (Twilio)

1. Sign up for Twilio: https://www.twilio.com/
2. Get your Account SID, Auth Token, and WhatsApp number
3. Update `config.local.yaml`:

```yaml
notifications:
  whatsapp:
    enabled: true
    twilio_account_sid: "YOUR_SID"
    twilio_auth_token: "YOUR_TOKEN"
    twilio_whatsapp_number: "+14155238886"  # Twilio sandbox or your number
```

### Telegram Setup

1. Create a bot with @BotFather
2. Get your bot token
3. Get your chat ID (message your bot and use: https://api.telegram.org/bot<TOKEN>/getUpdates)
4. Update `config.local.yaml`:

```yaml
notifications:
  telegram:
    enabled: true
    bot_token: "YOUR_BOT_TOKEN"
```

---

## Example Outputs

### Daily Snapshot Example

```
# Dr. Nutan Naidu Daily Astro Snapshot
Date: 2025-11-22
Location: London, UK (51.51N, -0.13W), TZ: Europe/London

[1] Vimshottari (Lahiri/KP)
- Mahadasha: Jupiter, 2020-05-15 → 2036-05-15
- Antardasha: Saturn, 2024-09-10 → 2027-03-22
- Pratyantardasha: Mercury, 2025-10-01 → 2026-02-15
- Sookshma: Venus, 2025-11-20 → 2025-12-05

[2] Key Transits (Sidereal)
- Saturn: Pisces 12.45° (SL: Moon, SB: Saturn)
- Jupiter: Cancer 8.32° (SL: Sun, SB: Venus)
- Rahu: Aquarius 20.15° (SL: Rahu, SB: Jupiter)
- Ketu: Leo 20.15° (SL: Ketu, SB: Jupiter)
- Mars: Gemini 5.67° (SL: Mars, SB: Moon)
- Sun: Scorpio 6.78° (SL: Mars, SB: Mercury)
- Moon: Libra 15.23° (SL: Venus, SB: Rahu)
- Mercury: Scorpio 18.90° (SL: Mars, SB: Saturn)
- Venus: Libra 22.34° (SL: Venus, SB: Mercury)

[3] Panchanga (Drik style)
- Weekday: Friday
- Tithi: Shukla Dasami
- Nakshatra: Swati
- Yoga: Vishkambha
- Karana: Kaulava
- Sunrise: 06:00, Sunset: 18:00
```

### Horary Example

```
# Horary Snapshot
Q: "Will I get the job I interviewed for?"
Number: 42
Asked by: Dr. Nutan Naidu
Asked at: 2025-11-22 14:30:00, Location: London, UK (51.51N, -0.13W, TZ: Europe/London)

[Horary KP Chart]

Lagna (Ascendant): Gemini 10.24° | Naks: Ardra, SL: Rahu, SB: Venus, SS: Mercury

House Cusps:
  Cusp  1: Gemini       10.24° | SL: Rahu   , SB: Venus  , SS: Mercury
  Cusp  2: Cancer       10.24° | SL: Jupiter, SB: Moon   , SS: Saturn
  Cusp  3: Leo          10.24° | SL: Ketu   , SB: Sun    , SS: Mars
  ...
  Cusp 10: Pisces       10.24° | SL: Jupiter, SB: Saturn , SS: Venus
  Cusp 11: Aries        10.24° | SL: Mars   , SB: Ketu   , SS: Sun

Planetary Positions:
  Sun    : Scorpio      6.78° | House:  6, SL: Mars   , SB: Mercury, SS: Venus
  Moon   : Libra       15.23° | House:  5, SL: Venus  , SB: Rahu   , SS: Saturn
  Mars   : Gemini       5.67° | House:  1, SL: Mars   , SB: Moon   , SS: Jupiter
  ...
```

---

## Troubleshooting

### Issue: Swiss Ephemeris files not found

**Solution:** pyswisseph usually includes ephemeris files. If you encounter issues:

```bash
pip install --upgrade pyswisseph
```

### Issue: Database locked error

**Solution:** Ensure only one process is accessing the database at a time. If using scheduler, don't run manual commands simultaneously.

### Issue: Panchang API not working

**Solution:** The system includes a fallback basic panchang calculator if no API is configured. For production use, sign up for a Panchang API service.

### Issue: Notifications not sending

**Solution:**
1. Check your config file has correct credentials
2. Check logs: `dr_nn_astro/logs/scheduler.log`
3. Test email/WhatsApp/Telegram settings separately
4. Ensure firewall allows outbound SMTP/HTTPS connections

### Issue: Scheduler not running at correct time

**Solution:**
1. Check timezone in `config.local.yaml`
2. Ensure system time is correct: `date`
3. Check scheduler logs

---

## Project Structure

```
TestPub/
├── dr_nn_astro/
│   ├── __init__.py
│   ├── models/              # Database models
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── person.py
│   │   ├── daily_snapshot.py
│   │   └── horary_question.py
│   ├── engines/             # Calculation engines
│   │   ├── __init__.py
│   │   ├── ephemeris.py     # Swiss Ephemeris wrapper
│   │   ├── vimshottari.py   # Dasha calculations
│   │   ├── kp_system.py     # KP sub-lords
│   │   └── panchang.py      # Panchang API
│   ├── utils/               # Utilities
│   │   ├── __init__.py
│   │   ├── snapshot_generator.py
│   │   ├── horary_generator.py
│   │   └── text_formatter.py
│   ├── cli/                 # CLI interface
│   │   ├── __init__.py
│   │   └── main.py
│   ├── data/                # Database storage
│   ├── logs/                # Log files
│   ├── scheduler.py         # Daily scheduler
│   └── notifications.py     # Notification manager
├── astro.py                 # Main entry point
├── requirements.txt         # Dependencies
├── config.yaml              # Default configuration
└── README_ASTRO.md          # This file
```

---

## Technical Details

### Astrological Calculations

- **Ephemeris**: Swiss Ephemeris (highly accurate)
- **Zodiac**: Sidereal (Lahiri/KP ayanamsa)
- **Dasha System**: Vimshottari (120-year cycle)
- **KP System**: Full implementation with Star-lord, Sub-lord, Sub-sub-lord
- **House System**: Placidus (configurable)

### Database Schema

- **Person**: Birth data, preferences, notification settings
- **DailySnapshot**: Vimshottari, transits, panchang (JSON + text)
- **HoraryQuestion**: KP horary charts with full data

### Performance

- Snapshot generation: ~1-2 seconds per person
- Database: SQLite (portable, no server needed)
- Memory usage: <100 MB typical

---

## License

This project is provided as-is for personal and academic use.

---

## Support

For issues or questions:
1. Check this README
2. Review the code comments
3. Check logs in `dr_nn_astro/logs/`

---

## Version

**Version 1.0.0** - Initial Release

---

**Built with ❤️ for Dr. Nutan Naidu**
