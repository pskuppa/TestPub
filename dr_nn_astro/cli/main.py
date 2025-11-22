"""
Main CLI application for Dr. NN Astro Engine

Provides commands for:
- Person management
- Snapshot generation
- Horary questions
- Scheduler control
"""

import click
from datetime import datetime
import json
from tabulate import tabulate
from pathlib import Path
import yaml
import logging

from ..models import init_db, session_scope, Person, DailySnapshot, HoraryQuestion
from ..utils import SnapshotGenerator, HoraryGenerator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@click.group()
@click.option('--config', default='config.yaml', help='Path to configuration file')
@click.pass_context
def cli(ctx, config):
    """Dr. NN Astro Engine - Vedic/KP Astrology System"""
    ctx.ensure_object(dict)

    # Load configuration
    config_path = Path(config)
    if config_path.exists():
        with open(config_path, 'r') as f:
            ctx.obj['config'] = yaml.safe_load(f)
    else:
        ctx.obj['config'] = {}
        click.echo(f"Warning: Config file {config} not found. Using defaults.")

    # Initialize database
    db_url = ctx.obj['config'].get('database', {}).get('url', 'sqlite:///dr_nn_astro/data/astro_engine.db')
    init_db(db_url)


# ============================================================================
# PERSON MANAGEMENT COMMANDS
# ============================================================================

@cli.group()
def person():
    """Manage persons in the system"""
    pass


@person.command('add')
@click.option('--name', required=True, help='Full name')
@click.option('--gender', help='Gender')
@click.option('--dob', required=True, help='Date of birth (YYYY-MM-DD)')
@click.option('--tob', required=True, help='Time of birth (HH:MM:SS)')
@click.option('--place', required=True, help='Birth place')
@click.option('--lat', required=True, type=float, help='Latitude')
@click.option('--lon', required=True, type=float, help='Longitude')
@click.option('--tz', required=True, help='Timezone (e.g., Asia/Kolkata)')
@click.option('--ayanamsa', default='LAHIRI', help='Ayanamsa (LAHIRI/KP/RAMAN)')
@click.option('--use-kp/--no-kp', default=True, help='Use KP system')
@click.option('--primary/--no-primary', default=False, help='Mark as primary user')
@click.option('--daily-tracked/--no-daily', default=False, help='Enable daily tracking')
def add_person(name, gender, dob, tob, place, lat, lon, tz, ayanamsa, use_kp, primary, daily_tracked):
    """Add a new person to the system"""
    with session_scope() as session:
        person = Person(
            full_name=name,
            gender=gender,
            dob=dob,
            tob=tob,
            birth_place=place,
            lat=lat,
            lon=lon,
            timezone_birth=tz,
            ayanamsa=ayanamsa,
            use_kp=use_kp,
            is_primary=primary,
            daily_tracked=daily_tracked,
            current_location_name=place,
            current_lat=lat,
            current_lon=lon,
            current_timezone=tz
        )
        session.add(person)
        session.commit()

        click.echo(f"\n✓ Person added successfully!")
        click.echo(f"  ID: {person.person_id}")
        click.echo(f"  Name: {person.full_name}")
        click.echo(f"  DOB: {person.dob} at {person.tob}")
        click.echo(f"  Primary: {person.is_primary}")
        click.echo(f"  Daily Tracked: {person.daily_tracked}")


@person.command('list')
def list_persons():
    """List all persons"""
    with session_scope() as session:
        persons = session.query(Person).all()

        if not persons:
            click.echo("No persons found.")
            return

        data = []
        for p in persons:
            data.append([
                p.person_id,
                p.full_name,
                p.dob,
                p.birth_place,
                '✓' if p.is_primary else '',
                '✓' if p.daily_tracked else '',
                p.ayanamsa
            ])

        headers = ['ID', 'Name', 'DOB', 'Birth Place', 'Primary', 'Daily', 'Ayanamsa']
        click.echo(tabulate(data, headers=headers, tablefmt='grid'))


