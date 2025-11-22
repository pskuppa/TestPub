"""
HoraryQuestion model - Stores KP horary (Prashna) questions and charts
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .base import Base
import json


class HoraryQuestion(Base):
    """
    Represents a KP horary (Prashna) question.

    Stores the question details and complete KP chart data.
    """
    __tablename__ = 'horary_questions'

    # Primary key
    horary_id = Column(Integer, primary_key=True, autoincrement=True)

    # KP horary number (1-249)
    number = Column(Integer, nullable=False)

    # Question details
    question_text = Column(Text, nullable=False)

    # Who is asking
    asked_by_person_id = Column(Integer, ForeignKey('persons.person_id'), nullable=False)

    # Related person (optional - if question is about someone else)
    related_person_id = Column(Integer, ForeignKey('persons.person_id'))

    # Question timestamp and location
    asked_datetime = Column(DateTime(timezone=True), nullable=False)
    asked_date = Column(String(10))  # YYYY-MM-DD for easy querying

    asked_location_name = Column(String(200))
    asked_location_lat = Column(Float, nullable=False)
    asked_location_lon = Column(Float, nullable=False)
    asked_location_tz = Column(String(50), nullable=False)

    # Horary chart data (stored as JSON)
    # Contains: lagna, cusps, planets with KP data (SL, SB, SS)
    horary_chart_json = Column(Text, nullable=False)

    # Pre-formatted text block for horary analysis
    summary_text = Column(Text, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    asked_by = relationship("Person", foreign_keys=[asked_by_person_id], backref="horary_questions_asked")
    related_person = relationship("Person", foreign_keys=[related_person_id], backref="horary_questions_related")

    def __repr__(self):
        return f"<HoraryQuestion(id={self.horary_id}, number={self.number}, date={self.asked_date})>"

    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'horary_id': self.horary_id,
            'number': self.number,
            'question_text': self.question_text,
            'asked_by_person_id': self.asked_by_person_id,
            'related_person_id': self.related_person_id,
            'asked_datetime': self.asked_datetime.isoformat() if self.asked_datetime else None,
            'asked_date': self.asked_date,
            'location': {
                'name': self.asked_location_name,
                'lat': self.asked_location_lat,
                'lon': self.asked_location_lon,
                'timezone': self.asked_location_tz
            },
            'horary_chart': json.loads(self.horary_chart_json) if self.horary_chart_json else None,
            'summary_text': self.summary_text,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def get_horary_chart(self):
        """Parse and return horary chart data as dict"""
        return json.loads(self.horary_chart_json) if self.horary_chart_json else {}
