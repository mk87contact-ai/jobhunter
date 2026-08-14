# Integrations Notes

## LinkedIn OAuth
- **Scopes required:** `r_liteprofile`, `r_emailaddress`
- **Data retrieval:** After obtaining an access token, fetch profile data from `https://api.linkedin.com/v2/me` and `https://api.linkedin.com/v2/emailAddress`.
- **Token Storage:** Access tokens should never be stored in plain text. Use a dedicated secure storage or vault (environment variables are acceptable for dev, but not production).

## HRIS Integration
- **Platforms:** BambooHR, Personio, Workday (via Apideck or native APIs).
- **Process:** Use OAuth2 for authentication. Fetch employee records via `/employees` or `/v1/people` endpoints.

## Security
- Store all tokens in encrypted format or secure environment variables. 
- Implement token rotation.
- Log only audit events, never secrets.