@person.command('show')
@click.argument('person_id', type=int)
def show_person(person_id):
    """Show detailed information about a person"""
    with session_scope() as session:
        person = session.query(Person).filter_by(person_id=person_id).first()

        if not person:
            click.echo(f"Person with ID {person_id} not found.")
            return

        click.echo(f"\n{'='*60}")
        click.echo(f"Person Details - ID: {person.person_id}")
        click.echo(f"{'='*60}")
        click.echo(f"Name:         {person.full_name}")
        click.echo(f"Gender:       {person.gender or 'N/A'}")
        click.echo(f"DOB:          {person.dob}")
        click.echo(f"TOB:          {person.tob}")
        click.echo(f"Birth Place:  {person.birth_place}")
        click.echo(f"Coordinates:  {person.lat:.4f}N, {person.lon:.4f}E")
        click.echo(f"Timezone:     {person.timezone_birth}")
        click.echo(f"Ayanamsa:     {person.ayanamsa}")
        click.echo(f"Use KP:       {'Yes' if person.use_kp else 'No'}")
        click.echo(f"Primary:      {'Yes' if person.is_primary else 'No'}")
        click.echo(f"Daily Track:  {'Yes' if person.daily_tracked else 'No'}")

        if person.current_location_name:
            click.echo(f"\nCurrent Location: {person.current_location_name}")
            click.echo(f"Current Coords:   {person.current_lat:.4f}N, {person.current_lon:.4f}E")
            click.echo(f"Current TZ:       {person.current_timezone}")

        if person.notes:
            click.echo(f"\nNotes:\n{person.notes}")


@person.command('update')
@click.argument('person_id', type=int)
@click.option('--daily-tracked/--no-daily', help='Enable/disable daily tracking')
@click.option('--location', help='Update current location name')
@click.option('--lat', type=float, help='Update current latitude')
@click.option('--lon', type=float, help='Update current longitude')
@click.option('--tz', help='Update current timezone')
def update_person(person_id, daily_tracked, location, lat, lon, tz):
    """Update person details"""
    with session_scope() as session:
        person = session.query(Person).filter_by(person_id=person_id).first()

        if not person:
            click.echo(f"Person with ID {person_id} not found.")
            return

        if daily_tracked is not None:
            person.daily_tracked = daily_tracked

        if location:
            person.current_location_name = location

        if lat is not None:
            person.current_lat = lat

        if lon is not None:
            person.current_lon = lon

        if tz:
            person.current_timezone = tz

        session.commit()
        click.echo(f"✓ Person {person.full_name} updated successfully!")


# ============================================================================
# SNAPSHOT COMMANDS
# ============================================================================

@cli.group()
def snapshot():
    """Generate and manage snapshots"""
    pass


@snapshot.command('generate')
@click.argument('person_id', type=int)
@click.option('--date', help='Date for snapshot (YYYY-MM-DD), default: today')
@click.option('--save/--no-save', default=True, help='Save to database')
@click.pass_context
def generate_snapshot(ctx, person_id, date, save):
    """Generate a snapshot for a person"""
    with session_scope() as session:
        person = session.query(Person).filter_by(person_id=person_id).first()

        if not person:
            click.echo(f"Person with ID {person_id} not found.")
            return

        # Parse date if provided
        snapshot_date = None
        if date:
            snapshot_date = datetime.strptime(date, '%Y-%m-%d')

        # Get Panchang API settings from config
        panchang_config = ctx.obj['config'].get('panchang_api', {})
        generator = SnapshotGenerator(
            panchang_api_key=panchang_config.get('api_key'),
            panchang_provider=panchang_config.get('provider', 'vedic_rishi')
        )

        try:
            snapshot_obj = generator.generate_snapshot(person, snapshot_date)

            # Display snapshot
            click.echo("\n" + "="*80)
            click.echo(snapshot_obj.summary_text)
            click.echo("="*80)

            # Save if requested
            if save:
                session.add(snapshot_obj)
                session.commit()
                click.echo(f"\n✓ Snapshot saved with ID: {snapshot_obj.snapshot_id}")
            else:
                click.echo("\n(Snapshot not saved - use --save to save)")

        except Exception as e:
            click.echo(f"Error generating snapshot: {e}")
            logger.exception(e)


