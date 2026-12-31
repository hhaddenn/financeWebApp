# PHASE 8 — Monitoring and Off-Site Backups

**Status: PLANNED — added December 31, 2026. Starts after migration day (Phase 7) and runs before Phase 6. It can use the week between migration day and 7.D, but must not delay 7.D.**

## Objective

Know when something stops working without having to look, and survive losing the Raspberry Pi. Same approach as sesame (its tasks 36 and 36b), so both apps are operated the same way.

## Why

- **Nobody is told when the app is down.** `/health/` only says that the process is alive: it answers `ok` even with PostgreSQL down.
- **Background tasks can stop silently.** Celery Beat was missing in production for about three weeks before anyone noticed (P4-5).
- **Backups live on the same SD card as the database.** If the card or the Pi dies, every user's financial history is lost. This replaces the Phase 4 decision to keep backups only on the Pi.

## Dependencies

- Migration day (Phase 7) done.
- The 4.5 host cleanup step that changes `FINANCEAPP_REPO_DIR`, before 8.C: the backup must run from the clone that stays.
- Accounts that already exist for sesame: UptimeRobot, healthchecks.io and Cloudflare R2.

## 8.A — Uptime alert

- [ ] Add `/health/ready/`: runs `SELECT 1` and answers `503` when the database does not respond, with tests. No details in the response, because it is public.
- [ ] Keep the container healthcheck on `/health/`, so a database failure does not mark the backend as unhealthy.
- [ ] UptimeRobot monitors, every 5 minutes: `/health/ready/` on the API host, and the frontend host.
- [ ] Test the alert by stopping the database for a few minutes at a quiet hour (production step, needs approval), and confirm both emails: down and back up.
- [ ] Document what to do when an alert arrives.

## 8.B — Background task alert

- [ ] The daily Celery tasks ping healthchecks.io when they finish well. A day without a ping sends an email. This covers Beat, the worker and Redis at once.
- [ ] The ping URL comes from the environment and is optional (development and CI have none). A failed ping never fails the task. With tests.

## 8.C — Encrypted off-site backups

- [ ] After the local backup, encrypt the database dump and the media archive with `age` and upload them to Cloudflare R2. The local backup and its 14 days stay as they are, and a failed upload never removes the local copy.
- [ ] Separate from sesame: own bucket (European Union, no public access), own R2 credential limited to that bucket, own `age` key pair.
- [ ] The private key lives only in the password manager: never on the Pi, in Komodo, in R2 or in the repository.
- [ ] Bucket lock of 30 days, so that not even the Pi's credential can delete a copy, and a lifecycle rule that removes copies after that. Check the expected size against the R2 free plan.
- [ ] healthchecks.io alert when a day passes without a backup made **and** uploaded.
- [ ] Add SHA-256 checksums to `scripts/backup.sh`. The README says that backups have them, but only the older `ops/backup-db.sh` creates them. Remove that script if nothing uses it.
- [ ] Test a restore using only what is outside the Pi (R2 copy and password manager), in a throwaway PostgreSQL, and compare the row counts with production.
- [ ] Document the restore, including after losing the Pi, and which secrets it needs.

## Out of scope

Dashboards, metrics and log collection (Prometheus, Grafana, Sentry). They cost memory on the Pi and are not needed for an app with a few users.

## Phase 8 Completion Criteria

- Stopping the database, the background tasks or the backup each sends an email, and each alert was tested.
- A copy of every daily backup exists outside the Pi, encrypted.
- A restore from the off-site copy alone was tested and documented.
