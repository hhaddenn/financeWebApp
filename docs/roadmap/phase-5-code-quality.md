# PHASE 5 — Code Quality, Refactoring, and Optimization

**Status: IN PROGRESS — 5.A audit started October 28, 2026**

## Objective

Improve maintainability, code quality, architectural consistency, translation workflows, and performance without introducing major new functionality or destabilizing production.

This phase should help the Junior Developer understand how a Senior Developer reviews, refactors, and optimizes a real application.

## 5.A — Codebase Audit

**Status: Complete (first pass) — separation of concerns continues during 5.B and 5.D**

- [x] Review backend organization and architecture (first pass).
- [x] Review frontend organization and architecture (first pass).
- [x] Identify unnecessary code duplication.
- [x] Identify overly complex functions.
- [x] Identify components with excessive responsibilities.
- [ ] Evaluate separation of concerns (continues during 5.B and 5.D).
- [x] Review existing tests.
- [x] Identify maintenance and security risks.
- [x] Prioritize issues according to practical impact.
- [x] Establish a reasonable implementation order.
- [x] Record the backend test baseline (local dev PostgreSQL container).

**Deliverable:** A prioritized list of concrete, repository-specific improvements.

Avoid speculative refactoring and large rewrites without evidence.

### Audit baseline (October 28, 2026, local development machine, `test` at `4a53e1f`)

| Check                                                  | Result                                                                                                                                                                                                                         |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Frontend lint (`npm run lint`, oxlint)                 | Pass, no diagnostics                                                                                                                                                                                                           |
| Frontend tests (`npm test`, Vitest)                    | 3 files, 8 tests, all passing                                                                                                                                                                                                  |
| Frontend build (`npm run build`)                       | Pass; one JS chunk of 1,239.09 kB (380.74 kB gzip), CSS 137.20 kB (21.92 kB gzip). After syncing the local `node_modules` with the lockfile and formatting: 1,237.14 kB (379.99 kB gzip); formatting itself adds about 0.02 kB |
| Backend lint (`ruff check backend`)                    | Not run locally: Ruff is not installed in the local virtualenv (CI pins 0.16.10)                                                                                                                                               |
| Backend tests (`python manage.py test`, dev container) | 82 tests across 8 modules, all passing (27.0 s); Django system check: no issues; no missing migrations                                                                                                                         |
| Line endings                                           | All tracked text files are LF (index and working tree); 0 CRLF files                                                                                                                                                           |

Largest hand-written source files (lines, excluding migrations):

| File                                                                            | Lines |
| ------------------------------------------------------------------------------- | ----- |
| `frontend/src/components/transactions/TransactionDialog.jsx`                    | 1,278 |
| `frontend/src/components/recurring-transactions/RecurringTransactionDialog.jsx` | 1,045 |
| `frontend/src/pages/Settings.jsx`                                               | 830   |
| `backend/finance/serializers.py`                                                | 808   |
| `frontend/src/components/transactions/TransactionsFilters.jsx`                  | 687   |
| `frontend/src/components/dashboard/section-cards.jsx`                           | 605   |
| `frontend/src/components/dashboard/data-table.jsx`                              | 518   |
| `backend/finance/views/auth.py`                                                 | 478   |
| `backend/finance/models.py`                                                     | 452   |

Indentation of tracked files (files indented with tabs only / spaces only / mixed):

| Type                                         | Tabs | Spaces | Mixed |
| -------------------------------------------- | ---- | ------ | ----- |
| Python (`.py`, includes 28 migrations)       | 12   | 47     | 2     |
| JavaScript/JSX (`.js`, `.jsx`, `.mjs`)       | 35   | 60     | 3     |
| JSON                                         | 2    | 5      | 0     |
| Shell scripts (includes `deploy/bluegreen/`) | 0    | 9      | 3     |
| YAML (must stay spaces)                      | 0    | 7      | 0     |

### Findings

#### Confirmed defects