@snapshot.command('list')
@click.option('--person-id', type=int, help='Filter by person ID')
@click.option('--limit', default=10, type=int, help='Number of snapshots to show')
def list_snapshots(person_id, limit):
    """List recent snapshots"""
    with session_scope() as session:
        query = session.query(DailySnapshot)

        if person_id:
            query = query.filter_by(person_id=person_id)

        snapshots = query.order_by(DailySnapshot.created_at.desc()).limit(limit).all()

        if not snapshots:
            click.echo("No snapshots found.")
            return

        data = []
        for s in snapshots:
            person = session.query(Person).filter_by(person_id=s.person_id).first()
            data.append([
                s.snapshot_id,
                person.full_name if person else 'Unknown',
                s.date,
                s.location_name,
                s.created_at.strftime('%Y-%m-%d %H:%M')
            ])

        headers = ['ID', 'Person', 'Date', 'Location', 'Created']
        click.echo(tabulate(data, headers=headers, tablefmt='grid'))


@snapshot.command('show')
@click.argument('snapshot_id', type=int)
def show_snapshot(snapshot_id):
    """Show a specific snapshot"""
    with session_scope() as session:
        snapshot_obj = session.query(DailySnapshot).filter_by(snapshot_id=snapshot_id).first()

        if not snapshot_obj:
            click.echo(f"Snapshot with ID {snapshot_id} not found.")
            return

        click.echo("\n" + "="*80)
        click.echo(snapshot_obj.summary_text)
        click.echo("="*80)


# ============================================================================
# HORARY COMMANDS
# ============================================================================

@cli.group()
def horary():
    """Manage horary questions"""
    pass


@horary.command('create')
@click.argument('person_id', type=int)
@click.argument('number', type=int)
@click.option('--question', required=True, help='The horary question')
@click.option('--save/--no-save', default=True, help='Save to database')
def create_horary(person_id, number, question, save):
    """Create a horary question"""
    with session_scope() as session:
        person = session.query(Person).filter_by(person_id=person_id).first()

        if not person:
            click.echo(f"Person with ID {person_id} not found.")
            return

        if not (1 <= number <= 249):
            click.echo("Error: Horary number must be between 1 and 249.")
            return

        generator = HoraryGenerator()

        try:
            horary_obj = generator.generate_horary(
                person=person,
                number=number,
                question_text=question
            )

            # Display horary
            click.echo("\n" + "="*80)
            click.echo(horary_obj.summary_text)
            click.echo("="*80)

            # Save if requested
            if save:
                session.add(horary_obj)
                session.commit()
                click.echo(f"\n✓ Horary saved with ID: {horary_obj.horary_id}")
            else:
                click.echo("\n(Horary not saved - use --save to save)")

        except Exception as e:
            click.echo(f"Error generating horary: {e}")
            logger.exception(e)


@horary.command('list')
@click.option('--person-id', type=int, help='Filter by person ID')
@click.option('--limit', default=10, type=int, help='Number of horaries to show')
def list_horaries(person_id, limit):
    """List recent horary questions"""
    with session_scope() as session:
        query = session.query(HoraryQuestion)

        if person_id:
            query = query.filter_by(asked_by_person_id=person_id)

        horaries = query.order_by(HoraryQuestion.created_at.desc()).limit(limit).all()

        if not horaries:
            click.echo("No horary questions found.")
            return

        data = []
        for h in horaries:
            person = session.query(Person).filter_by(person_id=h.asked_by_person_id).first()
            question_short = h.question_text[:50] + '...' if len(h.question_text) > 50 else h.question_text
            data.append([
                h.horary_id,
                h.number,
                person.full_name if person else 'Unknown',
                question_short,
                h.asked_date
            ])

        headers = ['ID', 'Num', 'Asked By', 'Question', 'Date']
        click.echo(tabulate(data, headers=headers, tablefmt='grid'))


@horary.command('show')
@click.argument('horary_id', type=int)
def show_horary(horary_id):
    """Show a specific horary question"""
    with session_scope() as session:
        horary_obj = session.query(HoraryQuestion).filter_by(horary_id=horary_id).first()

        if not horary_obj:
            click.echo(f"Horary with ID {horary_id} not found.")
            return

        click.echo("\n" + "="*80)
        click.echo(horary_obj.summary_text)
        click.echo("="*80)


# ============================================================================
# DATABASE COMMANDS
# ============================================================================

@cli.command('init-db')
def init_database():
    """Initialize the database"""
    init_db()
    click.echo("✓ Database initialized successfully!")


if __name__ == '__main__':
    cli()
