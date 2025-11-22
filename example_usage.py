#!/usr/bin/env python3
"""
Dr. NN Astro Engine - Example Usage Script

This script demonstrates how to use the astrology engine programmatically.
"""

from datetime import datetime
from dr_nn_astro.models import init_db, session_scope, Person
from dr_nn_astro.utils import SnapshotGenerator, HoraryGenerator


def example_add_person():
    """Example: Add a person to the database"""
    print("\n" + "="*80)
    print("EXAMPLE 1: Adding a Person")
    print("="*80)

    with session_scope() as session:
        person = Person(
            full_name="Dr. Nutan Naidu",
            gender="Male",
            dob="1985-05-15",
            tob="10:30:00",
            birth_place="Visakhapatnam, India",
            lat=17.6868,
            lon=83.2185,
            timezone_birth="Asia/Kolkata",
            ayanamsa="LAHIRI",
            use_kp=True,
            is_primary=True,
            daily_tracked=True,
            current_location_name="London, UK",
            current_lat=51.5074,
            current_lon=-0.1278,
            current_timezone="Europe/London",
            notes="Marriage: 2020-08, Child born: 2021-03"
        )
        session.add(person)
        session.commit()

        print(f"✓ Person added successfully!")
        print(f"  ID: {person.person_id}")
        print(f"  Name: {person.full_name}")
        print(f"  DOB: {person.dob} at {person.tob}")
        print(f"  Birth Place: {person.birth_place}")

        return person.person_id


def example_generate_snapshot(person_id):
    """Example: Generate a daily snapshot"""
    print("\n" + "="*80)
    print("EXAMPLE 2: Generating a Daily Snapshot")
    print("="*80)

    with session_scope() as session:
        person = session.query(Person).filter_by(person_id=person_id).first()

        if not person:
            print(f"Person with ID {person_id} not found.")
            return

        # Create snapshot generator
        generator = SnapshotGenerator()

        # Generate snapshot for today
        snapshot = generator.generate_snapshot(person)

        # Save to database
        session.add(snapshot)
        session.commit()

        print(f"✓ Snapshot generated for {person.full_name}")
        print(f"  Snapshot ID: {snapshot.snapshot_id}")
        print(f"  Date: {snapshot.date}")
        print("\n" + "-"*80)
        print(snapshot.summary_text)
        print("-"*80)


def example_generate_horary(person_id):
    """Example: Generate a horary chart"""
    print("\n" + "="*80)
    print("EXAMPLE 3: Generating a Horary Chart")
    print("="*80)

    with session_scope() as session:
        person = session.query(Person).filter_by(person_id=person_id).first()

        if not person:
            print(f"Person with ID {person_id} not found.")
            return

        # Create horary generator
        generator = HoraryGenerator()

        # Generate horary chart
        horary = generator.generate_horary(
            person=person,
            number=137,  # KP horary number (1-249)
            question_text="Will my project be successful this year?"
        )

        # Save to database
        session.add(horary)
        session.commit()

        print(f"✓ Horary chart generated")
        print(f"  Horary ID: {horary.horary_id}")
        print(f"  Number: {horary.number}")
        print("\n" + "-"*80)
        print(horary.summary_text)
        print("-"*80)


def example_list_persons():
    """Example: List all persons"""
    print("\n" + "="*80)
    print("EXAMPLE 4: Listing All Persons")
    print("="*80)

    with session_scope() as session:
        persons = session.query(Person).all()

        if not persons:
            print("No persons found in database.")
            return

        for person in persons:
            print(f"\nPerson ID: {person.person_id}")
            print(f"  Name: {person.full_name}")
            print(f"  DOB: {person.dob} at {person.tob}")
            print(f"  Birth Place: {person.birth_place}")
            print(f"  Primary: {'Yes' if person.is_primary else 'No'}")
            print(f"  Daily Tracked: {'Yes' if person.daily_tracked else 'No'}")


