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

## Estimates

Same method as [Phase 7](phase-7-shared-accounts.md#estimates). sesame did the same work in 1 h for the uptime alert (36) and 1 h for the off-site backups (36b). The totals here are higher because this app also has Celery, media files, checksums to add and its own backup scripts, and because small tasks are rounded up.

| Part      | Estimate  |
| --------- | --------- |
| 8.A       | 2 h       |
| 8.B       | 3 h       |
| 8.C       | 4.5 h     |
| **Total** | **9.5 h** |

## 8.A — Uptime alert

| #    | Task                                                           | Priority | Estimate | Actual | Status |
| ---- | -------------------------------------------------------------- | -------- | -------- | ------ | ------ |
| 8.A1 | `/health/ready/` endpoint that checks the database, with tests | Must     | 1 h      |        | to do  |
| 8.A2 | UptimeRobot monitors for the API and the frontend              | Must     | 0.5 h    |        | to do  |
| 8.A3 | Test the alert and document what to do when it arrives         | Must     | 0.5 h    |        | to do  |

### 8.A1

- Runs `SELECT 1` and answers `503` when the database does not respond. No details in the response, because it is public.
- The container healthcheck stays on `/health/`, so a database failure does not mark the backend as unhealthy.

### 8.A2

Every 5 minutes: `/health/ready/` on the API host, and the frontend host.

### 8.A3

Stop the database for a few minutes at a quiet hour (production step, needs approval), and confirm both emails: down and back up.

## 8.B — Background task alert

| #    | Task                                                           | Priority | Estimate | Actual | Status |
| ---- | -------------------------------------------------------------- | -------- | -------- | ------ | ------ |
| 8.B1 | The daily Celery tasks ping healthchecks.io, with tests        | Must     | 2 h      |        | to do  |
| 8.B2 | Create the check, set the URL in production and test the alert | Must     | 1 h      |        | to do  |

### 8.B1

- The tasks ping when they finish well. A day without a ping sends an email. This covers Beat, the worker and Redis at once.
- The ping URL comes from the environment and is optional (development and CI have none). A failed ping never fails the task.

## 8.C — Encrypted off-site backups

| #    | Task                                                                      | Priority | Estimate | Actual | Status |
| ---- | ------------------------------------------------------------------------- | -------- | -------- | ------ | ------ |
| 8.C1 | R2 bucket, credential and `age` key pair, separate from sesame            | Must     | 0.5 h    |        | to do  |
| 8.C2 | Encrypt and upload the database dump and the media after the local backup | Must     | 1 h      |        | to do  |
| 8.C3 | healthchecks.io alert for a missing backup, tested                        | Must     | 0.5 h    |        | to do  |
| 8.C4 | SHA-256 checksums in `scripts/backup.sh`                                  | Should   | 0.5 h    |        | to do  |
| 8.C5 | Test a restore using only what is outside the Pi                          | Must     | 1 h      |        | to do  |
| 8.C6 | Document the restore                                                      | Must     | 1 h      |        | to do  |

### 8.C1

- Own bucket (European Union, no public access) and own R2 credential limited to that bucket.
- The private key lives only in the password manager: never on the Pi, in Komodo, in R2 or in the repository.
- Bucket lock of 30 days, so that not even the Pi's credential can delete a copy, and a lifecycle rule that removes copies after that. Check the expected size against the R2 free plan.

### 8.C2

Encrypted with `age` and uploaded to Cloudflare R2. The local backup and its 14 days stay as they are, and a failed upload never removes the local copy.

### 8.C3

Alerts when a day passes without a backup made **and** uploaded.

### 8.C4

The README says that backups have checksums, but only the older `ops/backup-db.sh` creates them. Remove that script if nothing uses it.

### 8.C5

R2 copy and password manager only, in a throwaway PostgreSQL. Compare the row counts with production.

### 8.C6

Including after losing the Pi, and which secrets it needs.

## Out of scope

Dashboards, metrics and log collection (Prometheus, Grafana, Sentry). They cost memory on the Pi and are not needed for an app with a few users.

## Phase 8 Completion Criteria

- Stopping the database, the background tasks or the backup each sends an email, and each alert was tested.
- A copy of every daily backup exists outside the Pi, encrypted.
- A restore from the off-site copy alone was tested and documented.
