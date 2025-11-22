"""
KP System calculations

Implements Krishnamurti Paddhati (KP) system:
- Star Lord (Nakshatra Lord)
- Sub Lord
- Sub-Sub Lord
"""

from typing import Dict, Tuple


class KPSystem:
    """
    Krishnamurti Paddhati (KP) System calculator.

    KP System divides each nakshatra into 9 sub-divisions based on
    Vimshottari proportions.
    """

    # Nakshatra lords (27 nakshatras)
    NAKSHATRA_LORDS = [
        'Ketu', 'Venus', 'Sun', 'Moon',
        'Mars', 'Rahu', 'Jupiter', 'Saturn',
        'Mercury', 'Ketu', 'Venus', 'Sun',
        'Moon', 'Mars', 'Rahu', 'Jupiter',
        'Saturn', 'Mercury', 'Ketu', 'Venus',
        'Sun', 'Moon', 'Mars', 'Rahu',
        'Jupiter', 'Saturn', 'Mercury'
    ]

    # Nakshatra names
    NAKSHATRAS = [
        'Ashwini', 'Bharani', 'Krittika', 'Rohini',
        'Mrigashira', 'Ardra', 'Punarvasu', 'Pushya',
        'Ashlesha', 'Magha', 'Purva Phalguni', 'Uttara Phalguni',
        'Hasta', 'Chitra', 'Swati', 'Vishakha',
        'Anuradha', 'Jyeshtha', 'Mula', 'Purva Ashadha',
        'Uttara Ashadha', 'Shravana', 'Dhanishta', 'Shatabhisha',
        'Purva Bhadrapada', 'Uttara Bhadrapada', 'Revati'
    ]

    # Sub-division proportions (based on Vimshottari periods)
    # These are the relative proportions for each sub-lord
    SUB_PROPORTIONS = {
        'Ketu': 7,
        'Venus': 20,
        'Sun': 6,
        'Moon': 10,
        'Mars': 7,
        'Rahu': 18,
        'Jupiter': 16,
        'Saturn': 19,
        'Mercury': 17
    }

    # Sub sequence (order of sub-lords within a nakshatra)
    SUB_SEQUENCE = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']

    # Total of all proportions
    TOTAL_PROPORTION = 120

    def __init__(self):
        """Initialize KP System calculator."""
        self.nakshatra_span = 360 / 27  # 13°20' (13.333...)

    def get_nakshatra_index(self, longitude: float) -> int:
        """
        Get nakshatra index (0-26) from longitude.

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Nakshatra index
        """
        return int(longitude / self.nakshatra_span)

    def get_nakshatra(self, longitude: float) -> str:
        """
        Get nakshatra name from longitude.

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Nakshatra name
        """
        index = self.get_nakshatra_index(longitude)
        return self.NAKSHATRAS[index]

    def get_star_lord(self, longitude: float) -> str:
        """
        Get Star Lord (Nakshatra Lord) from longitude.

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Star Lord name
        """
        index = self.get_nakshatra_index(longitude)
        return self.NAKSHATRA_LORDS[index]

    def get_sub_lord(self, longitude: float) -> str:
        """
        Get Sub Lord from longitude.

        Each nakshatra is divided into 9 subs based on Vimshottari proportions.

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Sub Lord name
        """
        # Get nakshatra and position within it
        nakshatra_index = self.get_nakshatra_index(longitude)
        position_in_nakshatra = longitude % self.nakshatra_span

        # Starting sub-lord is the nakshatra lord itself
        star_lord = self.NAKSHATRA_LORDS[nakshatra_index]
        star_lord_index = self.SUB_SEQUENCE.index(star_lord)

        # Calculate cumulative proportions for each sub
        cumulative = 0
        for i in range(9):
            sub_index = (star_lord_index + i) % 9
            sub_lord = self.SUB_SEQUENCE[sub_index]
            sub_proportion = self.SUB_PROPORTIONS[sub_lord]

            # Convert proportion to degrees within this nakshatra
            sub_degrees = (sub_proportion / self.TOTAL_PROPORTION) * self.nakshatra_span

            cumulative += sub_degrees

            if position_in_nakshatra < cumulative:
                return sub_lord

        # Fallback (should not reach here)
        return star_lord

    def get_sub_sub_lord(self, longitude: float) -> str:
        """
        Get Sub-Sub Lord from longitude.

        Each sub is further divided into 9 sub-subs based on Vimshottari proportions.

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Sub-Sub Lord name
        """
        # Get nakshatra and position within it
        nakshatra_index = self.get_nakshatra_index(longitude)
        position_in_nakshatra = longitude % self.nakshatra_span

        # Get the star lord
        star_lord = self.NAKSHATRA_LORDS[nakshatra_index]
        star_lord_index = self.SUB_SEQUENCE.index(star_lord)

        # First, find which sub we're in
        cumulative_sub = 0
        current_sub_lord = None
        sub_start_degrees = 0

        for i in range(9):
            sub_index = (star_lord_index + i) % 9
            sub_lord = self.SUB_SEQUENCE[sub_index]
            sub_proportion = self.SUB_PROPORTIONS[sub_lord]
            sub_degrees = (sub_proportion / self.TOTAL_PROPORTION) * self.nakshatra_span

            if position_in_nakshatra < cumulative_sub + sub_degrees:
                current_sub_lord = sub_lord
                sub_start_degrees = cumulative_sub
                break

            cumulative_sub += sub_degrees

        if not current_sub_lord:
            return star_lord

        # Now divide this sub into 9 sub-subs
        position_in_sub = position_in_nakshatra - sub_start_degrees
        sub_lord_index = self.SUB_SEQUENCE.index(current_sub_lord)
        sub_total_degrees = (self.SUB_PROPORTIONS[current_sub_lord] / self.TOTAL_PROPORTION) * self.nakshatra_span

        cumulative_subsub = 0
        for i in range(9):
            subsub_index = (sub_lord_index + i) % 9
            subsub_lord = self.SUB_SEQUENCE[subsub_index]
            subsub_proportion = self.SUB_PROPORTIONS[subsub_lord]

            # Convert proportion to degrees within this sub
            subsub_degrees = (subsub_proportion / self.TOTAL_PROPORTION) * sub_total_degrees

            cumulative_subsub += subsub_degrees

            if position_in_sub < cumulative_subsub:
                return subsub_lord

        # Fallback
        return current_sub_lord

    def get_kp_details(self, longitude: float) -> Dict:
        """
        Get complete KP details for a given longitude.

        Args:
            longitude: Ecliptic longitude (0-360)

        Returns:
            Dictionary with nakshatra, star lord, sub lord, sub-sub lord
        """
        return {
            'nakshatra': self.get_nakshatra(longitude),
            'star_lord': self.get_star_lord(longitude),
            'sub_lord': self.get_sub_lord(longitude),
            'sub_sub_lord': self.get_sub_sub_lord(longitude)
        }

    def get_kp_for_planets(self, planetary_positions: Dict) -> Dict:
        """
        Get KP details for all planets.

        Args:
            planetary_positions: Dictionary of planet positions from SwissEphemeris

        Returns:
            Dictionary with KP details for each planet
        """
        kp_data = {}

        for planet_name, planet_data in planetary_positions.items():
            longitude = planet_data['longitude']
            kp_data[planet_name] = self.get_kp_details(longitude)
            kp_data[planet_name]['longitude'] = longitude
            kp_data[planet_name]['sign'] = planet_data['sign']
            kp_data[planet_name]['sign_longitude'] = planet_data['sign_longitude']

        return kp_data

    def get_kp_for_cusps(self, house_data: Dict) -> Dict:
        """
        Get KP details for all house cusps.

        Args:
            house_data: House data from SwissEphemeris

        Returns:
            Dictionary with KP details for each cusp
        """
        kp_cusps = {}

        for cusp_num, cusp_data in house_data['cusps'].items():
            longitude = cusp_data['longitude']
            kp_cusps[cusp_num] = self.get_kp_details(longitude)
            kp_cusps[cusp_num]['longitude'] = longitude
            kp_cusps[cusp_num]['sign'] = cusp_data['sign']
            kp_cusps[cusp_num]['sign_longitude'] = cusp_data['sign_longitude']

        # Also add ascendant
        asc_lon = house_data['ascendant']['longitude']
        kp_cusps['ascendant'] = self.get_kp_details(asc_lon)
        kp_cusps['ascendant']['longitude'] = asc_lon
        kp_cusps['ascendant']['sign'] = house_data['ascendant']['sign']
        kp_cusps['ascendant']['sign_longitude'] = house_data['ascendant']['sign_longitude']

        return kp_cusps

    def get_ruling_planets(
        self,
        dt_longitude: float,
        ascendant_longitude: float,
        moon_longitude: float
    ) -> Dict:
        """
        Get ruling planets at a given moment (for horary).

        Ruling planets are determined by:
        - Ascendant's SL, SB, SS
        - Moon's SL, SB, SS
        - Day lord (weekday ruler)

        Args:
            dt_longitude: Longitude for the moment (can use Sun or use datetime)
            ascendant_longitude: Ascendant longitude
            moon_longitude: Moon longitude

        Returns:
            Dictionary with ruling planets
        """
        asc_kp = self.get_kp_details(ascendant_longitude)
        moon_kp = self.get_kp_details(moon_longitude)

        return {
            'ascendant': asc_kp,
            'moon': moon_kp,
            'ruling_planets': list(set([
                asc_kp['star_lord'],
                asc_kp['sub_lord'],
                moon_kp['star_lord'],
                moon_kp['sub_lord']
            ]))
        }
