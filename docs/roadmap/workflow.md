# DEVELOPMENT WORKFLOW — APPLIES TO EVERY PHASE

## Git and Deployment

1. Implement and validate changes locally.
2. Commit to a short-lived branch created from an up-to-date `main`, one per task, named after the work (`feat/export-accounts`, `docs/roadmap-task-tables`). Delete it after the merge.
3. Push to GitHub.
4. Open a Pull Request into `main`.
5. Run required checks.
6. Resolve any failures.
7. Merge approved changes.
8. Publish updated Docker images when appropriate.
9. Deploy through the established Komodo Blue-Green process when authorized.

## Security

- Never publish `.env` files or real credentials.
- Never publish private financial data.
- Keep server-specific configuration private.
- Do not modify production infrastructure unnecessarily.
- Protect existing PostgreSQL and Redis services.
- Avoid destructive operations without explicit authorization.

## Senior/Junior Mentorship

The Senior Developer should:

- Explain architectural reasoning and tradeoffs.
- Help identify and prioritize real problems.
- Let the Junior Developer implement meaningful code.
- Review the implementation constructively.
- Teach debugging and testing.
- Avoid unnecessary abstraction.
- Avoid excessive micro-exercises.
- Avoid repeated diagnostics without a concrete reason.
- Help build independence rather than reliance on generated code.
