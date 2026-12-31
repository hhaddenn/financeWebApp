# FinanceWebApp — Development Roadmap

**Last updated:** December 31, 2026  
**Repository:** https://github.com/hhaddenn/financeWebApp  
**Development approach:** Senior Developer mentoring a Junior Developer

This file is the index. Each phase has its own file in [`roadmap/`](roadmap/) with its tasks, findings and history.

---

## Phases

| Phase | Topic                                      | Status                                                  | File                                                                   |
| ----- | ------------------------------------------ | ------------------------------------------------------- | ---------------------------------------------------------------------- |
| 1     | Initial bug fixes                          | Complete                                                | [phase-1-bug-fixes.md](roadmap/phase-1-bug-fixes.md)                   |
| 2     | User experience and preferences            | Complete                                                | [phase-2-ux-preferences.md](roadmap/phase-2-ux-preferences.md)         |
| 3     | Dashboard and UX improvements              | Complete                                                | [phase-3-dashboard-ux.md](roadmap/phase-3-dashboard-ux.md)             |
| 4     | Infrastructure, deployment and backups     | Reopened for 4.5: cutover done, observation and cleanup | [phase-4-infrastructure.md](roadmap/phase-4-infrastructure.md)         |
| 5     | Code quality, refactoring and optimization | In progress, paused while Phase 7 runs                  | [phase-5-code-quality.md](roadmap/phase-5-code-quality.md)             |
| 7     | Shared accounts through sesame (OIDC)      | Next: 7.B can start, sesame is in production            | [phase-7-shared-accounts.md](roadmap/phase-7-shared-accounts.md)       |
| 8     | Monitoring and off-site backups            | Planned, after the migration; runs before 6             | [phase-8-monitoring-backups.md](roadmap/phase-8-monitoring-backups.md) |
| 6     | Budgets, reports, CSV/Excel, vehicles      | Future (backlog)                                        | [phase-6-new-features.md](roadmap/phase-6-new-features.md)             |

Also: [Development workflow](roadmap/workflow.md) (rules for every phase) and [Decisions log](roadmap/decisions-log.md).

---

## Current position

**Completed:** Phases 1–3. Phase 4 was complete, then reopened for 4.5 (single-Stack cutover done October 30, 2026; observation and cleanup remain).  
**Current:** Phase 5 — Code Quality, Refactoring, and Optimization (5.A complete, formatting rollout done), paused while Phase 7 runs  
**Next:** Phase 7 — Shared Accounts through sesame (approved December 4, 2026, before Phase 6). Sign-up, login, 2FA and password recovery move to sesame, my own OpenID Connect provider for all my apps.  
**Then:** Phase 8 — Monitoring and Off-Site Backups, after the account migration  
**Future:** Phase 6 — Budgets, Monthly Reports, CSV/Excel, and Vehicle Management

**Immediate next action:** 7.B: the `export_accounts` management command (sesame task 38).

**When Phase 5 resumes:** 5.C: the `check_translations` script is complete (missing keys, seeded categories, `--fix` with Argos, `--language` for new files). Next 5.C item: support new languages in the app (one shared list of languages instead of `pt`/`en` hard-coded in the backend and about 20 frontend files).

**Roadmap rule:** Do not reopen completed phases or begin Phase 6 until the relevant work is explicitly approved.

---

## Open items

| Phase | Item                                                                        | When                                 |
| ----- | --------------------------------------------------------------------------- | ------------------------------------ |
| 4.5   | Verify the first nightly run on the Stack worker (`financewebapp-celery-1`) | October 31, 2026                     |
| 4.5   | Find out why Komodo recreated `db` and `redis` during the deploy            | When the deploy log is read          |
| 4.5   | Confirm whether "Update available" runs the pre-deploy                      | Next release                         |
| 4.5   | Host cleanup, cleanup PR and new `docs/deployment-rollback.md`              | After a few days of observation      |
| 5     | 5.C: support new languages in the app (shared language list)                | When Phase 5 resumes                 |
| 7     | 7.A: optional Cloudflare rate limiting rule on `/api/auth/` (no code)       | When convenient                      |
| 7     | 7.B: `export_accounts` command (sesame task 38)                             | Next code task                       |
| 7     | 7.C: this app as an OIDC client                                             | Ready before migration day           |
| 7     | Migration day, with the 7.C release (sesame task 41)                        | After the rehearsal (sesame task 40) |
| 7     | 7.D: remove the old login                                                   | One week after migration day         |
| 8     | 8.A–8.C: uptime alert, background task alert, off-site backups              | After migration day                  |

The details and checkboxes for each item live in the phase file.
