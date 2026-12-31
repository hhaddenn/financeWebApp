# PHASE 7 — Shared Accounts through sesame (OIDC)

**Status: NEXT — approved December 4, 2026. Runs before Phases 8 and 6. sesame is in production, so 7.B can start. 7.A is deferred (risk accepted, see below).**

## Objective

Move sign-up, login, two-factor authentication, password recovery and rate limiting out of this app and into **sesame**, my own identity provider (OpenID Connect, at `auth.hugo-hadden.com`), shared by all my apps. One account and one password per person for every app, with no dependency on Google or any other company.

Existing users keep their password: their Django password hashes (`pbkdf2_sha256`) are copied to sesame as they are, and Django verifies them there unchanged.

This app becomes an OIDC client. Its own data (transactions, categories, settings) stays here, owned by the same local `User`.

## Dependencies

- **sesame M3** (test client working) and **M4** (sesame in production): done.
- **7.B** is done together with sesame tasks 38–40 (export, import, rehearsal). The plan (task 37) is done.
- **7.C** must be ready before migration day (sesame task 41) and is released on that same day.
- **7.D** comes one week after migration day.

Order: 7.B command → 7.C in development → rehearsal → migration day (with the 7.C release) → one week → 7.D.

## 7.A — Auth endpoints until sesame takes over

**Decision (December 4, 2026): no rate limiting in this app; the risk is accepted until 7.D.** The auth endpoints have no throttling today (login, login code verification, register, email verification, password reset request and confirm, email change). Rate limiting is built once, in sesame (sesame task 14), and these endpoints are deleted in 7.D, so code added here would be thrown away.

What is accepted until 7.D:

- Unlimited password guessing on login. The email code still blocks the login itself, but a guessed password would carry over to sesame with the migrated hash.
- Unlimited password reset emails to a known address, which also uses the Resend quota (free plan: 100 emails a day, shared with sesame). Using it up would block legitimate login codes here and sesame emails (invitations, resets) until the next day.
- CPU load on the Pi from many login attempts (each one computes a slow password hash), shared with the other apps on the Pi.

Steps:

- [ ] Optional mitigation, no code: a Cloudflare rate limiting rule on `/api/auth/` (Security → WAF → Rate limiting rules; check what the free plan allows). It covers the email flood and the CPU load.
- [ ] Freeze auth features: no new login, 2FA or account flows in this app; they belong to sesame. Only fixes and security patches.
- [ ] Keep the gap short: release 7.C on migration day (sesame task 41) and do 7.D one week later.

## 7.B — Account export for sesame

The rules are in sesame's migration plan (`docs/migracao.md` in the sesame repository, sesame task 37). If the two documents disagree, that plan wins.

- [x] Agree the export fields with sesame (December 31, 2026): `email`, `username`, `password` (the hash, as it is) and `date_joined`. Not exported: `id`, `is_staff`, `is_superuser`, `last_login`, `first_name` and `last_name`.
- [x] Decide how to keep passwords from diverging (December 31, 2026): the export, the import and the 7.C release happen on the same day, with this app stopped.
- [ ] `export_accounts` management command (sesame task 38), with tests that use fake data only:
    - One account per line (JSON), written to a path given as an argument, outside the repository, with `600` permissions.
    - Only active accounts with a usable password.
    - Stops without writing anything if two emails are equal ignoring case.
    - Prints only counts and ids. Never emails, names or hashes, not even in errors.
- [ ] Rehearse with a restored backup in throwaway containers (sesame task 40), never against production, and with this app unable to send emails.

## 7.C — This app as an OIDC client

Built and tested in development before migration day, but released only on that day. Recipe: `docs/clientes.md` in the sesame repository.

- [ ] Decision (decisions log): how the React app is authenticated after the OIDC login. Recommended: the backend handles the OIDC redirect and then issues the existing JWT cookies, so the React app and the API stay unchanged. Alternative: move the API to Django sessions, as Ticktask does.
- [ ] Decision: which name the app shows. sesame sends the old username as the `name` claim. Usernames are unique here but names are not in sesame, so writing the claim into `username` can fail. Recommended: store it in `first_name` and show that.
- [ ] Decision: how a new person gets access after 7.D. With sesame, someone without a local account cannot enter.
- [ ] Backend: django-allauth `socialaccount` with the `openid_connect` provider (confidential client, PKCE, exact redirect URI), in the same allauth version as sesame. Client ID and secret come from the environment (Komodo), never from the repository. No automatic account creation for unknown people.
- [ ] Link existing accounts by verified email on the first login, then by the OIDC `sub` from then on, with tests. The email never links an account that already has a `sub`.
- [ ] Keep the old login endpoints and their tables until 7.D: going back to the previous version depends on them.
- [ ] Frontend: the login page becomes "Sign in with sesame"; remove the register, email verification, login code, forgot password and email change pages. Add a "Manage account" link to sesame. Logout only ends this app's session and leaves a marker (a cookie of this app): the next login sends `prompt=login`, so sesame asks for the password or the second factor again, while the other apps stay signed in.
- [ ] Keep one local superuser for emergencies (sesame down). Its email must not exist in sesame: the first login through sesame deletes the local password of the account it links to.
- [ ] Production: client registered in the production sesame, secrets in the password manager and in Komodo.

## Migration day (sesame task 41)

The full steps and the rollback table are in sesame's `docs/migracao.md`. The part that concerns this app:

Before the day:

- [ ] 7.B, 7.C and the rehearsal are done, and people know the day, the hour and that they will sign in with their **email** instead of their username.
- [ ] Confirm the email of every account created by hand (admin or `createsuperuser`): those were never verified.
- [ ] Create a test account here, with a known password and an email that does not exist in sesame.
- [ ] Confirm that no old Blue-Green container still uses the production database (4.5), and write down the current image SHA for the rollback.

On the day:

- [ ] Stop `backend`, `celery` and `celery-beat`; keep `db` running.
- [ ] Back up both databases and confirm that both backups finished well.
- [ ] Export to memory on the Pi (`/dev/shm`, folder with `700` permissions), import into sesame, and check the counts and the login of the test account.
- [ ] Release 7.C, then sign in with the test account and with my own and confirm that the data is there.
- [ ] Delete the export file, reopen the app, tell people, and delete the test account in both apps.

For one week after: see who has not signed in yet and help them.

## 7.D — Cleanup

One week after migration day, and no later: until then the old endpoints stay open without rate limiting (7.A). After 7.D there is no way back to the local login.

- [ ] Remove the local auth endpoints, views, serializers, `LoginChallenge` and `EmailChangeRequest` (with migrations) and their tests. Keep `User`: it owns all the data.
- [ ] Remove `djangorestframework-simplejwt` only if 7.C moved the API to sessions.
- [ ] Update the docs and the deployment environment variables.

## Phase 7 Completion Criteria

- Every active user signs in through sesame with their old password, without a reset. Whoever already had a sesame account uses the sesame password.
- This app has no sign-up, login code, password reset or email change of its own.
- The emergency superuser works with sesame down.
- Backend and frontend tests, lint and the build pass; released through the normal deploy.
