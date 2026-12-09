# Maintain the project finder

Open `index.html` locally in any modern browser. It is a standalone file with no
analytics, fonts, scripts or API calls to external services. Only explicit clicks
on repository links leave the file. All entries remain visible without JavaScript.
Search matches all words across a card, then intersects with the selected domain.

`projects.json` is the reviewed source. Edit summaries, starting points,
prerequisites and scope limits there. Do not describe unmerged PRs as shipped,
infer hardware qualification from mocks, or publish private operator paths.

```sh
python scripts/catalog.py
python scripts/catalog.py --check
python scripts/catalog.py --check --check-inventory
python -m unittest discover -s tests -v
python -m pip install -r requirements-dev.txt
ruff check scripts tests/test_catalog.py
ruff format --check scripts tests/test_catalog.py
mypy --check-untyped-defs scripts
npm ci
npm run typecheck
npm run format:check
npx playwright install chromium
npm run test:browser
```

Live inventory checks query every page of the account's public repositories and
exclude forks and archives. Additions/removals fail with explicit names; the tool
does not silently modify the curated descriptions. Optional `GITHUB_TOKEN`
increases the public API rate allowance. A transport/rate-limit failure is an
inventory-check failure, not an empty successful inventory. No schedule or
automatic commits are configured.

The snapshot was reviewed against all 21 active public source repositories on
2026-12-09. It includes the profile repository itself. Categories aid navigation;
they do not rank repository quality. Open PR links expose ongoing work without
hardcoding a transient queue or claiming CI health.
