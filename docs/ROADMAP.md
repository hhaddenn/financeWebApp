# FinanceWebApp — Development Roadmap

**Last updated:** December 4, 2026  
**Repository:** https://github.com/hhaddenn/financeWebApp  
**Development approach:** Senior Developer mentoring a Junior Developer

This file is the index. Each phase has its own file in [`roadmap/`](roadmap/) with its tasks, findings and history.

---

## Phases

| Phase | Topic                                      | Status                                                  | File                                                             |
| ----- | ------------------------------------------ | ------------------------------------------------------- | ---------------------------------------------------------------- |
| 1     | Initial bug fixes                          | Complete                                                | [phase-1-bug-fixes.md](roadmap/phase-1-bug-fixes.md)             |
| 2     | User experience and preferences            | Complete                                                | [phase-2-ux-preferences.md](roadmap/phase-2-ux-preferences.md)   |
| 3     | Dashboard and UX improvements              | Complete                                                | [phase-3-dashboard-ux.md](roadmap/phase-3-dashboard-ux.md)       |
| 4     | Infrastructure, deployment and backups     | Reopened for 4.5: cutover done, observation and cleanup | [phase-4-infrastructure.md](roadmap/phase-4-infrastructure.md)   |
| 5     | Code quality, refactoring and optimization | In progress                                             | [phase-5-code-quality.md](roadmap/phase-5-code-quality.md)       |
| 7     | Shared accounts through sesame (OIDC)      | Next: 7.A now, 7.C waits for sesame; runs before 6      | [phase-7-shared-accounts.md](roadmap/phase-7-shared-accounts.md) |
| 6     | Budgets, reports, CSV/Excel, vehicles      | Future (backlog)                                        | [phase-6-new-features.md](roadmap/phase-6-new-features.md)       |

Also: [Development workflow](roadmap/workflow.md) (rules for every phase) and [Decisions log](roadmap/decisions-log.md).

---

## Current position

**Completed:** Phases 1–3. Phase 4 was complete, then reopened for 4.5 (single-Stack cutover done October 30, 2026; observation and cleanup remain).  
**Current:** Phase 5 — Code Quality, Refactoring, and Optimization (5.A complete, formatting rollout done)  
**Next:** Phase 7 — Shared Accounts through sesame (approved December 4, 2026, before Phase 6). Sign-up, login, 2FA and password recovery move to sesame, my own OpenID Connect provider for all my apps.  
**Future:** Phase 6 — Budgets, Monthly Reports, CSV/Excel, and Vehicle Management

**Immediate next action:** 7.A: rate-limit the auth endpoints (none today) and freeze new auth features. Then 5.C continues while 7.C waits for sesame to be in production.

**After 7.A:** 5.C: the `check_translations` script is complete (missing keys, seeded categories, `--fix` with Argos, `--language` for new files). Next 5.C item: support new languages in the app (one shared list of languages instead of `pt`/`en` hard-coded in the backend and about 20 frontend files).

**Roadmap rule:** Do not reopen completed phases or begin Phase 6 until the relevant work is explicitly approved.

---

## Open items

| Phase | Item                                                                        | When                            |
| ----- | --------------------------------------------------------------------------- | ------------------------------- |
| 4.5   | Verify the first nightly run on the Stack worker (`financewebapp-celery-1`) | October 31, 2026                |
| 4.5   | Find out why Komodo recreated `db` and `redis` during the deploy            | When the deploy log is read     |
| 4.5   | Confirm whether "Update available" runs the pre-deploy                      | Next release                    |
| 4.5   | Host cleanup, cleanup PR and new `docs/deployment-rollback.md`              | After a few days of observation |
| 7     | 7.A: rate-limit the auth endpoints and freeze new auth features             | Next code task                  |
| 5     | 5.C: support new languages in the app (shared language list)                | After 7.A                       |
| 7     | 7.B–7.D: account export, OIDC client, cleanup                               | When sesame is in production    |

The details and checkboxes for each item live in the phase file.
