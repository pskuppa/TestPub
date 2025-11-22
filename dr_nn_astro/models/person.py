"""
Person model - Stores birth details for each individual
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.sql import func
from .base import Base


class Person(Base):
    """
    Represents an individual whose astrological chart is tracked.

    Stores complete birth data and preferences for daily tracking.
    """
    __tablename__ = 'persons'

    # Primary key
    person_id = Column(Integer, primary_key=True, autoincrement=True)

    # Basic information
    full_name = Column(String(200), nullable=False)
    gender = Column(String(20))  # Male, Female, Other

    # Birth data
    dob = Column(String(10), nullable=False)  # YYYY-MM-DD
    tob = Column(String(8), nullable=False)   # HH:MM:SS (24-hour)
    birth_place = Column(String(200), nullable=False)

    # Geographic coordinates
    lat = Column(Float, nullable=False)  # Latitude
    lon = Column(Float, nullable=False)  # Longitude
    timezone_birth = Column(String(50), nullable=False)  # e.g., "Asia/Kolkata"

    # Astrological settings
    ayanamsa = Column(String(20), default="LAHIRI")  # LAHIRI, KP, RAMAN
    use_kp = Column(Boolean, default=True)  # Enable KP calculations

    # Flags
    is_primary = Column(Boolean, default=False)  # Main user
    daily_tracked = Column(Boolean, default=False)  # Auto-generate daily snapshots

    # Current/default location for transits (can differ from birth place)
    current_location_name = Column(String(200))
    current_lat = Column(Float)
    current_lon = Column(Float)
    current_timezone = Column(String(50))

    # Notification preferences
    notify_email = Column(Boolean, default=False)
    email_address = Column(String(200))

    notify_whatsapp = Column(Boolean, default=False)
    whatsapp_number = Column(String(20))

    notify_telegram = Column(Boolean, default=False)
    telegram_chat_id = Column(String(100))

    notify_webhook = Column(Boolean, default=False)
    webhook_url = Column(String(500))

    # Notes for calibration events
    notes = Column(Text)  # e.g., "Marriage: 2020-08, Child born: 2021-03"

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Person(id={self.person_id}, name='{self.full_name}', dob={self.dob})>"

    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'person_id': self.person_id,
            'full_name': self.full_name,
            'gender': self.gender,
            'dob': self.dob,
            'tob': self.tob,
            'birth_place': self.birth_place,
            'lat': self.lat,
            'lon': self.lon,
            'timezone_birth': self.timezone_birth,
            'ayanamsa': self.ayanamsa,
            'use_kp': self.use_kp,
            'is_primary': self.is_primary,
            'daily_tracked': self.daily_tracked,
            'current_location': {
                'name': self.current_location_name,
                'lat': self.current_lat,
                'lon': self.current_lon,
                'timezone': self.current_timezone
            } if self.current_location_name else None,
            'notifications': {
                'email': {'enabled': self.notify_email, 'address': self.email_address},
                'whatsapp': {'enabled': self.notify_whatsapp, 'number': self.whatsapp_number},
                'telegram': {'enabled': self.notify_telegram, 'chat_id': self.telegram_chat_id},
                'webhook': {'enabled': self.notify_webhook, 'url': self.webhook_url}
            },
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
