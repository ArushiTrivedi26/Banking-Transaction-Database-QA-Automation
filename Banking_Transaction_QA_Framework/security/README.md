# Basic security test plan

Automated checks cover authentication, invalid credentials, cross-user account access, invalid transfer values and idempotency-key conflicts.

Additional manual checks:
1. Use HTTPS in deployed environments.
2. Add rate limiting for login and transfer endpoints.
3. Keep secrets in environment variables or a secret manager.
4. Review JWT expiry and signing-key rotation.
5. Add audit logs and alerting for sensitive operations.
6. Scan dependencies and container images.

This is a starter security checklist, not a penetration test or compliance certification.
