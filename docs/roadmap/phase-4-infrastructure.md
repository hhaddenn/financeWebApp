# PHASE 4 — Infrastructure, Deployment, and Backups

**Status: REOPENED (limited scope, October 28, 2026) — see 4.5**

## Objective

Improve production reliability, deployment safety, container management, and recoverability.

## 4.1 — PostgreSQL and Media Backups

### Backup Creation

- [x] Implement a version-controlled PostgreSQL backup script.
- [x] Generate PostgreSQL custom-format database dumps.
- [x] Archive application media.
- [x] Validate the generated backup archives.
- [x] Use persistent local backup storage.

### Backup Recovery

- [x] Verify PostgreSQL backup structure.
- [x] Verify media archive structure.
- [x] Perform an isolated database restoration.
- [x] Successfully restore 25 PostgreSQL tables.

### Backup Automation

- [x] Implement the Docker-based backup executor.
- [x] Integrate backups with a systemd service.
- [x] Install a daily systemd timer.
- [x] Configure a daily schedule at 03:15 with up to 15 minutes of randomized delay.
- [x] Configure 14-day retention.
- [x] Execute the backup successfully through systemd.
- [x] Confirm systemd execution status `success` and exit code `0`.

### Storage Decision

- [x] Keep backup archives on the Raspberry Pi.
- [x] Store credentials and private server configuration outside Git.
- [x] Close the backup task.

**Explicit decision:** No off-device backup storage is planned. Replaced on December 31, 2026: see [Phase 8](phase-8-monitoring-backups.md).

## 4.2 — Docker, Volumes, Security, and Komodo

- [x] Review production Docker architecture.
- [x] Confirm persistent PostgreSQL storage.
- [x] Confirm persistent application media storage.
- [x] Review relevant container dependencies.
- [x] Review Komodo deployment organization.
- [x] Separate version-controlled configuration from private production configuration.
- [x] Ensure backup operations do not recreate the active database and Redis services.
- [x] Establish a version-controlled production deployment repository.
- [x] Use immutable commit-specific application image references for the release mechanism.

## 4.3 — Blue-Green Deployment and Reduced Downtime

### Image Publishing

- [x] Use GitHub Actions for container image builds.
- [x] Publish application images to GitHub Container Registry.
- [x] Support version-specific image selection.

### Blue-Green Architecture

- [x] Implement separate Blue and Green application slots.
- [x] Maintain persistent active-slot state.
- [x] Prepare the inactive slot before routing traffic to it.
- [x] Integrate routing through Caddy.
- [x] Integrate external access through Cloudflare Tunnel.
- [x] Implement deployment readiness checks.
- [x] Implement controlled traffic switching.
- [x] Perform a successful real Blue-Green release.

### Komodo Integration

- [x] Configure the `FinanceWebApp - BlueGreen` Action.
- [x] Connect deployment execution to the version-controlled release scripts.
- [x] Use an intentionally manual production deployment trigger.

**Important distinction:** GitHub Actions automates image building and publishing. The Komodo production deployment Action is manually triggered; the entire production rollout is not an unattended deployment pipeline.

### Deployment Safety

- [x] Design mechanisms to preserve the previous deployment slot.
- [x] Perform rollback-related simulations.
- [x] Avoid unnecessary traffic switching when the deployment images have not changed.

### Remaining technical caveats

The following were included in the original Phase 4 planning but should not be represented as fully proven:

- Production rollback during a real failed deployment has not been conclusively exercised.
- All possible zero-downtime scenarios have not been experimentally demonstrated.
- Graceful shutdown behavior has not been independently confirmed across all services.
- Database migration compatibility must still be considered whenever schema-changing releases are introduced.

These are known operational considerations, not permission to reopen the completed phase automatically.

## 4.4 — Monitoring and Recovery

Original scope:

- Application and service monitoring.
- Health checks.
- Alerts.
- Failure recovery mechanisms.

Established infrastructure includes health/readiness checks, container status visibility, and deployment recovery mechanisms.

A comprehensive alerting implementation was not independently verified.

**Phase 4 is nevertheless accepted as complete.** Additional monitoring and alerting improvements require a separate decision if they become necessary.

## 4.5 — Reopened items (October 28, 2026)

Reopened by explicit decision after the first Blue-Green release of Phase 5 (`d82b79c`) failed before starting. Scope is limited to the items below; the rest of Phase 4 stays closed.

- **P4-1 — Confirmed defect: the release runner image is not reproducible.** The Komodo Action runs `financewebapp-bg-runner:local`, an image built manually on the host from `deploy/bluegreen/Dockerfile.runner`. No script or document builds it. Because the Action runs it with `--rm`, no container keeps it in use, so an image prune removes it. The Action then fails with exit code 125 before any change is made. Fixed manually on October 28, 2026 by rebuilding the image.
    - [x] Make the Action rebuild the runner image before every run (Komodo Action updated and verified on October 28, 2026).
    - [ ] Document the runner image build.
