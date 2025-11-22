"""
Horary Generator - Creates KP horary charts

Generates horary (Prashna) charts using KP system.
"""

from datetime import datetime
import pytz
import json
from typing import Dict, Optional
import logging

from ..engines import SwissEphemeris, KPSystem
from ..models import Person, HoraryQuestion
from .text_formatter import TextFormatter

logger = logging.getLogger(__name__)


class HoraryGenerator:
    """
    Generates KP horary charts for questions.
    """

    def __init__(self):
        """Initialize horary generator."""
        self.text_formatter = TextFormatter()

    def generate_horary(
        self,
        person: Person,
        number: int,
        question_text: str,
        asked_datetime: Optional[datetime] = None,
        location_lat: Optional[float] = None,
        location_lon: Optional[float] = None,
        location_tz: Optional[str] = None,
        location_name: Optional[str] = None,
        related_person_id: Optional[int] = None,
        ayanamsa: str = 'KP'
    ) -> HoraryQuestion:
        """
        Generate a KP horary chart.

        Args:
            person: Person asking the question
            number: KP horary number (1-249)
            question_text: The question
            asked_datetime: When the question was asked (default: now)
            location_lat: Location latitude (default: person's current location)
            location_lon: Location longitude
            location_tz: Location timezone
            location_name: Location name
            related_person_id: Optional related person ID
            ayanamsa: Ayanamsa to use (default: KP)

        Returns:
            HoraryQuestion object
        """
        # Use current datetime if not specified
        if asked_datetime is None:
            asked_datetime = datetime.now()

        # Use person's current location if not specified
        if location_lat is None:
            location_lat = person.current_lat or person.lat
        if location_lon is None:
            location_lon = person.current_lon or person.lon
        if location_tz is None:
            location_tz = person.current_timezone or person.timezone_birth
        if location_name is None:
            location_name = person.current_location_name or person.birth_place

        # Ensure datetime is timezone-aware
        if asked_datetime.tzinfo is None:
            tz = pytz.timezone(location_tz)
            asked_datetime = tz.localize(asked_datetime)

        logger.info(f"Generating horary for {person.full_name}, Q: '{question_text[:50]}...'")

        # Initialize engines
        eph = SwissEphemeris(ayanamsa=ayanamsa)
        kp_system = KPSystem()

        try:
            # 1. Calculate horary ascendant using number
            # KP horary uses the horary number to determine the lagna
            # Each number corresponds to a specific zodiacal position
            # 249 numbers divide the zodiac: 360° / 249 ≈ 1.446° per number
            horary_lagna_degrees = ((number - 1) * (360 / 249)) % 360

            # 2. Get house cusps based on horary lagna
            # We'll use the actual time for planet positions, but horary lagna for houses
            house_data = eph.get_houses(
                asked_datetime,
                location_tz,
                location_lat,
                location_lon,
                house_system='P'  # Placidus
            )

            # Override ascendant with horary number-based lagna
            house_data['ascendant']['longitude'] = horary_lagna_degrees
            house_data['ascendant']['sign'] = eph.get_sign(horary_lagna_degrees)
            house_data['ascendant']['sign_longitude'] = horary_lagna_degrees % 30
            house_data['ascendant']['nakshatra'] = eph.get_nakshatra(horary_lagna_degrees)
            house_data['ascendant']['nakshatra_lord'] = eph.get_nakshatra_lord(horary_lagna_degrees)

            # Recalculate cusps based on horary lagna
            # Each cusp is 30° apart in equal house system (simplified for KP)
            for i in range(1, 13):
                cusp_lon = (horary_lagna_degrees + (i - 1) * 30) % 360
                house_data['cusps'][i] = {
                    'longitude': cusp_lon,
                    'sign': eph.get_sign(cusp_lon),
                    'sign_longitude': cusp_lon % 30,
                    'nakshatra': eph.get_nakshatra(cusp_lon),
                    'nakshatra_lord': eph.get_nakshatra_lord(cusp_lon)
                }

            # 3. Get planetary positions at question time
            planets = eph.get_planetary_positions(
                asked_datetime,
                location_tz,
                location_lat,
                location_lon
            )

            # 4. Determine which house each planet is in
            planets_with_houses = self._assign_houses_to_planets(
                planets,
                horary_lagna_degrees
            )

            # 5. Get KP data for all cusps and planets
            kp_cusps = kp_system.get_kp_for_cusps(house_data)
            kp_planets = kp_system.get_kp_for_planets(planets)

            # 6. Get ruling planets
            moon_lon = planets['Moon']['longitude']
            ruling_planets = kp_system.get_ruling_planets(
                horary_lagna_degrees,
                horary_lagna_degrees,
                moon_lon
            )

            # 7. Build horary chart JSON
            horary_chart = {
                'number': number,
                'ascendant': house_data['ascendant'],
                'cusps': house_data['cusps'],
                'planets': planets_with_houses,
                'ruling_planets': ruling_planets,
                'kp_cusps': kp_cusps,
                'kp_planets': kp_planets
            }

            # 8. Create HoraryQuestion object
            horary = HoraryQuestion(
                number=number,
                question_text=question_text,
                asked_by_person_id=person.person_id,
                related_person_id=related_person_id,
                asked_datetime=asked_datetime,
                asked_date=asked_datetime.strftime('%Y-%m-%d'),
                asked_location_name=location_name,
                asked_location_lat=location_lat,
                asked_location_lon=location_lon,
                asked_location_tz=location_tz,
                horary_chart_json=json.dumps(horary_chart, indent=2),
                summary_text=self.text_formatter.format_horary_snapshot(
                    question_text,
                    number,
                    person.full_name,
                    asked_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                    location_name,
                    location_lat,
                    location_lon,
                    location_tz,
                    horary_chart,
                    {**kp_cusps, **kp_planets}
                )
            )

            logger.info(f"Successfully generated horary for {person.full_name}")
            return horary

        except Exception as e:
            logger.error(f"Error generating horary: {e}")
            raise
        finally:
            eph.close()

    def _assign_houses_to_planets(
        self,
        planets: Dict,
        ascendant_longitude: float
    ) -> Dict:
        """
        Assign house numbers to planets based on ascendant.

        Args:
            planets: Planetary positions
            ascendant_longitude: Ascendant longitude

        Returns:
            Planets with house assignments
        """
        planets_with_houses = {}

        for planet_name, planet_data in planets.items():
            planet_lon = planet_data['longitude']

            # Calculate house (1-12) - simplified equal house system
            diff = (planet_lon - ascendant_longitude) % 360
            house = int(diff / 30) + 1

            planets_with_houses[planet_name] = {
                **planet_data,
                'house': house
            }

        return planets_with_houses
