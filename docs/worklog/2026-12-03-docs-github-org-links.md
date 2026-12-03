---
title: "docs: link to the new GitHub organization"
date: 2026-12-03
branch: docs/github-org-links
request-source: chat session, 2026-12-03
---

## Request

The SOS repositories moved to the [`sosmyapp`](https://github.com/sosmyapp) organization on GitHub.
Update the badges and links in the README.

## Changes

- `README.md` and `README.ko.md`: every badge and link to an SOS repository.

Left for a separate change: `REPOSITORY` in `desktop/src/update.ts` and its tests, which still name
the old owner. That is behavior of the app, not documentation.

## Verification

- Neither README names the old owner any more.
- All seven distinct badge and repository addresses in the two files answer 200.
- The test suites were not run locally; only Markdown changed. CI runs them on the pull request.
