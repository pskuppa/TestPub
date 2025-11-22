"""
Notification Manager for sending snapshots via Email, WhatsApp, Telegram

Sends daily astro snapshots through various channels.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
import logging
from typing import Optional, Dict

logger = logging.getLogger(__name__)


class NotificationManager:
    """
    Manages notifications for astro snapshots.

    Supports:
    - Email (SMTP)
    - WhatsApp (via Twilio)
    - Telegram (via Bot API)
    - Webhooks (HTTP POST)
    """

    def __init__(self, config: Dict):
        """
        Initialize notification manager with configuration.

        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.email_config = config.get('notifications', {}).get('email', {})
        self.whatsapp_config = config.get('notifications', {}).get('whatsapp', {})
        self.telegram_config = config.get('notifications', {}).get('telegram', {})
        self.webhook_config = config.get('notifications', {}).get('webhook', {})

    def send_snapshot_notifications(self, person, snapshot):
        """
        Send snapshot notifications through all configured channels.

        Args:
            person: Person object
            snapshot: DailySnapshot object
        """
        results = {}

        # Email
        if person.notify_email and person.email_address:
            try:
                self.send_email(
                    to_email=person.email_address,
                    subject=f"Daily Astro Snapshot - {person.full_name} - {snapshot.date}",
                    body=snapshot.summary_text
                )
                results['email'] = 'sent'
                logger.info(f"Email sent to {person.email_address}")
            except Exception as e:
                results['email'] = f'error: {str(e)}'
                logger.error(f"Email error: {e}")

        # WhatsApp
        if person.notify_whatsapp and person.whatsapp_number:
            try:
                self.send_whatsapp(
                    to_number=person.whatsapp_number,
                    message=snapshot.summary_text
                )
                results['whatsapp'] = 'sent'
                logger.info(f"WhatsApp sent to {person.whatsapp_number}")
            except Exception as e:
                results['whatsapp'] = f'error: {str(e)}'
                logger.error(f"WhatsApp error: {e}")

        # Telegram
        if person.notify_telegram and person.telegram_chat_id:
            try:
                self.send_telegram(
                    chat_id=person.telegram_chat_id,
                    message=snapshot.summary_text
                )
                results['telegram'] = 'sent'
                logger.info(f"Telegram sent to {person.telegram_chat_id}")
            except Exception as e:
                results['telegram'] = f'error: {str(e)}'
                logger.error(f"Telegram error: {e}")

        # Webhook
        if person.notify_webhook and person.webhook_url:
            try:
                self.send_webhook(
                    url=person.webhook_url,
                    data=snapshot.to_dict()
                )
                results['webhook'] = 'sent'
                logger.info(f"Webhook sent to {person.webhook_url}")
            except Exception as e:
                results['webhook'] = f'error: {str(e)}'
                logger.error(f"Webhook error: {e}")

        return results

    def send_email(self, to_email: str, subject: str, body: str):
        """
        Send email via SMTP.

        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body (plain text)
        """
        if not self.email_config.get('enabled', False):
            logger.warning("Email notifications are disabled in config.")
            return

        smtp_server = self.email_config.get('smtp_server', 'smtp.gmail.com')
        smtp_port = self.email_config.get('smtp_port', 587)
        sender_email = self.email_config.get('sender_email')
        sender_password = self.email_config.get('sender_password')

        if not sender_email or not sender_password:
            raise ValueError("Email sender credentials not configured.")

        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        # Send email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)

    def send_whatsapp(self, to_number: str, message: str):
        """
        Send WhatsApp message via Twilio.

        Args:
            to_number: Recipient phone number (with country code)
            message: Message text
        """
        if not self.whatsapp_config.get('enabled', False):
            logger.warning("WhatsApp notifications are disabled in config.")
            return

        account_sid = self.whatsapp_config.get('twilio_account_sid')
        auth_token = self.whatsapp_config.get('twilio_auth_token')
        from_number = self.whatsapp_config.get('twilio_whatsapp_number')

        if not all([account_sid, auth_token, from_number]):
            raise ValueError("Twilio credentials not configured.")

        # Twilio API endpoint
        url = f'https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json'

        # Format numbers for WhatsApp
        from_whatsapp = f'whatsapp:{from_number}'
        to_whatsapp = f'whatsapp:{to_number}'

        # Send request
        response = requests.post(
            url,
            auth=(account_sid, auth_token),
            data={
                'From': from_whatsapp,
                'To': to_whatsapp,
                'Body': message
            }
        )

        response.raise_for_status()

    def send_telegram(self, chat_id: str, message: str):
        """
        Send Telegram message via Bot API.

        Args:
            chat_id: Telegram chat ID
            message: Message text
        """
        if not self.telegram_config.get('enabled', False):
            logger.warning("Telegram notifications are disabled in config.")
            return

        bot_token = self.telegram_config.get('bot_token')

        if not bot_token:
            raise ValueError("Telegram bot token not configured.")

        # Telegram API endpoint
        url = f'https://api.telegram.org/bot{bot_token}/sendMessage'

        # Send request
        response = requests.post(
            url,
            json={
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'Markdown'
            }
        )

        response.raise_for_status()

    def send_webhook(self, url: str, data: Dict):
        """
        Send data to webhook via HTTP POST.

        Args:
            url: Webhook URL
            data: Data to send (will be JSON encoded)
        """
        if not self.webhook_config.get('enabled', False):
            logger.warning("Webhook notifications are disabled in config.")
            return

        response = requests.post(
            url,
            json=data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )

        response.raise_for_status()
