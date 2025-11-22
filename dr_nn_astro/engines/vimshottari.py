"""
Vimshottari Dasha calculation engine

Calculates Vimshottari Dasha periods up to Sookshma (Mahadasha > Antardasha > Pratyantardasha > Sookshma)
"""

from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import pytz


class VimshottariEngine:
    """
    Vimshottari Dasha calculation engine.

    The Vimshottari Dasha system is a 120-year cycle divided among 9 planets.
    """

    # Vimshottari periods in years for each planet (Mahadasha)
    MAHADASHA_YEARS = {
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

    # Dasha sequence (order matters!)
    DASHA_SEQUENCE = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']

    # Total cycle = 120 years
    TOTAL_CYCLE_YEARS = 120

    def __init__(self):
        """Initialize Vimshottari Engine."""
        pass

    def get_birth_nakshatra_lord(self, moon_longitude: float) -> str:
        """
        Get the nakshatra lord at birth based on Moon's position.

        Args:
            moon_longitude: Moon's sidereal longitude at birth

        Returns:
            Name of the nakshatra lord
        """
        # 27 nakshatras, each spanning 13°20' (13.333...)
        nakshatra_index = int(moon_longitude / (360 / 27))

        # Nakshatra lords cycle through 9 planets (3 complete cycles for 27 nakshatras)
        nakshatra_lords = [
            'Ketu', 'Venus', 'Sun', 'Moon',
            'Mars', 'Rahu', 'Jupiter', 'Saturn',
            'Mercury', 'Ketu', 'Venus', 'Sun',
            'Moon', 'Mars', 'Rahu', 'Jupiter',
            'Saturn', 'Mercury', 'Ketu', 'Venus',
            'Sun', 'Moon', 'Mars', 'Rahu',
            'Jupiter', 'Saturn', 'Mercury'
        ]

        return nakshatra_lords[nakshatra_index]

    def calculate_balance_at_birth(self, moon_longitude: float) -> Tuple[str, float]:
        """
        Calculate the balance of Mahadasha at birth.

        Args:
            moon_longitude: Moon's sidereal longitude at birth

        Returns:
            Tuple of (starting_mahadasha_lord, balance_in_years)
        """
        # Get nakshatra lord
        lord = self.get_birth_nakshatra_lord(moon_longitude)

        # Calculate position within nakshatra
        nakshatra_span = 360 / 27  # 13.333... degrees
        position_in_nakshatra = moon_longitude % nakshatra_span

        # Proportion completed in this nakshatra
        proportion_completed = position_in_nakshatra / nakshatra_span

        # Total years for this lord's Mahadasha
        total_years = self.MAHADASHA_YEARS[lord]

        # Years already elapsed
        elapsed_years = proportion_completed * total_years

        # Balance remaining
        balance_years = total_years - elapsed_years

        return lord, balance_years

    def calculate_mahadasha_periods(
        self,
        birth_datetime: datetime,
        moon_longitude: float
    ) -> List[Dict]:
        """
        Calculate all Mahadasha periods from birth.

        Args:
            birth_datetime: Birth datetime
            moon_longitude: Moon's longitude at birth

        Returns:
            List of Mahadasha periods with start/end dates
        """
        lord, balance = self.calculate_balance_at_birth(moon_longitude)

        mahadashas = []
        current_date = birth_datetime

        # Find the starting lord's index in the sequence
        lord_index = self.DASHA_SEQUENCE.index(lord)

        # First Mahadasha (partial - balance only)
        end_date = current_date + timedelta(days=balance * 365.25)
        mahadashas.append({
            'lord': lord,
            'from': current_date.strftime('%Y-%m-%d'),
            'to': end_date.strftime('%Y-%m-%d'),
            'years': round(balance, 4)
        })
        current_date = end_date

        # Remaining Mahadashas (full periods)
        # We'll calculate enough to cover ~150 years (beyond the 120-year cycle for safety)
        for _ in range(15):  # More than enough for multiple cycles
            lord_index = (lord_index + 1) % 9
            lord = self.DASHA_SEQUENCE[lord_index]
            years = self.MAHADASHA_YEARS[lord]

            end_date = current_date + timedelta(days=years * 365.25)
            mahadashas.append({
                'lord': lord,
                'from': current_date.strftime('%Y-%m-%d'),
                'to': end_date.strftime('%Y-%m-%d'),
                'years': years
            })
            current_date = end_date

        return mahadashas

    def calculate_antardasha_periods(
        self,
        mahadasha_lord: str,
        mahadasha_start: datetime,
        mahadasha_end: datetime
    ) -> List[Dict]:
        """
        Calculate Antardasha periods within a Mahadasha.

        Args:
            mahadasha_lord: Lord of the Mahadasha
            mahadasha_start: Start date of Mahadasha
            mahadasha_end: End date of Mahadasha

        Returns:
            List of Antardasha periods
        """
        antardashas = []
        total_mahadasha_days = (mahadasha_end - mahadasha_start).days

        # Start from the Mahadasha lord itself
        lord_index = self.DASHA_SEQUENCE.index(mahadasha_lord)

        current_date = mahadasha_start

        for i in range(9):  # 9 Antardashas in each Mahadasha
            antara_lord = self.DASHA_SEQUENCE[(lord_index + i) % 9]

            # Proportion: (Antardasha years / Total cycle) * Mahadasha days
            antara_years = self.MAHADASHA_YEARS[antara_lord]
            antara_proportion = antara_years / self.TOTAL_CYCLE_YEARS
            antara_days = total_mahadasha_days * antara_proportion

            end_date = current_date + timedelta(days=antara_days)

            # Don't exceed Mahadasha end
            if end_date > mahadasha_end:
                end_date = mahadasha_end

            antardashas.append({
                'lord': antara_lord,
                'from': current_date.strftime('%Y-%m-%d'),
                'to': end_date.strftime('%Y-%m-%d'),
                'years': round(antara_days / 365.25, 4)
            })

            current_date = end_date

            if current_date >= mahadasha_end:
                break

        return antardashas

    def calculate_pratyantardasha_periods(
        self,
        mahadasha_lord: str,
        antardasha_lord: str,
        antardasha_start: datetime,
        antardasha_end: datetime
    ) -> List[Dict]:
        """
        Calculate Pratyantardasha periods within an Antardasha.

        Args:
            mahadasha_lord: Lord of the Mahadasha
            antardasha_lord: Lord of the Antardasha
            antardasha_start: Start date of Antardasha
            antardasha_end: End date of Antardasha

        Returns:
            List of Pratyantardasha periods
        """
        pratyantar = []
        total_antardasha_days = (antardasha_end - antardasha_start).days

        # Start from the Antardasha lord
        lord_index = self.DASHA_SEQUENCE.index(antardasha_lord)

        current_date = antardasha_start

        for i in range(9):
            pratya_lord = self.DASHA_SEQUENCE[(lord_index + i) % 9]

            pratya_years = self.MAHADASHA_YEARS[pratya_lord]
            pratya_proportion = pratya_years / self.TOTAL_CYCLE_YEARS
            pratya_days = total_antardasha_days * pratya_proportion

            end_date = current_date + timedelta(days=pratya_days)

            if end_date > antardasha_end:
                end_date = antardasha_end

            pratyantar.append({
                'lord': pratya_lord,
                'from': current_date.strftime('%Y-%m-%d'),
                'to': end_date.strftime('%Y-%m-%d'),
                'years': round(pratya_days / 365.25, 4)
            })

            current_date = end_date

            if current_date >= antardasha_end:
                break

        return pratyantar

    def calculate_sookshma_periods(
        self,
        pratyantardasha_lord: str,
        pratyantardasha_start: datetime,
        pratyantardasha_end: datetime
    ) -> List[Dict]:
        """
        Calculate Sookshma periods within a Pratyantardasha.

        Args:
            pratyantardasha_lord: Lord of the Pratyantardasha
            pratyantardasha_start: Start date of Pratyantardasha
            pratyantardasha_end: End date of Pratyantardasha

        Returns:
            List of Sookshma periods
        """
        sookshma = []
        total_pratya_days = (pratyantardasha_end - pratyantardasha_start).days

        lord_index = self.DASHA_SEQUENCE.index(pratyantardasha_lord)

        current_date = pratyantardasha_start

        for i in range(9):
            sook_lord = self.DASHA_SEQUENCE[(lord_index + i) % 9]

            sook_years = self.MAHADASHA_YEARS[sook_lord]
            sook_proportion = sook_years / self.TOTAL_CYCLE_YEARS
            sook_days = total_pratya_days * sook_proportion

            end_date = current_date + timedelta(days=sook_days)

            if end_date > pratyantardasha_end:
                end_date = pratyantardasha_end

            sookshma.append({
                'lord': sook_lord,
                'from': current_date.strftime('%Y-%m-%d'),
                'to': end_date.strftime('%Y-%m-%d'),
                'years': round(sook_days / 365.25, 6)
            })

            current_date = end_date

            if current_date >= pratyantardasha_end:
                break

        return sookshma

    def get_current_dasha(
        self,
        birth_datetime: datetime,
        moon_longitude: float,
        current_datetime: datetime
    ) -> Dict:
        """
        Get the current Vimshottari Dasha (A/B/C/D) for a given datetime.

        Args:
            birth_datetime: Birth datetime
            moon_longitude: Moon's longitude at birth
            current_datetime: Current datetime to check

        Returns:
            Dictionary with current Mahadasha, Antardasha, Pratyantardasha, Sookshma
        """
        # Calculate all Mahadashas
        mahadashas = self.calculate_mahadasha_periods(birth_datetime, moon_longitude)

        # Find current Mahadasha
        current_maha = None
        for maha in mahadashas:
            maha_start = datetime.strptime(maha['from'], '%Y-%m-%d')
            maha_end = datetime.strptime(maha['to'], '%Y-%m-%d')

            if maha_start <= current_datetime < maha_end:
                current_maha = maha
                break

        if not current_maha:
            return {}

        # Calculate Antardashas for current Mahadasha
        maha_start = datetime.strptime(current_maha['from'], '%Y-%m-%d')
        maha_end = datetime.strptime(current_maha['to'], '%Y-%m-%d')
        antardashas = self.calculate_antardasha_periods(
            current_maha['lord'],
            maha_start,
            maha_end
        )

        # Find current Antardasha
        current_antara = None
        for antara in antardashas:
            antara_start = datetime.strptime(antara['from'], '%Y-%m-%d')
            antara_end = datetime.strptime(antara['to'], '%Y-%m-%d')

            if antara_start <= current_datetime < antara_end:
                current_antara = antara
                break

        if not current_antara:
            return {'mahadasha': current_maha}

        # Calculate Pratyantar for current Antardasha
        antara_start = datetime.strptime(current_antara['from'], '%Y-%m-%d')
        antara_end = datetime.strptime(current_antara['to'], '%Y-%m-%d')
        pratyantars = self.calculate_pratyantardasha_periods(
            current_maha['lord'],
            current_antara['lord'],
            antara_start,
            antara_end
        )

        # Find current Pratyantardasha
        current_pratya = None
        for pratya in pratyantars:
            pratya_start = datetime.strptime(pratya['from'], '%Y-%m-%d')
            pratya_end = datetime.strptime(pratya['to'], '%Y-%m-%d')

            if pratya_start <= current_datetime < pratya_end:
                current_pratya = pratya
                break

        if not current_pratya:
            return {
                'mahadasha': current_maha,
                'antardasha': current_antara
            }

        # Calculate Sookshma for current Pratyantardasha
        pratya_start = datetime.strptime(current_pratya['from'], '%Y-%m-%d')
        pratya_end = datetime.strptime(current_pratya['to'], '%Y-%m-%d')
        sookshmas = self.calculate_sookshma_periods(
            current_pratya['lord'],
            pratya_start,
            pratya_end
        )

        # Find current Sookshma
        current_sook = None
        for sook in sookshmas:
            sook_start = datetime.strptime(sook['from'], '%Y-%m-%d')
            sook_end = datetime.strptime(sook['to'], '%Y-%m-%d')

            if sook_start <= current_datetime < sook_end:
                current_sook = sook
                break

        return {
            'mahadasha': current_maha,
            'antardasha': current_antara,
            'pratyantardasha': current_pratya,
            'sookshma': current_sook
        }
