# Release Process

This public repository (`mulanshan/surge`) is a rules-only production
distribution source for Surge `RULE-SET` and `DOMAIN-SET` payloads under
`rule/Surge/`. All `.sgmodule` modules and JavaScript response scripts were
migrated out of this public repository into a separate private repository on
2026-12-10; CI enforces that no `rewrite/`, `releases/`, `.sgmodule`, or
`.response.js` files exist here.

A push to `main` can change the rulesets consumed by live Surge instances across
Mac, iOS, tvOS, and LAN proxy clients, so every change must go through a branch,
CI validation, and review.

## Channels

- `main`: latest reviewed ruleset definitions, documentation, and generated rule
  snapshots consumed via `raw.githubusercontent.com` or GitHub Pages
  (`https://mulanshan.github.io/surge/rule/Surge/...`).
- feature / maintenance branches: development and reviewed upstream source
  refreshes only. Never reference a non-`main` branch from an active Surge
  profile.

## Required gates before merging to `main`

1. Run the repository CI suite locally (`python3 scripts/check-basic-adblock.py`,
   `python3 .github/scripts/check_repository.py`,
   `ruby scripts/check_workflow_contracts.rb .github/workflows`, and all
   `test_*.py` suites).
2. Review generated-rule source hashes and normalized rule diffs. Never accept an
   upstream drift only because generation succeeded.
3. Validate the shared Surge profile with `surge-cli profile check <name>`, and
   run `python3 scripts/test_rule_list_syntax.py` (also enforced by CI) for every
   distributed rule payload. Surge skips an invalid `RULE-SET` line with a
   warning, which can silently remove intended routing coverage. `surge-cli
   --check` does not validate the contents of referenced remote payloads, so the
   repository syntax sweep remains the authoritative gate for distributed list
   files.

## Generated rules

`scripts/generate-managed-surge-rules.py --check` is the non-mutating CI mode.
It must fail when the checked-in files do not match the reviewed source hashes or
normalized output. Updating a source is an explicit maintenance operation:

1. Run `--check-upstream` to compare all 26 moving tracking URLs with the
   reviewed inputs. Tracking URLs are monitoring inputs only.
2. For a commit-backed source, resolve and review the exact upstream commit.
   Refresh with `--only <set> --source-commit <40hex>`; the generator atomically
   repins every Blackmatrix source to that one commit and verifies every file
   against its moving tracking URL.
3. For a vendored Sukka source, refresh only the reviewed set with
   `--only <set>`. The exact published bytes are stored under
   `rule/Surge/upstream/` and their SHA-256 remains the build gate.
4. Review source bytes, normalized rules, routing overlap, rule counts,
   licenses, the full generated index, and manifest changes.
5. Commit the manifest, upstream snapshots, generated lists, and metadata
   together through a pull request.
6. When active profiles consume `https://mulanshan.github.io/surge/rule/Surge/generated/...`
   (GitHub Pages), wait for the `pages build and deployment` workflow to finish
   and confirm HTTP 200 on any newly introduced `.domainset` or `.non-domain.list`
   URLs before running `external-resource update` or `reload` on live devices,
   preventing transient 404 fetches during the 1–5 minute CDN propagation window.

The daily tracking workflow is read-only. The write-capable managed-source
workflow is manual and requires an explicit rule-set id plus the reviewed
commit when applicable; it may update a review branch and PR but never writes
directly to `main`.

## Rollback

- Revert the offending ruleset commit through a reviewed pull request on `main`
  and wait for CI (`validate`) and GitHub Pages propagation before triggering
  `external-resource update` on live devices.
- Domain-heavy split rulesets retain their full `.list` compatibility artifacts
  alongside `.domainset` + `.non-domain.list` for immediate one-line profile
  fallback if needed.
