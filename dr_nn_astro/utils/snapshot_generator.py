"""
Snapshot Generator - Creates daily astrological snapshots

Combines data from all engines to generate comprehensive snapshots.
"""

from datetime import datetime
import pytz
import json
from typing import Dict, Optional
import logging

from ..engines import SwissEphemeris, VimshottariEngine, KPSystem, PanchangAPI
from ..models import Person, DailySnapshot
from .text_formatter import TextFormatter

logger = logging.getLogger(__name__)


class SnapshotGenerator:
    """
    Generates daily astrological snapshots for persons.

    Combines:
    - Vimshottari Dasha (A/B/C/D)
    - Planetary transits
    - Panchang data
    - KP details (optional)
    """

    def __init__(
        self,
        panchang_api_key: Optional[str] = None,
        panchang_provider: str = 'vedic_rishi'
    ):
        """
        Initialize snapshot generator.

        Args:
            panchang_api_key: API key for Panchang service
            panchang_provider: Panchang API provider name
        """
        self.panchang_api = PanchangAPI(
            provider=panchang_provider,
            api_key=panchang_api_key
        )
        self.text_formatter = TextFormatter()

    def generate_snapshot(
        self,
        person: Person,
        snapshot_date: Optional[datetime] = None,
        location_lat: Optional[float] = None,
        location_lon: Optional[float] = None,
        location_tz: Optional[str] = None,
        location_name: Optional[str] = None
    ) -> DailySnapshot:
        """
        Generate a complete astrological snapshot for a person.

        Args:
            person: Person object
            snapshot_date: Date for snapshot (default: today)
            location_lat: Location latitude (default: person's current location)
            location_lon: Location longitude
            location_tz: Location timezone
            location_name: Location name

        Returns:
            DailySnapshot object
        """
        # Use current date if not specified
        if snapshot_date is None:
            snapshot_date = datetime.now()

        # Use person's current location if not specified
        if location_lat is None:
            location_lat = person.current_lat or person.lat
        if location_lon is None:
            location_lon = person.current_lon or person.lon
        if location_tz is None:
            location_tz = person.current_timezone or person.timezone_birth
        if location_name is None:
            location_name = person.current_location_name or person.birth_place

        # Ensure snapshot_date is timezone-aware
        if snapshot_date.tzinfo is None:
            tz = pytz.timezone(location_tz)
            snapshot_date = tz.localize(snapshot_date)

        logger.info(f"Generating snapshot for {person.full_name} on {snapshot_date.date()}")

        # Initialize engines
        eph = SwissEphemeris(ayanamsa=person.ayanamsa)
        vim_engine = VimshottariEngine()
        kp_system = KPSystem() if person.use_kp else None

        try:
            # 1. Calculate birth chart to get Moon position
            birth_dt = self._parse_birth_datetime(person)
            birth_planets = eph.get_planetary_positions(
                birth_dt,
                person.timezone_birth,
                person.lat,
                person.lon
            )
            moon_lon_birth = birth_planets['Moon']['longitude']

            # 2. Calculate Vimshottari Dasha
            vimshottari_data = vim_engine.get_current_dasha(
                birth_dt,
                moon_lon_birth,
                snapshot_date
            )

            # 3. Calculate current transits
            transit_planets = eph.get_planetary_positions(
                snapshot_date,
                location_tz,
                location_lat,
                location_lon
            )

            # 4. Get Panchang
            panchang_data = self.panchang_api.get_panchang(
                snapshot_date.strftime('%Y-%m-%d'),
                location_lat,
                location_lon,
                location_tz
            )

            # 5. Optional: KP data for transits
            kp_transit_data = None
            if person.use_kp and kp_system:
                kp_transit_data = kp_system.get_kp_for_planets(transit_planets)

            # 6. Create DailySnapshot object
            snapshot = DailySnapshot(
                person_id=person.person_id,
                date=snapshot_date.strftime('%Y-%m-%d'),
                location_name=location_name,
                location_lat=location_lat,
                location_lon=location_lon,
                location_tz=location_tz,
                vimshottari_json=json.dumps(vimshottari_data, indent=2),
                transits_json=json.dumps(self._format_transits(transit_planets), indent=2),
                panchanga_json=json.dumps(panchang_data, indent=2),
                summary_text=self.text_formatter.format_daily_snapshot(
                    person.full_name,
                    snapshot_date.strftime('%Y-%m-%d'),
                    location_name,
                    location_lat,
                    location_lon,
                    location_tz,
                    vimshottari_data,
                    transit_planets,
                    panchang_data,
                    kp_transit_data
                )
            )

            logger.info(f"Successfully generated snapshot for {person.full_name}")
            return snapshot

        except Exception as e:
            logger.error(f"Error generating snapshot for {person.full_name}: {e}")
            raise
        finally:
            eph.close()

    def _parse_birth_datetime(self, person: Person) -> datetime:
        """
        Parse person's birth datetime.

        Args:
            person: Person object

        Returns:
            datetime object with timezone
        """
        # Combine date and time
        dt_str = f"{person.dob} {person.tob}"
        dt = datetime.strptime(dt_str, '%Y-%m-%d %H:%M:%S')

        # Add timezone
        tz = pytz.timezone(person.timezone_birth)
        dt = tz.localize(dt)

        return dt

    def _format_transits(self, planets: Dict) -> Dict:
        """
        Format planetary transits for JSON storage.

        Args:
            planets: Planetary positions from SwissEphemeris

        Returns:
            Formatted transit data
        """
        transits = {}

        for planet_name, planet_data in planets.items():
            transits[planet_name] = {
                'sign': planet_data['sign'],
                'longitude': round(planet_data['longitude'], 4),
                'sign_longitude': round(planet_data['sign_longitude'], 4),
                'nakshatra': planet_data['nakshatra'],
                'nakshatra_lord': planet_data['nakshatra_lord']
            }

        return transits
