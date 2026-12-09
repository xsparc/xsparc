# Catalog delivery evidence

The default branch was a profile README with eight highlighted projects and no
CI. Both prior PRs are merged; there are no open issues or overlapping PRs.
The selected milestone provides a complete offline finder rather than another
prose-only profile edit. Its source inventory matches the directly queried
account: 21 public active source repositories, excluding forks and archives.

The generator escapes curated text and fixes repository links to this account.
Generated HTML embeds the typed filter source and requires no external assets,
local server, account or API request to search. All cards remain navigable when
JavaScript is disabled. Live API enumeration is a separate maintainer/CI command,
uses bounded pagination and response sizes, and fails on drift or network errors.
Nothing updates the profile or a website automatically.

Local validation: five Python unit/integration tests passed, including escaping,
duplicate metadata, source filtering, missing/extra entries, pagination and
oversized responses. Three actual Chromium browser tests passed: offline search
with domain intersection, empty state and keyboard reset; 390-pixel mobile layout
and all repository links; and no-JavaScript navigation. The live inventory check
matched all 21 entries. Ruff lint/format, Python mypy body checks, strict browser
TypeScript checks, Prettier and generated-output verification passed. Browser
tests use the normal installed browser cache; an initial sandbox-specific cache
lookup was corrected without changing the tests.

Native OpenSteward direction and public-writing evidence is in
`direction-brief.json`. No pre-existing governance registry existed; the plugin's
own registry is not a certification of this repository. The CI workflow repeats
generation, inventory, static and browser checks. Hosted results are recorded on
the Draft PR. No deployment, merge or release is included.