- **D1 — Missing translation keys.** 25 keys used through literal `t("...")` calls do not exist in either `pt.js` or `en.js`. `t()` falls back to the key path, so users see raw text such as `transactions.saving`. Affected: `TransactionDialog.jsx` (validation messages, saving state), `RegisterForm.jsx`, `LoginForm.jsx`, `FeedbackDialog.jsx`, `section-cards.jsx` (account validation). Introduced together with the client-side validation in commit `bb194c1`. **Fixed October 30, 2026:** all 25 keys added to `en.js` and `pt.js`, written as user-facing messages. `locales.test.js` now fails when a literal `t("...")` key is missing.
- **D2 — Hardcoded English in the recurring transaction dialog.** `RecurringTransactionDialog.jsx` sets 9 English-only error messages (loading, validation, save), although matching keys already exist under `recurringTransactions.dialog.*`. Portuguese users see English errors. **Fixed October 30, 2026:** all 9 messages now use the existing `recurringTransactions.dialog.*` keys; `t` was added to the two affected `useEffect` dependency lists.
- **D3 — Locale parity.** `subcategories.Coffee` and `recurringTransactions.incomeExpenses` exist only in `en.js`. **Fixed October 30, 2026:** both keys added to `pt.js`, and `frontend/src/locales/locales.test.js` now fails when `pt` and `en` keys differ.

#### Significant risks

- **R1 — Duplicated dialog logic.** `TransactionDialog.jsx` and `RecurringTransactionDialog.jsx` (2,300+ lines together) repeat account loading and sorting, selection handlers, category menu handling and form setup almost verbatim; `CategoryIcon` is also duplicated in `Settings.jsx`. D2 shows the consequence: a fix in one dialog did not reach the other.
- **R2 — Thin frontend tests.** Only pure utilities are tested (payload builders, news translations). No tests cover dialog validation, `PreferencesContext` (`t()`, preference sync) or pages. Refactoring R1 without tests first is risky.
- **R3 — No automated translation check.** Nothing in CI detects missing keys or pt/en drift, which allowed D1. `check_translations` only covers database categories, downloads an Argos package on every run and parses the locale files with string search.
- **R4 — Single eager bundle.** `App.jsx` imports every route eagerly (public auth pages, dashboard charts, settings), producing one 1.24 MB chunk.
- **R5 — Known vulnerabilities in frontend dependencies.** `npm audit` (October 28, 2026) reports 7 advisories (3 low, 2 moderate, 2 high), including `zod` (high), which is not even imported (T2), and transitive `fast-uri` and `qs`. All report a non-breaking fix through `npm audit fix`. Pending decision: fix now or as part of the T2 cleanup.

#### Technical debt

