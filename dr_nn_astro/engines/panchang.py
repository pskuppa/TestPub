"""
Panchang API integration

Integrates with external Panchang APIs to fetch:
- Tithi
- Nakshatra
- Yoga
- Karana
- Sunrise/Sunset
"""

import requests
from datetime import datetime
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class PanchangAPI:
    """
    Panchang API client.

    Supports multiple providers:
    - Vedic Rishi API
    - Astrology API
    - Divine API
    - Or fallback to basic calculation
    """

    def __init__(
        self,
        provider: str = 'vedic_rishi',
        api_key: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        """
        Initialize Panchang API client.

        Args:
            provider: API provider name
            api_key: API key for authentication
            base_url: Base URL for API
        """
        self.provider = provider.lower()
        self.api_key = api_key
        self.base_url = base_url

        # Default URLs for different providers
        if not self.base_url:
            if self.provider == 'vedic_rishi':
                self.base_url = 'https://api.vedicrishi.com/v1'
            elif self.provider == 'astrology_api':
                self.base_url = 'https://api.astrology.com/v1'
            elif self.provider == 'divine_api':
                self.base_url = 'https://api.divineapi.com/v1'

    def get_panchang(
        self,
        date: str,
        lat: float,
        lon: float,
        timezone_str: str
    ) -> Dict:
        """
        Get Panchang data for a specific date and location.

        Args:
            date: Date in YYYY-MM-DD format
            lat: Latitude
            lon: Longitude
            timezone_str: Timezone string

        Returns:
            Dictionary with Panchang data
        """
        try:
            if self.provider == 'vedic_rishi' and self.api_key:
                return self._fetch_vedic_rishi(date, lat, lon, timezone_str)
            elif self.provider == 'astrology_api' and self.api_key:
                return self._fetch_astrology_api(date, lat, lon, timezone_str)
            elif self.provider == 'divine_api' and self.api_key:
                return self._fetch_divine_api(date, lat, lon, timezone_str)
            else:
                # Fallback to basic calculation
                logger.warning("No valid API configured. Using fallback basic panchang.")
                return self._calculate_basic_panchang(date, lat, lon, timezone_str)

        except Exception as e:
            logger.error(f"Error fetching panchang: {e}")
            return self._calculate_basic_panchang(date, lat, lon, timezone_str)

    def _fetch_vedic_rishi(
        self,
        date: str,
        lat: float,
        lon: float,
        timezone_str: str
    ) -> Dict:
        """
        Fetch from Vedic Rishi API.

        Note: This is a placeholder. Actual API integration depends on
        the specific API's documentation.
        """
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

        params = {
            'date': date,
            'lat': lat,
            'lon': lon,
            'tz': timezone_str
        }

        # Placeholder - adjust based on actual API
        # response = requests.get(
        #     f'{self.base_url}/panchang',
        #     headers=headers,
        #     params=params,
        #     timeout=10
        # )
        # return response.json()

        logger.info(f"Would call Vedic Rishi API with params: {params}")
        return self._calculate_basic_panchang(date, lat, lon, timezone_str)

    def _fetch_astrology_api(
        self,
        date: str,
        lat: float,
        lon: float,
        timezone_str: str
    ) -> Dict:
        """
        Fetch from Astrology API.

        Note: This is a placeholder implementation.
        """
        # Similar implementation as above
        logger.info(f"Would call Astrology API for {date}")
        return self._calculate_basic_panchang(date, lat, lon, timezone_str)

    def _fetch_divine_api(
        self,
        date: str,
        lat: float,
        lon: float,
        timezone_str: str
    ) -> Dict:
        """
        Fetch from Divine API.

        Note: This is a placeholder implementation.
        """
        logger.info(f"Would call Divine API for {date}")
        return self._calculate_basic_panchang(date, lat, lon, timezone_str)

    def _calculate_basic_panchang(
        self,
        date: str,
        lat: float,
        lon: float,
        timezone_str: str
    ) -> Dict:
        """
        Calculate basic Panchang using astronomical calculations.

        This is a simplified fallback when no API is available.
        For production, use a proper Panchang API.
        """
        import swisseph as swe
        import pytz

        # Parse date
        dt = datetime.strptime(date, '%Y-%m-%d')
        tz = pytz.timezone(timezone_str)
        dt = tz.localize(dt.replace(hour=6, minute=0))  # Approximate sunrise time

        # Convert to UTC and then to JD
        dt_utc = dt.astimezone(pytz.UTC)
        jd = swe.julday(
            dt_utc.year,
            dt_utc.month,
            dt_utc.day,
            dt_utc.hour + dt_utc.minute / 60.0
        )

        # Get Moon position for tithi and nakshatra
        moon = swe.calc_ut(jd, swe.MOON, swe.FLG_SIDEREAL)
        moon_lon = moon[0][0]

        sun = swe.calc_ut(jd, swe.SUN, swe.FLG_SIDEREAL)
        sun_lon = sun[0][0]

        # Calculate Tithi (1-30)
        # Tithi is based on the elongation between Sun and Moon
        elongation = (moon_lon - sun_lon) % 360
        tithi_num = int(elongation / 12) + 1

        # Tithi names
        tithi_names = [
            'Pratipada', 'Dwitiya', 'Tritiya', 'Chaturthi', 'Panchami',
            'Shashthi', 'Saptami', 'Ashtami', 'Navami', 'Dashami',
            'Ekadashi', 'Dwadashi', 'Trayodashi', 'Chaturdashi', 'Purnima',
            'Pratipada', 'Dwitiya', 'Tritiya', 'Chaturthi', 'Panchami',
            'Shashthi', 'Saptami', 'Ashtami', 'Navami', 'Dashami',
            'Ekadashi', 'Dwadashi', 'Trayodashi', 'Chaturdashi', 'Amavasya'
        ]

        paksha = 'Shukla' if tithi_num <= 15 else 'Krishna'
        tithi_name = tithi_names[tithi_num - 1]

        # Nakshatra (1-27)
        nakshatra_num = int(moon_lon / (360 / 27)) + 1
        nakshatras = [
            'Ashwini', 'Bharani', 'Krittika', 'Rohini',
            'Mrigashira', 'Ardra', 'Punarvasu', 'Pushya',
            'Ashlesha', 'Magha', 'Purva Phalguni', 'Uttara Phalguni',
            'Hasta', 'Chitra', 'Swati', 'Vishakha',
            'Anuradha', 'Jyeshtha', 'Mula', 'Purva Ashadha',
            'Uttara Ashadha', 'Shravana', 'Dhanishta', 'Shatabhisha',
            'Purva Bhadrapada', 'Uttara Bhadrapada', 'Revati'
        ]
        nakshatra_name = nakshatras[nakshatra_num - 1]

        # Yoga (simplified - there are 27 yogas)
        yoga_sum = (moon_lon + sun_lon) % 360
        yoga_num = int(yoga_sum / (360 / 27)) + 1
        yogas = [
            'Vishkambha', 'Priti', 'Ayushman', 'Saubhagya',
            'Shobhana', 'Atiganda', 'Sukarman', 'Dhriti',
            'Shula', 'Ganda', 'Vriddhi', 'Dhruva',
            'Vyaghata', 'Harshana', 'Vajra', 'Siddhi',
            'Vyatipata', 'Variyan', 'Parigha', 'Shiva',
            'Siddha', 'Sadhya', 'Shubha', 'Shukla',
            'Brahma', 'Indra', 'Vaidhriti'
        ]
        yoga_name = yogas[yoga_num - 1]

        # Karana (simplified - there are 11 karanas, 7 movable)
        karana_num = int(elongation / 6) + 1
        karanas = [
            'Bava', 'Balava', 'Kaulava', 'Taitila',
            'Garija', 'Vanija', 'Vishti', 'Bava',
            'Balava', 'Kaulava', 'Taitila', 'Garija'
        ]
        karana_name = karanas[min(karana_num - 1, len(karanas) - 1)]

        # Weekday
        weekday = dt.strftime('%A')

        # Approximate sunrise/sunset (simplified)
        # For accurate times, use a proper library like ephem or PyEphem
        sunrise_approx = "06:00"
        sunset_approx = "18:00"

        return {
            'date': date,
            'weekday': weekday,
            'tithi': {
                'number': tithi_num,
                'name': tithi_name,
                'paksha': paksha
            },
            'nakshatra': {
                'number': nakshatra_num,
                'name': nakshatra_name
            },
            'yoga': {
                'number': yoga_num,
                'name': yoga_name
            },
            'karana': {
                'name': karana_name
            },
            'sunrise': sunrise_approx,
            'sunset': sunset_approx,
            'location': {
                'lat': lat,
                'lon': lon,
                'timezone': timezone_str
            }
        }
