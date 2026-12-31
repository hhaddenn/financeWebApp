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

## Estimates

Based on the **actual** time of similar tasks in sesame and Ticktask, plus a margin of 30 % (60 % for work that is new here: OIDC and account linking), rounded up to half an hour. In sesame, the finished tasks took about half of their estimate (50 h of 98.5 h), so these start from actual times and not from old estimates. Write the real time in "Actual" when a task ends.

| Part                                             | Estimate   |
| ------------------------------------------------ | ---------- |
| 7.A                                              | 0.5 h      |
| 7.C                                              | 20.5 h     |
| 7.D                                              | 4.5 h      |
| **Total in this roadmap**                        | **25.5 h** |
| 7.B and migration day (counted in sesame's plan) | 8 h        |

| Task       | Based on (actual time)                              |
| ---------- | --------------------------------------------------- |
| 7.A1       | sesame 32b, Cloudflare setting (15 min)             |
| 7.C1       | sesame 21, ADR (30 min)                             |
| 7.C2, 7.C3 | sesame 2, ADR (15 min)                              |
| 7.C4       | sesame 22, register a client (1 h)                  |
| 7.C5       | sesame 11, allauth adapter with tests (2 h)         |
| 7.C6       | Ticktask 16, auth API (1 h 40 min)                  |
| 7.C7       | sesame 25, linking by `sub` and email (1 h)         |
| 7.C8       | Ticktask 16b, login page (1 h 5 min)                |
| 7.C9       | sesame 24b, logout marker and `prompt=login` (1 h)  |
| 7.C10      | Ticktask 24b, change to existing forms (1 h 15 min) |
| 7.C11      | sesame 33, first account in production (30 min)     |
| 7.C12      | sesame 31, Komodo Stack and secrets (1 h)           |
| 7.D1       | sesame 14, one of its longest backend tasks (2 h)   |
| 7.D2       | Ticktask 4, small configuration change (15 min)     |
| 7.D3       | sesame 35, deployment docs (30 min)                 |

## 7.A — Auth endpoints until sesame takes over

**Decision (December 4, 2026): no rate limiting in this app; the risk is accepted until 7.D.** The auth endpoints have no throttling today (login, login code verification, register, email verification, password reset request and confirm, email change). Rate limiting is built once, in sesame (sesame task 14), and these endpoints are deleted in 7.D, so code added here would be thrown away.

What is accepted until 7.D:

- Unlimited password guessing on login. The email code still blocks the login itself, but a guessed password would carry over to sesame with the migrated hash.
- Unlimited password reset emails to a known address, which also uses the Resend quota (free plan: 100 emails a day, shared with sesame). Using it up would block legitimate login codes here and sesame emails (invitations, resets) until the next day.
- CPU load on the Pi from many login attempts (each one computes a slow password hash), shared with the other apps on the Pi.

| #    | Task                                                    | Priority | Estimate | Actual | Status |
| ---- | ------------------------------------------------------- | -------- | -------- | ------ | ------ |
| 7.A1 | Cloudflare rate limiting rule on `/api/auth/` (no code) | Could    | 0.5 h    |        | to do  |

Rules until 7.D:

- Auth features are frozen: no new login, 2FA or account flows in this app; they belong to sesame. Only fixes and security patches.
- Keep the gap short: release 7.C on migration day (sesame task 41) and do 7.D one week later.

### 7.A1

Security → WAF → Rate limiting rules; check what the free plan allows. It covers the email flood and the CPU load.

## 7.B — Account export for sesame

The rules are in sesame's migration plan (`docs/migracao.md` in the sesame repository, sesame task 37). If the two documents disagree, that plan wins.

| #    | Task                                                              | Priority | Estimate | Actual | Status |
| ---- | ----------------------------------------------------------------- | -------- | -------- | ------ | ------ |
| 7.B1 | `export_accounts` management command, with tests (sesame task 38) | Must     | 4 h      |        | to do  |
| 7.B2 | Rehearsal with a restored backup (sesame task 40)                 | Must     | 2.5 h    |        | to do  |

These hours are the ones in sesame's plan and are counted there.

Already agreed (December 31, 2026):

- Export fields: `email`, `username`, `password` (the hash, as it is) and `date_joined`. Not exported: `id`, `is_staff`, `is_superuser`, `last_login`, `first_name` and `last_name`.
- To keep passwords from diverging, the export, the import and the 7.C release happen on the same day, with this app stopped.

### 7.B1

- One account per line (JSON), written to a path given as an argument, outside the repository, with `600` permissions.
- Only active accounts with a usable password.
- Stops without writing anything if two emails are equal ignoring case.
- Prints only counts and ids. Never emails, names or hashes, not even in errors.
- The tests use fake data only.

### 7.B2

In throwaway containers, never against production, and with this app unable to send emails.

## 7.C — This app as an OIDC client

Built and tested in development before migration day, but released only on that day. Recipe: `docs/clientes.md` in the sesame repository.

| #     | Task                                                                            | Priority | Estimate | Actual | Status |
| ----- | ------------------------------------------------------------------------------- | -------- | -------- | ------ | ------ |
| 7.C1  | Decision: how the React app is authenticated after the OIDC login               | Must     | 1 h      |        | to do  |
| 7.C2  | Decision: which name the app shows                                              | Must     | 0.5 h    |        | to do  |
| 7.C3  | Decision: how a new person gets access after 7.D                                | Must     | 0.5 h    |        | to do  |
| 7.C4  | Read the recipe and register this app as a client in the development sesame     | Must     | 1.5 h    |        | to do  |
| 7.C5  | Backend: allauth `socialaccount` with the `openid_connect` provider, with tests | Must     | 3.5 h    |        | to do  |
| 7.C6  | Backend: start this app's session after the OIDC login, with tests              | Must     | 3 h      |        | to do  |
| 7.C7  | Link existing accounts by verified email, then by `sub`, with tests             | Must     | 2 h      |        | to do  |
| 7.C8  | Frontend: "Sign in with sesame" and "Manage account" link                       | Must     | 2 h      |        | to do  |
| 7.C9  | Logout marker and `prompt=login` on the next login, with tests                  | Must     | 2 h      |        | to do  |
| 7.C10 | Frontend: remove the old account pages                                          | Must     | 2 h      |        | to do  |
| 7.C11 | Local superuser for emergencies                                                 | Must     | 1 h      |        | to do  |
| 7.C12 | Production: client in the production sesame and secrets                         | Must     | 1.5 h    |        | to do  |

Rule: keep the old login endpoints and their tables until 7.D. Going back to the previous version depends on them.

### 7.C1

Goes to the decisions log. Recommended: the backend handles the OIDC redirect and then issues the existing JWT cookies, so the React app and the API stay unchanged. Alternative: move the API to Django sessions, as Ticktask does.

### 7.C2

sesame sends the old username as the `name` claim. Usernames are unique here but names are not in sesame, so writing the claim into `username` can fail. Recommended: store it in `first_name` and show that.

### 7.C3

With sesame, someone without a local account cannot enter.

### 7.C4

Confidential client, with the exact redirect URI.

### 7.C5

- PKCE enabled, and the same allauth version as sesame.
- Client ID and secret come from the environment (Komodo), never from the repository.
- No automatic account creation for unknown people.

### 7.C6

The estimate assumes the recommended option in 7.C1 (JWT cookies). Review it if the decision is to move to sessions.

### 7.C7

By verified email on the first login, then by the OIDC `sub` from then on. The email never links an account that already has a `sub`.

### 7.C9

Logout only ends this app's session and leaves a marker (a cookie of this app): the next login sends `prompt=login`, so sesame asks for the password or the second factor again, while the other apps stay signed in.

### 7.C10

Register, email verification, login code, forgot password and email change pages.

### 7.C11

For when sesame is down. Its email must not exist in sesame: the first login through sesame deletes the local password of the account it links to.

### 7.C12

Secrets in the password manager and in Komodo.

## Migration day (sesame task 41)

Estimate: 1.5 h, counted in sesame's plan. This part stays as a checklist, because the steps are followed in order on the day.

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

| #    | Task                                                                | Priority | Estimate | Actual | Status |
| ---- | ------------------------------------------------------------------- | -------- | -------- | ------ | ------ |
| 7.D1 | Remove the local auth code, its tables and its tests                | Must     | 3 h      |        | to do  |
| 7.D2 | Remove `djangorestframework-simplejwt`, only if 7.C1 chose sessions | Must     | 0.5 h    |        | to do  |
| 7.D3 | Update the docs and the deployment environment variables            | Must     | 1 h      |        | to do  |

### 7.D1

Endpoints, views, serializers, `LoginChallenge` and `EmailChangeRequest` (with migrations). Keep `User`: it owns all the data.

## Phase 7 Completion Criteria

- Every active user signs in through sesame with their old password, without a reset. Whoever already had a sesame account uses the sesame password.
- This app has no sign-up, login code, password reset or email change of its own.
- The emergency superuser works with sesame down.
- Backend and frontend tests, lint and the build pass; released through the normal deploy.
