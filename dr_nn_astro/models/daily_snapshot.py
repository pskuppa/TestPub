"""
DailySnapshot model - Stores daily astrological snapshots for tracked persons
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .base import Base
import json


class DailySnapshot(Base):
    """
    Represents a daily astrological snapshot for a person.

    Contains Vimshottari dasha, transits, and panchang data for a specific date.
    """
    __tablename__ = 'daily_snapshots'

    # Primary key
    snapshot_id = Column(Integer, primary_key=True, autoincrement=True)

    # Foreign key to Person
    person_id = Column(Integer, ForeignKey('persons.person_id'), nullable=False)

    # Date and location for this snapshot
    date = Column(String(10), nullable=False)  # YYYY-MM-DD

    location_name = Column(String(200))
    location_lat = Column(Float, nullable=False)
    location_lon = Column(Float, nullable=False)
    location_tz = Column(String(50), nullable=False)

    # Astrological data (stored as JSON)
    vimshottari_json = Column(Text, nullable=False)  # Mahadasha, Antardasha, Pratyantardasha, Sookshma
    transits_json = Column(Text, nullable=False)     # Planetary positions
    panchanga_json = Column(Text)                     # Tithi, Nakshatra, Yoga, Karana, etc.

    # Pre-formatted text block for AI/user consumption
    summary_text = Column(Text, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    person = relationship("Person", backref="daily_snapshots")

    # Ensure one snapshot per person per date
    __table_args__ = (
        UniqueConstraint('person_id', 'date', name='uix_person_date'),
    )

    def __repr__(self):
        return f"<DailySnapshot(id={self.snapshot_id}, person_id={self.person_id}, date={self.date})>"

    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'snapshot_id': self.snapshot_id,
            'person_id': self.person_id,
            'date': self.date,
            'location': {
                'name': self.location_name,
                'lat': self.location_lat,
                'lon': self.location_lon,
                'timezone': self.location_tz
            },
            'vimshottari': json.loads(self.vimshottari_json) if self.vimshottari_json else None,
            'transits': json.loads(self.transits_json) if self.transits_json else None,
            'panchanga': json.loads(self.panchanga_json) if self.panchanga_json else None,
            'summary_text': self.summary_text,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def get_vimshottari(self):
        """Parse and return Vimshottari data as dict"""
        return json.loads(self.vimshottari_json) if self.vimshottari_json else {}

    def get_transits(self):
        """Parse and return transits data as dict"""
        return json.loads(self.transits_json) if self.transits_json else {}

    def get_panchanga(self):
        """Parse and return panchanga data as dict"""
        return json.loads(self.panchanga_json) if self.panchanga_json else {}
