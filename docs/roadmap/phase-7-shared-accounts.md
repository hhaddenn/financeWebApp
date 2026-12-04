# PHASE 7 — Shared Accounts through sesame (OIDC)

**Status: NEXT — approved December 4, 2026. Runs before Phase 6. 7.A starts now; 7.C waits until sesame is in production.**

## Objective

Move sign-up, login, two-factor authentication, password recovery and rate limiting out of this app and into **sesame**, my own identity provider (OpenID Connect, at `auth.hugo-hadden.com`), shared by all my apps. One account and one password per person for every app, with no dependency on Google or any other company.

Existing users keep their password: their Django password hashes (`pbkdf2_sha256`) are copied to sesame as they are, and Django verifies them there unchanged.

This app becomes an OIDC client. Its own data (transactions, categories, settings) stays here, owned by the same local `User`.

## Dependencies

- **sesame M3** (test client working) before 7.C starts in development.
- **sesame M4** (sesame in production) before 7.C reaches production.
- **7.B** is done together with sesame tasks 37–41 (migration plan, export, import, rehearsal, migration day).

## 7.A — Before sesame (can start now)

- [ ] Rate-limit the auth endpoints, which have no throttling today: login, login code verification, register, email verification, password reset request and confirm, email change. Per real client IP (`CF-Connecting-IP`) and per account, with tests. This is a production security gap regardless of sesame: password guessing is unlimited, and every login attempt sends an email.
- [ ] Freeze auth features: no new login, 2FA or account flows in this app; they belong to sesame. Only fixes and security patches.

## 7.B — Account export for sesame

- [ ] Agree the export fields with sesame's migration plan (sesame task 37): email, username, first and last name, password hash, `date_joined`, `last_login`. Only active (email-verified) accounts.
- [ ] `export_accounts` management command: writes to a path given as an argument, outside the repository, with `600` permissions. Never prints emails or hashes to stdout or logs. Tests with fake data only.
- [ ] Rehearse with a restored backup in a throwaway database (sesame task 40), never against production.
- [ ] Decide how to keep passwords from diverging between the export and the 7.C release: freeze registration and password changes here from the export day, or export again right before the cutover.
- [ ] Migration day (sesame task 41): export from production, import into sesame, delete the export file.

## 7.C — This app as an OIDC client (waits for sesame)

- [ ] Decision (decisions log): how the React app is authenticated after the OIDC login. Recommended: the backend handles the OIDC redirect and then issues the existing JWT cookies, so the React app and the API stay unchanged. Alternative: move the API to Django sessions, as Ticktask does.
- [ ] Backend: django-allauth `socialaccount` with the `openid_connect` provider (confidential client, PKCE, exact redirect URI). Client ID and secret come from the environment (Komodo), never from the repository. No automatic account creation for unknown people.
- [ ] Link existing accounts by verified email on the first login, then by the OIDC `sub` from then on, with tests.
- [ ] Frontend: the login page becomes "Sign in with sesame"; remove the register, email verification, login code, forgot password and email change pages. Logout also ends the sesame session.
- [ ] Production: client registered in the production sesame, secrets in Komodo, normal release. Keep one local superuser for emergencies (sesame down).

## 7.D — Cleanup

- [ ] Remove the local auth endpoints, views, serializers, `LoginChallenge` and `EmailChangeRequest` (with migrations) and their tests. Keep `User`: it owns all the data.
- [ ] Remove `djangorestframework-simplejwt` only if 7.C moved the API to sessions.
- [ ] Update the docs and the deployment environment variables.

## Phase 7 Completion Criteria

- Every existing user signs in through sesame with their old password; nobody had to reset it.
- This app has no sign-up, login code, password reset or email change of its own.
- The emergency superuser works with sesame down.
- Backend and frontend tests, lint and the build pass; released through the normal deploy.