def example_view_vimshottari():
    """Example: Calculate and view Vimshottari Dasha"""
    print("\n" + "="*80)
    print("EXAMPLE 5: Vimshottari Dasha Calculation")
    print("="*80)

    from dr_nn_astro.engines import SwissEphemeris, VimshottariEngine
    import pytz

    # Birth data
    birth_date = datetime(1985, 5, 15, 10, 30, 0)
    tz = pytz.timezone('Asia/Kolkata')
    birth_date = tz.localize(birth_date)

    # Get Moon position at birth
    eph = SwissEphemeris(ayanamsa='LAHIRI')
    planets = eph.get_planetary_positions(
        birth_date,
        'Asia/Kolkata',
        17.6868,
        83.2185
    )
    moon_lon = planets['Moon']['longitude']

    print(f"Birth Date: {birth_date}")
    print(f"Moon Position: {planets['Moon']['sign']} {planets['Moon']['sign_longitude']:.2f}°")
    print(f"Moon Nakshatra: {planets['Moon']['nakshatra']}")
    print(f"Moon Nakshatra Lord: {planets['Moon']['nakshatra_lord']}")

    # Calculate current Dasha
    vim_engine = VimshottariEngine()
    current_dasha = vim_engine.get_current_dasha(
        birth_date,
        moon_lon,
        datetime.now()
    )

    print("\nCurrent Vimshottari Dasha:")
    if 'mahadasha' in current_dasha:
        print(f"  Mahadasha: {current_dasha['mahadasha']['lord']}")
        print(f"    From: {current_dasha['mahadasha']['from']}")
        print(f"    To: {current_dasha['mahadasha']['to']}")

    if 'antardasha' in current_dasha:
        print(f"  Antardasha: {current_dasha['antardasha']['lord']}")
        print(f"    From: {current_dasha['antardasha']['from']}")
        print(f"    To: {current_dasha['antardasha']['to']}")

    if 'pratyantardasha' in current_dasha:
        print(f"  Pratyantardasha: {current_dasha['pratyantardasha']['lord']}")
        print(f"    From: {current_dasha['pratyantardasha']['from']}")
        print(f"    To: {current_dasha['pratyantardasha']['to']}")

    if 'sookshma' in current_dasha:
        print(f"  Sookshma: {current_dasha['sookshma']['lord']}")
        print(f"    From: {current_dasha['sookshma']['from']}")
        print(f"    To: {current_dasha['sookshma']['to']}")

    eph.close()


def example_kp_analysis():
    """Example: KP System analysis"""
    print("\n" + "="*80)
    print("EXAMPLE 6: KP System Analysis")
    print("="*80)

    from dr_nn_astro.engines import KPSystem

    kp = KPSystem()

    # Analyze a longitude (e.g., Moon at 187.45°)
    longitude = 187.45

    kp_details = kp.get_kp_details(longitude)

    print(f"Analyzing Longitude: {longitude:.2f}°")
    print(f"  Nakshatra: {kp_details['nakshatra']}")
    print(f"  Star Lord: {kp_details['star_lord']}")
    print(f"  Sub Lord: {kp_details['sub_lord']}")
    print(f"  Sub-Sub Lord: {kp_details['sub_sub_lord']}")


def main():
    """Main function - run all examples"""
    print("\n" + "#"*80)
    print("# Dr. NN Astro Engine - Usage Examples")
    print("#"*80)

    # Initialize database
    print("\nInitializing database...")
    init_db()
    print("✓ Database ready")

    # Check if person already exists
    with session_scope() as session:
        existing = session.query(Person).filter_by(full_name="Dr. Nutan Naidu").first()
        if existing:
            person_id = existing.person_id
            print(f"\nℹ Person already exists with ID: {person_id}")
        else:
            # Example 1: Add a person
            person_id = example_add_person()

    # Example 2: Generate snapshot
    example_generate_snapshot(person_id)

    # Example 3: Generate horary
    example_generate_horary(person_id)

    # Example 4: List all persons
    example_list_persons()

    # Example 5: Vimshottari Dasha
    example_view_vimshottari()

    # Example 6: KP Analysis
    example_kp_analysis()

    print("\n" + "#"*80)
    print("# All examples completed successfully!")
    print("#"*80)
    print("\nNext steps:")
    print("1. Check the database: dr_nn_astro/data/astro_engine.db")
    print("2. Use the CLI: python astro.py --help")
    print("3. Start the scheduler: python -m dr_nn_astro.scheduler --once")
    print()


if __name__ == '__main__':
    main()
