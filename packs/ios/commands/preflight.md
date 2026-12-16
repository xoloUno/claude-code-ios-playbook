Pre-deploy gate — validate everything before kicking off a build/upload cycle.

Run this before /deploy or /release. Catches missing simulators, ASC character-limit
violations, and forgotten metadata fields — all of which fail late and waste a full
build cycle.

Steps:

1. **Simulator availability** — Run `xcrun simctl list devices available` and confirm
   the project's required simulators exist. Standard set:
   - iPhone medium-display screenshots (required since late 2026): iPhone 17 Pro
   - iPhone 6.9" screenshots: iPhone 17 Pro Max
   - iPad 13" screenshots: iPad Pro 13-inch (M5)
   - Build/run target: __PRIMARY_SIM__
   Skip iPad checks if the project does not ship iPad. If a required sim is missing,
   FAIL — suggest `xcrun simctl create` or downloading the runtime via
   Xcode > Settings > Platforms.

2. **ASC metadata character limits** — For each locale directory under
   `fastlane/metadata/`, validate text files against ASC limits using `wc -m`
   (subtract 1 for trailing newline):
   - `name.txt` ≤ 30
   - `subtitle.txt` ≤ 30
   - `keywords.txt` ≤ 100
   - `description.txt` ≤ 4000
   - `release_notes.txt` ≤ 4000
   - `promotional_text.txt` ≤ 170
   Report file path, current count, and overage for any file over limit.

3. **Metadata field completeness** — For each locale dir, confirm BOTH
   `release_notes.txt` AND `promotional_text.txt` exist and are non-empty (not just
   whitespace, not just stale placeholders like "Initial release."). Catches
   multi-locale ships where a field gets forgotten on some locales.

4. **Git state** —
   - `git status` must be clean (warn if untracked files)
   - `/deploy` and `/release` run from `main`: on `main` this passes; on any other branch,
     WARN that its PR must merge first
   - Branch should be pushed and up-to-date with origin

5. **Version sanity** — Read `MARKETING_VERSION` from `project.yml`. Ask the user
   what version they think they're shipping. If mismatch, FAIL.

6. **Build number** — Read `CURRENT_PROJECT_VERSION` from `project.yml`. Check whether
   a git tag like `v<MARKETING>-beta.<BUILD>` already exists. If yes, warn — the build
   number likely needs a bump.

7. **Links resolve** — Collect every unique `https://` URL from the `*_url.txt` files and
   `description.txt` in each locale dir (skip `review_information/`), plus the targets in
   `LegalURLs.swift` if it exists. For each, `curl -sL -o /dev/null -w '%{http_code}' <url>`
   must print 200. FAIL on anything else and list the URL: a private repo's GitHub Pages and
   Apple's retired `stdevapps` EULA path both return 404 (see `legal-urls.md`).

8. **Universal links** — Skip if no entitlements file lists an `applinks:` domain. For each one,
   `curl -s -w '\n%{http_code}' https://<domain>/.well-known/apple-app-site-association` (no
   `-L`: Apple doesn't follow redirects) must return 200 and JSON with this app's
   `<TEAM_ID>.<BUNDLE_ID>` in an `appIDs` or `appID` entry under `applinks.details`. FAIL on a redirect or an HTML page: a site without a 404 page
   answers 200 with its home page. Fix it in `<app>-web`.

Present results as a PASS / FAIL / WARN table:

```
## Preflight — v1.2.0 build 71

| Check | Status | Detail |
|---|---|---|
| Simulators | ✅ PASS | iPhone 17 Pro Max, iPad Pro 13" M5 available |
| Metadata char limits | ❌ FAIL | en-US/subtitle.txt: 31 chars (max 30) |
| Metadata completeness | ✅ PASS | All 12 locales have release_notes + promotional_text |
| Git state | ⚠️ WARN | On dev, 2 unpushed commits |
| Version | ✅ PASS | MARKETING_VERSION 1.2.0 matches |
| Build number | ✅ PASS | 71 (no existing tag) |
| Links | ✅ PASS | 4 unique URLs return 200 |

Overall: ❌ FAIL — fix metadata char limits before deploy.
```

If any check FAILs, refuse to proceed and offer to fix the failing items. Only after
all checks PASS (or the user explicitly overrides) should /deploy or /release be invoked.
