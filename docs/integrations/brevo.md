# Integracja Brevo

## Cel integracji
Integracja służy do automatycznej wysyłki powiadomień e-mail (follow-ups, raporty) w procesie rekrutacyjnym.

## Zmienne środowiskowe
Wymagane zmienne w pliku `.env`:
- `BREVO_SMTP_USER`
- `BREVO_SMTP_PASSWORD`
- `BREVO_SMTP_SERVER`
- `BREVO_SMTP_PORT`
- `BREVO_API_KEY`
- `BREVO_FROM_EMAIL`

## Konfiguracja SMTP
Integracja korzysta z biblioteki `smtplib` w `notifications.py`. Wymaga aktywnego serwera SMTP (w tym przypadku Brevo).

## Sposób testowania
Testy integracyjne znajdują się w `tests/test_notifications.py`. Używają one mocków `smtplib` w celu uniknięcia wysyłki faktycznych e-maili.

## Przepływ e-maili
1. Wywołanie funkcji (np. `send_followup_reminder` w `application_workflow.py`).
2. Weryfikacja konfiguracji SMTP (`notifications.is_configured`).
3. Budowa wiadomości (`MIMEMultipart`).
4. Wysyłka przez `smtplib.SMTP` z `starttls()`.