- **T1 — Formatting is inconsistent with the tab decision.** `ruff.toml` already sets `[format] indent-style = "tab"`, but `ruff format` has never been applied to most files (see the table above). There is no `.editorconfig`, no `.gitattributes` and no JavaScript formatter. CI runs `ruff check` but not `ruff format --check`.
- **T2 — Unused frontend dependencies.** `@dnd-kit/*` (4 packages), `@tanstack/react-table`, `zod`, `react-icons` and `daisyui` (dev) have no imports in `src/`. `src/app/dashboard/data.json` is an unused template leftover.
- **T3 — Two `cn` helpers.** 31 `ui/` components use the `cn` package (shadcn's class merger); `LoginForm` and `RegisterForm` use a local `lib/utils.js` version without Tailwind conflict merging.
- **T4 — Large backend modules.** `serializers.py` (`TransactionSerializer` about 240 lines, `RecurringTransactionSerializer` about 165) and `views/auth.py` are candidates for review, not automatic splitting.
- **T5 — Dormant Budget code.** A `Budget` model, serializer and admin exist without views or URLs. It belongs to Phase 6 (#27) and stays untouched until then.
- **T6 — Outdated README.** It lists Nginx as part of the stack without explaining that Caddy routes traffic and Nginx only serves the built frontend inside its image.
- **T7 — Local tooling drift.** The local virtualenv uses Python 3.12 while CI uses 3.13, and Ruff is not installed locally.

#### Optional improvements

- **O1** — `newsTranslations.test.mjs` uses a different test file extension from the other `*.test.js` files.

## 5.B — #16: DRY, KISS, and SOLID Refactoring

**Status: Pending**

- [ ] Identify repeated business logic.
- [ ] Review repeated transaction and recurring transaction dialog logic.
- [ ] Extract reusable functions where beneficial.
- [ ] Extract reusable components or hooks where justified.
- [ ] Simplify complex conditional logic.
- [ ] Improve separation between business logic and presentation.
- [ ] Evaluate responsibilities in Django views, serializers, and services.
- [ ] Improve readability and testability.
- [ ] Add or update regression tests for modified behavior.

**Learning objectives:**

- Know when duplication is harmful.
- Understand when abstraction is appropriate.
- Apply Single Responsibility and other relevant SOLID principles.
- Avoid premature abstraction and unnecessary architectural layers.

## 5.C — #21: Internationalization Tooling

**Status: In progress**

- [x] Audit existing Portuguese and English translations.
- [x] Identify missing translation keys (D1–D3 fixed in `9830aa6`, `a1c3d90`).
- [ ] Identify unused translation keys.
- [ ] Review translation key naming conventions.
- [x] Improve translation organization: `pt.js`/`en.js` converted to `pt.json`/`en.json`, one file per language (`93dc542`).
- [x] Evaluate automated translation validation: `locales.test.js` checks pt/en parity and that literal `t()` keys exist.
- [ ] Improve translation maintenance workflows: `check_translations` reports missing keys against `en.json` (`93dc542`); `--fix` translates them with Argos (imported only with `--fix`, model downloaded only if missing) and writes them in `en.json` key order. Machine translations are reviewed in the diff before committing. It also reports categories and subcategories from `backend/finance/data/categories.json` (the seed file, not the database) that have no key in `en.json`. `--language <code>` creates a new language file translated from `en.json` (it refuses to overwrite an existing file and checks the Argos model before writing).
- [ ] Support new languages in the app. Adding a locale file is not enough; the language list is hard-coded in several places:
    - `backend/finance/models.py`: `UserSettings.language` choices (needs a migration) and the serializer `ChoiceField`;
    - `frontend/src/context/PreferencesContext.jsx`: `["pt", "en"]` in three places and the static `pt.json`/`en.json` imports;
    - `frontend/src/components/common/LanguageSwitcher.jsx`: fixed PT and EN buttons;
    - about 20 components with `language === "pt" ? "pt-PT" : "en-US"` for dates and numbers (and `date-fns` locales in two dialogs).
      One list of supported languages, used by both the backend and the frontend, should replace these.
    - [x] 8a: `frontend/src/locales/languages.js` lists the supported languages (`findLanguage`, `isSupportedLanguage`, `getLocale`); a test requires every locale file to be listed.
    - [x] 8b: `PreferencesContext` and `LanguageSwitcher` use the list (one button per language).
    - [x] 8c: components use `getLocale(language)` instead of `language === "pt" ? "pt-PT" : "en-US"` (21 places in 12 files; the chart's `en-GB` became `en-US`, which gives the same month and weekday names).
    - [ ] 8d: the `date-fns` locale (`pt`/`enUS`) in the transaction dialog and filters, and the chart's week letter (`"S"`/`"W"`), come from the language list or the locale files.
    - [ ] 8e: the backend has its own language list (model choices, serializer, migration), checked against the frontend list by a test.
    - Out of scope: news content has `*_pt` database fields; translating database content is a separate problem.
- [ ] Evaluate tooling only where it offers measurable benefits.
- [ ] Validate both supported languages after changes.

**Goal:** Make translations easier to maintain as the application grows.

## 5.D — React Architecture and State Management

**Status: Pending**

- [ ] Review current React component organization.
- [ ] Review Context API usage.
- [ ] Review local state managed by `useState`.
- [ ] Review side effects managed by `useEffect`.
- [ ] Review Axios/API integration.
- [ ] Evaluate the separation between server state and UI state.
- [ ] Improve consistency in React Hook usage.
- [ ] Review unnecessary re-rendering.
- [ ] Improve error and loading-state handling.
- [ ] Evaluate opportunities for reusable custom hooks.

### Evaluate TanStack Query

- [ ] Assess caching requirements.
- [ ] Assess background data synchronization.
- [ ] Assess query invalidation after CRUD operations.
- [ ] Compare benefits with the existing approach.
- [ ] Adopt only if justified.

### Evaluate Redux Toolkit

- [ ] Determine whether global state complexity warrants Redux.
- [ ] Prefer keeping existing Context-based state management if sufficient.

### Evaluate TanStack Table

- [ ] Review transaction-table requirements.
- [ ] Compare existing pagination, sorting, and filtering with potential library benefits.
- [ ] Migrate only if worthwhile.

### Evaluate TanStack Router

- [ ] Review existing routing.
- [ ] Identify actual limitations.
- [ ] Avoid migration without a clear benefit.

**Rule:** These libraries are evaluation candidates, not mandatory installations.

## 5.E — Frontend Performance and Bundle Optimization

**Status: Pending**

- [x] Measure the current production bundle (October 28, 2026: 1,239.09 kB JS, 380.74 kB gzip, single chunk).
- [ ] Identify oversized JavaScript chunks.
- [ ] Implement code splitting where appropriate.
- [ ] Evaluate React lazy loading.
- [ ] Reduce unnecessary eager imports.
- [ ] Review heavy dependencies.
- [ ] Review component rendering performance.
- [ ] Optimize data fetching where justified.
- [ ] Measure performance before and after significant changes.
- [ ] Validate that production functionality remains intact.

A previous build reported a JavaScript bundle of approximately 1.24 MB before gzip. The October 28, 2026 measurement confirms that the size has not changed.

## 5.F — Formatting, Conventions, and Documentation

**Status: In progress — formatting rollout done October 28, 2026**

- [x] Configure appropriate `.gitattributes` (`* text=auto eol=lf`, binary assets).
- [x] Standardize LF/CRLF handling across Windows and Linux (`.gitattributes` and `.editorconfig`).
- [x] Review Git line-ending configuration (no `core.autocrlf` set; `.gitattributes` takes precedence).
- [x] Avoid large diffs caused solely by formatting (one formatting commit, ignored by `git blame`).
- [ ] Standardize relevant Python conventions.
- [ ] Standardize relevant JavaScript and JSX conventions.
- [ ] Standardize React Hook import conventions.
- [ ] Improve comments and docstrings.
- [ ] Review naming conventions.
- [ ] Improve relevant developer documentation.
- [ ] Review linting and formatting consistency.
- [x] Adopt tabs for indentation across the project (decision of Oct 28, 2026), in one dedicated formatting-only commit (`0bece00`: 151 files in `backend/` and `frontend/`; tooling in `1b25d28`).
- [x] Add `.editorconfig` and align `ruff.toml`, the JS formatter and `.gitattributes` with the tab rule.
- [x] Add a `.git-blame-ignore-revs` entry for the formatting commit.
- [ ] Convert the remaining files to tabs: shell scripts, Dockerfiles and `frontend/nginx.conf`. Requires explicit authorization for `ops/` and `scripts/`; check heredocs (`<<-`) before changing shell indentation.
- [ ] Add `ruff format --check` and `npm run format:check` to CI (after approval).

## 5.G — Testing and Regression Protection

**Status: Pending**

- [ ] Identify weak test coverage in areas being refactored.
- [ ] Add focused tests before risky refactoring.
- [ ] Test important business rules.
- [ ] Validate existing API contracts.
- [ ] Validate financial calculations where affected.
- [ ] Check UI behavior after refactoring.
- [ ] Verify translations and preferences after relevant changes.
- [ ] Run applicable lint, test, and build checks.
- [ ] Validate CI before merging.

## Proposed Phase 5 Work Order

This is a suggested implementation sequence rather than a replacement for historical task numbering.

Revised after the 5.A audit (October 28, 2026):

1. ~~**5.A** — Record the backend test baseline (local dev PostgreSQL).~~ Done October 28, 2026.
2. ~~**5.F** — Formatting rollout (T1): `.editorconfig`, `.gitattributes`, JS formatter, one formatting-only commit, `.git-blame-ignore-revs`.~~ Done October 28, 2026 (`1b25d28`, `0bece00`).
3. **5.C + 5.G** — Fix D1–D3 and add an automated locale test (pt/en parity and literal `t()` keys exist), so that R3 cannot recur.
4. **5.G** — Tests for dialog validation and form logic before touching the dialogs.
5. **5.B** — Extract the logic shared by the two dialogs (R1), protected by the tests from step 4.
6. **5.E** — Route-level lazy loading (R4), with before/after measurements.
7. **5.D** — React architecture and state review, including the TanStack and Redux evaluations.
8. **5.F** — Cleanup: unused dependencies (T2), `cn` (T3), README (T6), CI format check (after approval).
9. **5.B** — Backend serializer and auth view review (T4), with tests.

The exact order can change based on new evidence.

### Phase 5 Completion Criteria

- [ ] Agreed high-priority refactoring work completed.
- [ ] No unjustified architectural complexity added.
- [ ] Translation maintenance improved.
- [ ] Frontend organization and conventions improved.
- [ ] Performance optimizations evaluated and validated.
- [ ] Relevant tests passing.
- [ ] GitHub Actions passing.
- [ ] Changes integrated through the normal PR workflow.
- [ ] Phase reviewed and explicitly accepted as complete.