- **P4-2 — Significant risk: rollback documentation describes the legacy deployment.** `docs/deployment-rollback.md` documents the `docker-compose.prod.yml` flow. `switch-traffic.sh` rolls the proxy back automatically when a switch is not confirmed, but there is no documented procedure to return traffic to the previous slot after a successful switch when the new version misbehaves.
    - [ ] Document and rehearse a manual Blue-Green rollback to the previous slot.
- **P4-4 — Confirmed defect: a no-op release overwrites the rollback slot.** `release.sh` runs `deploy-inactive.sh` (pull and `up -d` of the inactive slot) before checking whether `main` is already in production. Running the Action without a new release therefore replaces the previous version in the inactive slot with the current one. Traffic is not affected. Observed on October 28, 2026: green went from `7641d16` to `d82b79c` while blue stayed active.
    - [ ] Move the "already in production" check before `deploy-inactive.sh` (only if Blue-Green is kept, see P4-3).
- **P4-5 — Fixed (October 30, 2026). Was a confirmed defect (high priority): Celery Beat was not running in production.** Found October 29, 2026. Since the cutover, Beat runs as the `celery-beat` service of the Komodo Stack. No Beat container exists, and the workers run without `-B`, so the daily `process_recurring_transactions_task` and `process_due_transactions_task` are never sent. Both functions catch up on missed dates, so no data is lost once Beat runs again. Fix before the cutover, as a separate step.
    - Root cause: the host clone used by the production stack is still at `abfb1b5` (PR #16, October 6, 2026). `celery-beat` was added to `docker-compose.prod.yml` the next day (`41eb154`), so Beat has never run in production. The same stale file also lacks the `init` and `backup` services. Lesson for P4-3: the Stack must take its Compose file from Git (`main`), not from a manually updated clone.
    - [x] Measure the backlog (read-only): 4 recurring transactions and 1 scheduled transaction due on October 29, 2026.
    - [x] Start `celery-beat` from the production stack, pinned to the image in production. Started on October 29, 2026 at 17:27 UTC with image `d82b79c`, temporarily outside Komodo: compose file from the deployment repo, project `financewebapp`. The single Stack takes it over at cutover.
    - [x] Verify the next scheduled run (00:05 and 00:10 UTC) in the worker logs. On October 30, 2026, Beat sent both tasks at 00:05 and 00:10 UTC and the worker reported `succeeded` for both.
    - [x] Find out when and why Beat disappeared, so the cutover does not repeat it. Beat never ran in production. The Komodo Stack `financewebapp` uses "files on server" from the stale clone, with no pre-deploy. Blue-Green releases ran from a separate deployment repo, so nothing updated that clone after `abfb1b5`.
- **P4-3 — Decided October 28, 2026: replace Blue-Green with a single Komodo Stack.** The app is used by the owner and a few friends, so a few seconds of downtime during a planned release is acceptable. Blue-Green (about 1,600 lines of shell and Compose files) produced two operational defects (P4-1, P4-4) on its first Phase 5 release. Target: `docker-compose.prod.yml` as the only application stack, deployed from Komodo with its Compose file taken from Git, with `latest` for normal releases, a SHA tag for rollback, pre-deploy backups and healthchecks. P4-4 will not be fixed; P4-2 is replaced by the new rollback procedure.
    - [x] Confirm the current production topology on the host (read-only, October 29, 2026):
        - Cloudflare Tunnel (ingress managed in the dashboard): `finance.hugo-hadden.com` → `localhost:9080` and `financeapi.hugo-hadden.com` → `localhost:9000`, both served by the Blue-Green Caddy proxy, with the blue slot active (`d82b79c`). The local `/etc/cloudflared/config.yml` is stale and not used for these hostnames.
        - Shared `db` and `redis` from the `financewebapp` project; Celery worker in `financewebapp-live-worker` (`d82b79c`); Beat started manually (see P4-5).
        - The legacy `backend` (8000) and `frontend` (8080) of the Komodo Stack still run on an old `latest`, but no hostname routes to them.
        - Also running: the green staging project and `financewebapp-migration-db`, both outside the production path.
        - Daily backup: systemd timer, using the up-to-date deployment repo.
    - [x] Write and review the cutover plan, including its own rollback (October 29, 2026):
        1. PR: `prepare-deploy.sh` accepts `latest` or a full SHA (rollback requires a SHA) and logs each image's revision label after the pull; `docker-build.yml` adds the `org.opencontainers.image.revision` label; `docker-compose.prod.yml` reads the secrets file from `${FINANCEAPP_ENV_FILE:-./backend/.env}`.
        2. Komodo (revised October 29, 2026): keep "Files on Server" with the original host clone `/home/pi/Desktop/financeWebApp` as Run Directory, which already holds `backend/.env` (gitignored), so `FINANCEAPP_ENV_FILE` stays unset. Set the project name explicitly to `financewebapp` (otherwise Compose creates new, empty volumes). Pre-deploy: `git -c safe.directory=/home/pi/Desktop/financeWebApp pull --ff-only && chown -R 1000:1000 /home/pi/Desktop/financeWebApp && sh scripts/prepare-deploy.sh`. Periphery runs as root inside a container that only mounts `/home/pi/Desktop`, so the pull runs as root; `chown` returns the clone to `pi`. The clone's remote was changed from SSH to the public HTTPS URL, and a dry-run fetch from the Periphery container succeeded.
        3. Deploy the Stack: it replaces the unused legacy `backend` (8000) and `frontend` (8080) and adds `celery` and `celery-beat`. Check `127.0.0.1:8000/health/` and `127.0.0.1:8080` on the host.
        4. Cloudflare dashboard: point `finance` to `localhost:8080` and `financeapi` to `localhost:8000`. Rollback: point them back to 9080/9000 while the blue slot still runs.
        5. Stop (not remove) `live-worker`, the slots and the Caddy proxy; observe for a few days.
        6. Cleanup PR and new `docs/deployment-rollback.md`.
    - [x] Step 1 merged (PR with `prepare-deploy.sh`, `docker-build.yml` and `docker-compose.prod.yml`) as `d80c03c` on October 29, 2026. Both published `latest` images carry `org.opencontainers.image.revision=d80c03c…` (checked in the registry). Known limitation: frontend images built before `d80c03c` inherit the NGINX base image's own `revision` label, so `show_revision` shows the upstream NGINX commit for them instead of a warning. On rollback, the SHA tag is the reliable version.
    - [x] First Stack deploy attempt (October 29, 2026, evening) stopped safely in `init`: `collectstatic` got `Permission denied`, because `financewebapp_static_data` was owned by root (written by the old root image) and the current image runs as UID 10001. `compose up` did not run, and the app containers were untouched. Redis was recreated by the `init` dependency, because it gained a healthcheck, and came back healthy. The blue slot and the legacy project share the same media and static volumes. The media volume held no uploaded files, only empty directories copied from the `postgres:17-alpine` image.
    - [x] Ownership migration (October 30, 2026), following `docs/deployment-rollback.md`: `chown -R 10001:10001` on `financewebapp_static_data` and `financewebapp_media_data` only. `scripts/audit-volume-ownership.sh` reports OK for both, and the blue slot stayed healthy.
    - [x] Execute the cutover (October 30, 2026). Second Stack deploy succeeded at 09:49 UTC:
        - Pre-deploy: pull "already up to date", validated backup, both image revisions `d80c03c`, no migrations to apply, 157 static files collected. The backend is healthy.
        - Before switching, the new backend matched the blue slot: identical environment (compared by value hashes), `200` on `/health/` with the API host, and the same CORS preflight response.
        - Cloudflare ingress switched: `financeapi` → `localhost:8000`, `finance` → `localhost:8080`. The public `Last-Modified` of `index.html` matches the Stack frontend. The owner confirmed in the app that data and navigation work.
        - Unexpected: Komodo recreated `db` and `redis` during `compose up`, although host-side dry-runs showed them as `Running`. Data was intact (same `financewebapp_postgres_data` volume, row counts unchanged). The cause is still open: a different Compose version is ruled out (5.5.1 on the host, 5.5.0 in Periphery, same hash).
    - [ ] Find out why Komodo recreated `db` and `redis` (check the `compose up` command in the Komodo deploy log). Until then, a dry-run on the host does not predict a Komodo deploy.
    - [ ] Confirm whether "Update available" after Check runs the pre-deploy. If it does not, the release flow is Check, then Deploy.
    - [x] Stop `live-worker` (October 30, 2026, after the Stack worker reported `ready`; the container is kept, `Exited (0)`).
    - [ ] Verify the first nightly run on the Stack worker (`financewebapp-celery-1`) on October 31, 2026.
    - [ ] Keep the blue and green slots and the Caddy proxy running for a few days, so that rollback is switching Cloudflare back to 9080/9000; do not run the Blue-Green Action meanwhile. Then remove them.
    - [ ] Remove `deploy/bluegreen/`, the Komodo Action and related files in a separate PR; update `docs/deployment-rollback.md`.
    - [ ] Host cleanup, in this order, after the observation period: point `FINANCEAPP_REPO_DIR` in `/etc/financewebapp/backup.conf` to `/home/pi/Desktop/financeWebApp` and confirm one backup run; remove the stopped Blue-Green projects (`bg-blue`, `bg-green`, `live-worker`, `switch-proxy`) and the Blue-Green state directory; delete the Komodo Actions "FinanceWebApp - BlueGreen" and "FinanceWebApp - Daily Backup" and the Repo "FinanceWebApp_-_Deployment_Scripts"; remove `/home/pi/Desktop/financeWebApp-deployment-repo`. Separately decide on the green staging project and `financewebapp-migration-db`.
