"""
Swiss Ephemeris integration for planetary calculations

This module provides a wrapper around pyswisseph for:
- Planetary positions (sidereal zodiac)
- House cusps calculation
- Nakshatra calculations
- Ayanamsa support (Lahiri, KP)
"""

import swisseph as swe
from datetime import datetime
import pytz
from typing import Dict, List, Tuple, Optional


class SwissEphemeris:
    """
    Swiss Ephemeris wrapper for Vedic/KP astrology calculations.
    """

    # Planet constants
    PLANETS = {
        'Sun': swe.SUN,
        'Moon': swe.MOON,
        'Mars': swe.MARS,
        'Mercury': swe.MERCURY,
        'Jupiter': swe.JUPITER,
        'Venus': swe.VENUS,
        'Saturn': swe.SATURN,
        'Rahu': swe.MEAN_NODE,  # Mean Rahu (North Node)
        'Ketu': -1  # Will be calculated as opposite of Rahu
    }

    # Zodiac signs
    SIGNS = [
        'Aries', 'Taurus', 'Gemini', 'Cancer',
        'Leo', 'Virgo', 'Libra', 'Scorpio',
        'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
    ]

    # Nakshatras (27 lunar mansions)
    NAKSHATRAS = [
        'Ashwini', 'Bharani', 'Krittika', 'Rohini',
        'Mrigashira', 'Ardra', 'Punarvasu', 'Pushya',
        'Ashlesha', 'Magha', 'Purva Phalguni', 'Uttara Phalguni',
        'Hasta', 'Chitra', 'Swati', 'Vishakha',
        'Anuradha', 'Jyeshtha', 'Mula', 'Purva Ashadha',
        'Uttara Ashadha', 'Shravana', 'Dhanishta', 'Shatabhisha',
        'Purva Bhadrapada', 'Uttara Bhadrapada', 'Revati'
    ]

    # Nakshatra lords (ruling planets)
    NAKSHATRA_LORDS = [
        'Ketu', 'Venus', 'Sun', 'Moon',
        'Mars', 'Rahu', 'Jupiter', 'Saturn',
        'Mercury', 'Ketu', 'Venus', 'Sun',
        'Moon', 'Mars', 'Rahu', 'Jupiter',
        'Saturn', 'Mercury', 'Ketu', 'Venus',
        'Sun', 'Moon', 'Mars', 'Rahu',
        'Jupiter', 'Saturn', 'Mercury'
    ]

    # Ayanamsa types
    AYANAMSA_TYPES = {
        'LAHIRI': swe.SIDM_LAHIRI,
        'KP': swe.SIDM_KRISHNAMURTI,
        'RAMAN': swe.SIDM_RAMAN
    }

    def __init__(self, ayanamsa: str = 'LAHIRI'):
        """
        Initialize Swiss Ephemeris with specified ayanamsa.

        Args:
            ayanamsa: Ayanamsa type ('LAHIRI', 'KP', 'RAMAN')
        """
        self.ayanamsa = ayanamsa
        ayanamsa_id = self.AYANAMSA_TYPES.get(ayanamsa.upper(), swe.SIDM_LAHIRI)
        swe.set_sid_mode(ayanamsa_id)

    @staticmethod
    def datetime_to_jd(dt: datetime, timezone_str: str) -> float:
        """
        Convert datetime to Julian Day (JD) in UTC.

        Args:
            dt: datetime object
            timezone_str: Timezone string (e.g., 'Asia/Kolkata')

        Returns:
            Julian Day number
        """
        if dt.tzinfo is None:
            # If naive datetime, assume it's in the specified timezone
            tz = pytz.timezone(timezone_str)
            dt = tz.localize(dt)

        # Convert to UTC
        dt_utc = dt.astimezone(pytz.UTC)

        # Calculate Julian Day
        jd = swe.julday(
            dt_utc.year,
            dt_utc.month,
            dt_utc.day,
            dt_utc.hour + dt_utc.minute / 60.0 + dt_utc.second / 3600.0
        )

        return jd

    def get_planetary_positions(
        self,
        dt: datetime,
        timezone_str: str,
        lat: float,
        lon: float
    ) -> Dict[str, Dict]:
        """
        Get sidereal positions of all planets.

        Args:
            dt: datetime object
            timezone_str: Timezone string
            lat: Latitude
            lon: Longitude

        Returns:
            Dictionary with planet positions
        """
        jd = self.datetime_to_jd(dt, timezone_str)
        positions = {}

        for planet_name, planet_id in self.PLANETS.items():
            if planet_name == 'Ketu':
                # Ketu is 180° opposite to Rahu
                rahu_pos = positions.get('Rahu', {}).get('longitude', 0)
                ketu_lon = (rahu_pos + 180) % 360
                ketu_lat = 0  # Ketu has same latitude as Rahu but opposite

                positions['Ketu'] = {
                    'longitude': ketu_lon,
                    'latitude': ketu_lat,
                    'sign': self.get_sign(ketu_lon),
                    'sign_longitude': ketu_lon % 30,
                    'nakshatra': self.get_nakshatra(ketu_lon),
                    'nakshatra_lord': self.get_nakshatra_lord(ketu_lon)
                }
            else:
                # Calculate planet position
                result = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL)
                longitude = result[0][0]  # Sidereal longitude
                latitude = result[0][1]

                positions[planet_name] = {
                    'longitude': longitude,
                    'latitude': latitude,
                    'sign': self.get_sign(longitude),
                    'sign_longitude': longitude % 30,
                    'nakshatra': self.get_nakshatra(longitude),
                    'nakshatra_lord': self.get_nakshatra_lord(longitude)
                }

        return positions

    def get_houses(
        self,
        dt: datetime,
        timezone_str: str,
        lat: float,
        lon: float,
        house_system: str = 'P'  # Placidus
    ) -> Dict:
        """
        Calculate house cusps using specified house system.

        Args:
            dt: datetime object
            timezone_str: Timezone string
            lat: Latitude
            lon: Longitude
            house_system: House system ('P' = Placidus, 'K' = Koch, etc.)

        Returns:
            Dictionary with house cusps and ascendant
        """
        jd = self.datetime_to_jd(dt, timezone_str)

        # Calculate houses
        houses_result = swe.houses(jd, lat, lon, house_system.encode())
        cusps = houses_result[0]  # House cusps (1-12)
        ascmc = houses_result[1]  # Ascendant, MC, etc.

        house_data = {
            'ascendant': {
                'longitude': ascmc[0],
                'sign': self.get_sign(ascmc[0]),
                'sign_longitude': ascmc[0] % 30,
                'nakshatra': self.get_nakshatra(ascmc[0]),
                'nakshatra_lord': self.get_nakshatra_lord(ascmc[0])
            },
            'mc': {
                'longitude': ascmc[1],
                'sign': self.get_sign(ascmc[1]),
                'sign_longitude': ascmc[1] % 30
            },
            'cusps': {}
        }

        # Store each cusp (1-12)
        for i in range(1, 13):
            cusp_lon = cusps[i]
            house_data['cusps'][i] = {
                'longitude': cusp_lon,
                'sign': self.get_sign(cusp_lon),
                'sign_longitude': cusp_lon % 30,
                'nakshatra': self.get_nakshatra(cusp_lon),
                'nakshatra_lord': self.get_nakshatra_lord(cusp_lon)
            }

        return house_data

    def get_sign(self, longitude: float) -> str:
        """
        Get zodiac sign from longitude.

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Sign name
        """
        sign_index = int(longitude / 30)
        return self.SIGNS[sign_index]

    def get_nakshatra(self, longitude: float) -> str:
        """
        Get nakshatra from longitude.

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Nakshatra name
        """
        # Each nakshatra spans 13°20' (13.333...)
        nakshatra_index = int(longitude / (360 / 27))
        return self.NAKSHATRAS[nakshatra_index]

    def get_nakshatra_lord(self, longitude: float) -> str:
        """
        Get nakshatra lord (ruling planet).

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Lord name
        """
        nakshatra_index = int(longitude / (360 / 27))
        return self.NAKSHATRA_LORDS[nakshatra_index]

    def get_nakshatra_pada(self, longitude: float) -> int:
        """
        Get nakshatra pada (1-4).

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Pada number (1-4)
        """
        # Each nakshatra is divided into 4 padas
        nakshatra_span = 360 / 27  # 13.333...
        position_in_nakshatra = longitude % nakshatra_span
        pada = int(position_in_nakshatra / (nakshatra_span / 4)) + 1
        return pada

    def get_ayanamsa(self, dt: datetime, timezone_str: str) -> float:
        """
        Get ayanamsa value for given date.

        Args:
            dt: datetime object
            timezone_str: Timezone string

        Returns:
            Ayanamsa value in degrees
        """
        jd = self.datetime_to_jd(dt, timezone_str)
        return swe.get_ayanamsa_ut(jd)

    def close(self):
        """Close Swiss Ephemeris (cleanup)."""
        swe.close()
