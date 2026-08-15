import pytest
import smtplib
from unittest.mock import patch, MagicMock
import notifications
import config

def test_send_email_not_configured():
    # Wymuszenie braku konfiguracji przez mock config
    with patch('config.BREVO_SMTP_USER', None):
        assert notifications.send_email("test@example.com", "Subject", "Body") is False

@patch('smtplib.SMTP')
def test_send_email_success(mock_smtp):
    # Wymuszenie poprawnej konfiguracji
    with patch('config.BREVO_SMTP_USER', 'user'), \
         patch('config.BREVO_SMTP_PASSWORD', 'pass'), \
         patch('config.BREVO_SMTP_SERVER', 'smtp.brevo.com'), \
         patch('config.BREVO_SMTP_PORT', 587), \
         patch('config.BREVO_API_KEY', 'key'), \
         patch('config.BREVO_FROM_EMAIL', 'bot@example.com'):

        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server

        result = notifications.send_email("test@example.com", "Subject", "Body")

        assert result is True
        mock_server.login.assert_called_with('user', 'pass')
        mock_server.send_message.assert_called()

@patch('smtplib.SMTP')
def test_send_email_failure_incorrect_credentials(mock_smtp):
    # Wymuszenie błędu SMTP
    with patch('config.BREVO_SMTP_USER', 'user'), \
         patch('config.BREVO_SMTP_PASSWORD', 'wrongpass'), \
         patch('config.BREVO_SMTP_SERVER', 'smtp.brevo.com'), \
         patch('config.BREVO_SMTP_PORT', 587), \
         patch('config.BREVO_API_KEY', 'key'):

        # Symulacja błędu połączenia lub autoryzacji używając SMTPException
        mock_smtp.return_value.__enter__.side_effect = smtplib.SMTPException("SMTP error")

        result = notifications.send_email("test@example.com", "Subject", "Body")

        assert result is False
