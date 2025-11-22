"""
Text Formatter - Generates human-readable astro snapshot blocks

Creates standardized text templates for daily snapshots and horary questions.
"""

from typing import Dict, Optional


class TextFormatter:
    """
    Formats astrological data into human-readable text blocks.
    """

    def __init__(self):
        """Initialize text formatter."""
        pass

    def format_daily_snapshot(
        self,
        person_name: str,
        date: str,
        location_name: str,
        lat: float,
        lon: float,
        timezone: str,
        vimshottari: Dict,
        transits: Dict,
        panchang: Dict,
        kp_data: Optional[Dict] = None
    ) -> str:
        """
        Format a daily astro snapshot as text block.

        Args:
            person_name: Person's name
            date: Date (YYYY-MM-DD)
            location_name: Location name
            lat: Latitude
            lon: Longitude
            timezone: Timezone
            vimshottari: Vimshottari dasha data
            transits: Planetary transit data
            panchang: Panchang data
            kp_data: Optional KP data for transits

        Returns:
            Formatted text block
        """
        text = f"""# {person_name} Daily Astro Snapshot
Date: {date}
Location: {location_name} ({lat:.2f}N, {lon:.2f}{'E' if lon >= 0 else 'W'}), TZ: {timezone}

"""

        # Section 1: Vimshottari
        text += "[1] Vimshottari (Lahiri/KP)\n"
        if 'mahadasha' in vimshottari and vimshottari['mahadasha']:
            maha = vimshottari['mahadasha']
            text += f"- Mahadasha: {maha['lord']}, {maha['from']} → {maha['to']}\n"

        if 'antardasha' in vimshottari and vimshottari['antardasha']:
            antara = vimshottari['antardasha']
            text += f"- Antardasha: {antara['lord']}, {antara['from']} → {antara['to']}\n"

        if 'pratyantardasha' in vimshottari and vimshottari['pratyantardasha']:
            pratya = vimshottari['pratyantardasha']
            text += f"- Pratyantardasha: {pratya['lord']}, {pratya['from']} → {pratya['to']}\n"

        if 'sookshma' in vimshottari and vimshottari['sookshma']:
            sook = vimshottari['sookshma']
            text += f"- Sookshma: {sook['lord']}, {sook['from']} → {sook['to']}\n"

        text += "\n"

        # Section 2: Key Transits
        text += "[2] Key Transits (Sidereal)\n"

        # Key planets to display
        key_planets = ['Saturn', 'Jupiter', 'Rahu', 'Ketu', 'Mars', 'Sun', 'Moon', 'Mercury', 'Venus']

        for planet in key_planets:
            if planet in transits:
                t = transits[planet]
                text += f"- {planet}: {t['sign']} {t['sign_longitude']:.2f}°"

                if kp_data and planet in kp_data:
                    kp = kp_data[planet]
                    text += f" (SL: {kp['star_lord']}, SB: {kp['sub_lord']})"

                text += "\n"

        text += "\n"

        # Section 3: Panchanga
        text += "[3] Panchanga (Drik style)\n"

        if 'weekday' in panchang:
            text += f"- Weekday: {panchang['weekday']}\n"

        if 'tithi' in panchang:
            tithi = panchang['tithi']
            if isinstance(tithi, dict):
                paksha = tithi.get('paksha', '')
                name = tithi.get('name', '')
                text += f"- Tithi: {paksha} {name}\n"
            else:
                text += f"- Tithi: {tithi}\n"

        if 'nakshatra' in panchang:
            naks = panchang['nakshatra']
            if isinstance(naks, dict):
                text += f"- Nakshatra: {naks.get('name', '')}\n"
            else:
                text += f"- Nakshatra: {naks}\n"

        if 'yoga' in panchang:
            yoga = panchang['yoga']
            if isinstance(yoga, dict):
                text += f"- Yoga: {yoga.get('name', '')}\n"
            else:
                text += f"- Yoga: {yoga}\n"

        if 'karana' in panchang:
            karana = panchang['karana']
            if isinstance(karana, dict):
                text += f"- Karana: {karana.get('name', '')}\n"
            else:
                text += f"- Karana: {karana}\n"

        if 'sunrise' in panchang and 'sunset' in panchang:
            text += f"- Sunrise: {panchang['sunrise']}, Sunset: {panchang['sunset']}\n"

        return text

    def format_horary_snapshot(
        self,
        question_text: str,
        number: int,
        asked_by_name: str,
        asked_datetime: str,
        location_name: str,
        lat: float,
        lon: float,
        timezone: str,
        horary_chart: Dict,
        kp_data: Optional[Dict] = None
    ) -> str:
        """
        Format a horary question snapshot as text block.

        Args:
            question_text: The question
            number: KP horary number (1-249)
            asked_by_name: Person who asked
            asked_datetime: DateTime when asked
            location_name: Location
            lat: Latitude
            lon: Longitude
            timezone: Timezone
            horary_chart: Horary chart data
            kp_data: KP data for cusps and planets

        Returns:
            Formatted text block
        """
        text = f"""# Horary Snapshot
Q: "{question_text}"
Number: {number}
Asked by: {asked_by_name}
Asked at: {asked_datetime}, Location: {location_name} ({lat:.2f}N, {lon:.2f}{'E' if lon >= 0 else 'W'}, TZ: {timezone})

"""

        text += "[Horary KP Chart]\n\n"

        # Ascendant
        if 'ascendant' in horary_chart:
            asc = horary_chart['ascendant']
            text += f"Lagna (Ascendant): {asc.get('sign', '')} {asc.get('sign_longitude', 0):.2f}°"

            if kp_data and 'ascendant' in kp_data:
                kp_asc = kp_data['ascendant']
                text += f" | Naks: {kp_asc.get('nakshatra', '')}, SL: {kp_asc.get('star_lord', '')}, SB: {kp_asc.get('sub_lord', '')}, SS: {kp_asc.get('sub_sub_lord', '')}\n"
            else:
                text += "\n"

        text += "\n"

        # House cusps
        if 'cusps' in horary_chart:
            text += "House Cusps:\n"
            for i in range(1, 13):
                if i in horary_chart['cusps']:
                    cusp = horary_chart['cusps'][i]
                    text += f"  Cusp {i:2d}: {cusp.get('sign', ''):12s} {cusp.get('sign_longitude', 0):6.2f}°"

                    if kp_data and i in kp_data:
                        kp_cusp = kp_data[i]
                        text += f" | SL: {kp_cusp.get('star_lord', ''):7s}, SB: {kp_cusp.get('sub_lord', ''):7s}, SS: {kp_cusp.get('sub_sub_lord', ''):7s}"

                    text += "\n"

        text += "\n"

        # Planetary positions
        if 'planets' in horary_chart:
            text += "Planetary Positions:\n"
            planets_order = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']

            for planet in planets_order:
                if planet in horary_chart['planets']:
                    p = horary_chart['planets'][planet]
                    text += f"  {planet:7s}: {p.get('sign', ''):12s} {p.get('sign_longitude', 0):6.2f}°"

                    if kp_data and planet in kp_data:
                        kp_p = kp_data[planet]
                        text += f" | House: {p.get('house', '?'):2s}, SL: {kp_p.get('star_lord', ''):7s}, SB: {kp_p.get('sub_lord', ''):7s}, SS: {kp_p.get('sub_sub_lord', ''):7s}"

                    text += "\n"

        text += "\n"
        text += "Use this horary snapshot together with natal context for interpretation.\n"

        return text

    def format_vimshottari_tree(
        self,
        mahadasha_periods: list,
        max_levels: int = 2
    ) -> str:
        """
        Format Vimshottari dasha tree (for debugging/reference).

        Args:
            mahadasha_periods: List of Mahadasha periods
            max_levels: Maximum levels to display (1=Maha, 2=Antara, etc.)

        Returns:
            Formatted tree text
        """
        text = "Vimshottari Dasha Tree:\n\n"

        for maha in mahadasha_periods[:10]:  # Limit to first 10 for readability
            text += f"Mahadasha: {maha['lord']:7s} ({maha['from']} to {maha['to']})\n"

        return text
