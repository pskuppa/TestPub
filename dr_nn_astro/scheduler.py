"""
Daily Scheduler for automatic snapshot generation

Uses APScheduler to run daily snapshot generation for tracked persons.
"""

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging
import yaml
from pathlib import Path

from .models import init_db, session_scope, Person
from .utils import SnapshotGenerator
from .notifications import NotificationManager

logger = logging.getLogger(__name__)


class DailyScheduler:
    """
    Daily scheduler for automatic astro snapshot generation.
    """

    def __init__(self, config_path: str = 'config.yaml'):
        """
        Initialize the scheduler.

        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Initialize database
        db_url = self.config.get('database', {}).get('url', 'sqlite:///dr_nn_astro/data/astro_engine.db')
        init_db(db_url)

        # Get scheduler settings
        scheduler_config = self.config.get('scheduler', {})
        self.snapshot_time = scheduler_config.get('daily_snapshot_time', '03:00')
        self.timezone = scheduler_config.get('timezone', 'UTC')

        # Initialize generators
        panchang_config = self.config.get('panchang_api', {})
        self.snapshot_generator = SnapshotGenerator(
            panchang_api_key=panchang_config.get('api_key'),
            panchang_provider=panchang_config.get('provider', 'vedic_rishi')
        )

        self.notification_manager = NotificationManager(self.config)

        # Create scheduler
        self.scheduler = BlockingScheduler(timezone=self.timezone)

        logger.info(f"Scheduler initialized. Time: {self.snapshot_time}, TZ: {self.timezone}")

    def generate_daily_snapshots(self):
        """
        Generate snapshots for all daily-tracked persons.

        This function is called by the scheduler.
        """
        logger.info("="*80)
        logger.info(f"Starting daily snapshot generation at {datetime.now()}")
        logger.info("="*80)

        with session_scope() as session:
            # Get all persons with daily tracking enabled
            persons = session.query(Person).filter_by(daily_tracked=True).all()

            if not persons:
                logger.warning("No persons found with daily tracking enabled.")
                return

            logger.info(f"Found {len(persons)} persons to process.")

            for person in persons:
                try:
                    logger.info(f"\nProcessing: {person.full_name} (ID: {person.person_id})")

                    # Generate snapshot
                    snapshot = self.snapshot_generator.generate_snapshot(person)

                    # Save to database
                    session.add(snapshot)
                    session.commit()

                    logger.info(f"✓ Snapshot generated and saved (ID: {snapshot.snapshot_id})")

                    # Send notifications if configured
                    try:
                        self.notification_manager.send_snapshot_notifications(
                            person,
                            snapshot
                        )
                    except Exception as e:
                        logger.error(f"Error sending notifications for {person.full_name}: {e}")

                except Exception as e:
                    logger.error(f"Error processing {person.full_name}: {e}")
                    logger.exception(e)
                    continue

        logger.info("\n" + "="*80)
        logger.info("Daily snapshot generation completed.")
        logger.info("="*80)

    def start(self):
        """
        Start the scheduler.

        This will run continuously and execute the daily snapshot
        generation at the configured time.
        """
        # Parse time
        hour, minute = map(int, self.snapshot_time.split(':'))

        # Add job
        self.scheduler.add_job(
            self.generate_daily_snapshots,
            CronTrigger(hour=hour, minute=minute, timezone=self.timezone),
            id='daily_snapshots',
            name='Generate Daily Astro Snapshots',
            replace_existing=True
        )

        logger.info(f"\nScheduler started. Daily snapshots will run at {self.snapshot_time} {self.timezone}")
        logger.info("Press Ctrl+C to exit.\n")

        try:
            self.scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            logger.info("\nScheduler stopped by user.")
            self.scheduler.shutdown()

    def run_once(self):
        """
        Run the daily snapshot generation once (for testing).
        """
        logger.info("Running daily snapshot generation once (manual trigger)...")
        self.generate_daily_snapshots()


def main():
    """
    Main entry point for the scheduler.
    """
    import argparse

    parser = argparse.ArgumentParser(description='Dr. NN Astro Engine Scheduler')
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    parser.add_argument(
        '--once',
        action='store_true',
        help='Run once and exit (for testing)'
    )

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('dr_nn_astro/logs/scheduler.log'),
            logging.StreamHandler()
        ]
    )

    # Create scheduler
    scheduler = DailyScheduler(config_path=args.config)

    if args.once:
        scheduler.run_once()
    else:
        scheduler.start()


if __name__ == '__main__':
    main()
