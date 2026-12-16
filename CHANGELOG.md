# Playbook Changelog

Recent changes to the iOS project playbook. When starting a Claude Code session in a
project that uses this playbook, read this file to check if the project needs updating.

Each entry describes what changed, which playbook files were affected, and what to do
in your project to adopt the change.

## Superseded-by convention

When a later entry retracts or replaces guidance from an earlier one, the **earlier
entry** gets a one-line banner immediately under its `##` heading:

```markdown
> **Superseded by:** YYYY-MM-DD — <title>. <one-sentence description of what's
> different now and what readers should ignore from this entry>.
```

Use **`Superseded by:`** when the earlier entry is fully retracted (e.g. a tool
or lane has been deleted), and **`Partially superseded by:`** when only some of
the earlier guidance is now stale (e.g. one fix landed in a rule file but other
fixes still apply for un-migrated projects).

This keeps history append-only — important for `/upgrade`'s date-cursor walking
model — while making it impossible for a reader to follow retracted guidance
without seeing the retraction first. Cheap to add at retraction time, very high
signal during multi-version skips.

---

## 2026-12-16 — Plugin `v1.8.0` — the app and website repo split

Bumps `.claude-plugin/plugin.json` from `1.7.1` to `1.8.0`; the merge commit gets the tag
`playbook--v1.8.0`. Also carries the core change in "Claude implements by default" below.

- **`legal-urls.md`** describes one layout for every app: `<app>-app` (private, code) and
  `<app>-web` (public, website, on Cloudflare), and what changes where. GitHub Pages is out.
- **`/preflight`** gains a universal-links check: the file must be JSON, served without a redirect,
  and name the app.
- **`CLAUDE-TEMPLATE.md`** gains a **Website** line in Project Overview, filled in by bootstrap.

**Files affected:** `packs/ios/rules/legal-urls.md`, `packs/ios/commands/preflight.md`,
`CLAUDE-TEMPLATE.md`, `bootstrap.sh`.

**What to do in your project:** `/playbook:upgrade`, then copy the **Website** line from
`CLAUDE-TEMPLATE.md` into your project-owned part of `AGENTS.md` and fill it in. If your pages live
in the app repo or a differently named one, move them to `<app>-web`.

---

## 2026-12-16 — Every app gets a public `<app>-web` repo

No plugin version bump: nothing composed changes. The rule and the `AGENTS.md` pointer follow in
the next entry.

- **New `create-web.sh`** creates `<app>-web` next to the app from `packs/ios/web-template/`: the
  landing and support page, privacy policy, terms, 404 page, `apple-app-site-association` and a
  short `AGENTS.md`. Cloudflare Workers serves its `public/` folder. The script is local only;
  `--publish` creates the public GitHub repo, and an agent needs the owner's OK to run it.
- **`bootstrap.sh`** calls it in place of writing `web/` into the app repo, and stops if the web
  folder already exists. The metadata URLs use `WEB_DOMAIN`, else the site's `workers.dev` address.
- **New settings, all optional:** `WEB_DOMAIN` in `.env.project`; `WORKERS_SUBDOMAIN` and
  `CONTACT_EMAIL` (the public support address) in `.env.playbook`.

**Files affected:** `create-web.sh`, `packs/ios/web-template/`, `bootstrap.sh`, the `.env` examples,
`getting-started.md`, `ios-project-playbook.md`.

**What to do in your project:** nothing yet. An app with no web repo can get one with
`create-web.sh <app-repo>`.

---

## 2026-12-16 — Codex reviews use Codex's default model

No plugin version bump: the script runs from `$PLAYBOOK_HOME`.

- **`tools/codex-review.sh`** no longer names a model. Reviews use the `model` in
  `~/.codex/config.toml`, or the CLI's own default when that isn't set. The old fixed model fell
  behind, and some ChatGPT accounts refused it. `CODEX_MODEL` still picks a model for one
  run.
- **Effort is now medium**, as a trial; it was high. `CODEX_EFFORT=high` restores it for one run.
- **Each review records the model that ran.** The script reads it from Codex's session log, prints
  it, and adds it to the end of `review.md`. It also keeps one line per review in
  `~/.config/playbook/codex-reviews.tsv`, and prints a warning when the default model differs
  from the last review's.

**Files affected:** `tools/codex-review.sh`, `tests/test_codex_review.py`.

**What to do in your project:** nothing. Pulling the playbook is enough.

---

## 2026-12-16 — Claude implements by default; Cursor retired as a delegate

No plugin version bump: installed plugins and composed projects get the core line with the next
release.

- **Core "Second opinions":** sessions implement the work themselves, and delegate to another
  local agent only when the user asks.
- **`tools/delegating.md`:** opt-in only. The Cursor default and launch recipe are gone; the
  Codex recipe, the brief and the orchestrator chores stay. It now says that Codex's local and
  GitHub reviews share one usage limit, so a PR gets one of them, not both.
- The "Grok Bot" section is unchanged: that browser agent is still used for website UIs.

**Files affected:** `core/agents-core.md`, `tools/delegating.md`.

**What to do in your project:** re-render the core block with the next `/upgrade`. If the
project-owned part of `AGENTS.md` names Cursor as an implementer or reviewer, change it by hand.

---

## 2026-12-02 — Widget and control buttons use `AudioPlaybackIntent`; inbox round

No plugin version bump: installed plugins get this rule with the next release.

- **`app-intents.md` corrected:** the rule sent every button that must run in the app's
  process to `LiveActivityIntent`. On iOS 27 that makes a Home Screen widget or a Control
  Center control drop taps for 3 s or more after each press, because the Shortcuts runner
  waits for a Live Activity to start. Those buttons now use `AudioPlaybackIntent`;
  `LiveActivityIntent` stays for buttons on a Live Activity and for ones that start one. The
  rule also names the log filter that shows where a press spends its time. From inbox #129
  (Kendibah, confirmed on a device).
- **Inbox:** #99, #119, #121 and #122 discarded. `build-deploy.md` already records the
  shotsmith gap in #99, and the three website notes belong to one project's web repo. #26
  and #28 (tvOS) stay deferred.

**Files affected:** `packs/ios/rules/app-intents.md`, `inbox.md`.

**What to do in your project:** if a widget or Control Center button runs a
`LiveActivityIntent` and never starts a Live Activity, change it to `AudioPlaybackIntent`.

---

## 2026-11-16 — Plugin `v1.7.1` — the build gate uses the generic simulator destination

Bumps `.claude-plugin/plugin.json` from `1.7.0` to `1.7.1`; the merge commit gets the tag
`playbook--v1.7.1`. A patch release with one fix, found on the gate's first run.

- **`build-deploy.md`:** the gate's compile step named the project's simulator, and
  `xcodebuild` exits 70 when that name isn't on the Mac or isn't unique. It now uses
  `generic/platform=iOS Simulator`, as the hosted Build Check does.

**Files affected:** `packs/ios/rules/build-deploy.md`, `.claude-plugin/plugin.json`
(`version` `1.7.0` → `1.7.1`).

**What to do in your project:** the same steps as 1.7.0.

---

## 2026-11-16 — Plugin `v1.7.0` — the local build check is the iOS merge gate

Bumps `.claude-plugin/plugin.json` from `1.6.1` to `1.7.0`; the merge commit gets the tag
`playbook--v1.7.0`. Approved by the owner on 2026-11-16, because it changes the merge
checklist.

GitHub's `xcode-27` preview runners often never pick a job up: a Build Check that takes
about 75 seconds then fails after 15 minutes with no steps ("The job was not acquired by
Runner of type hosted"). Kendibah had four such failures in a row on 2026-11-16, and Flara
had a run wait 27 hours. Nothing wakes a session when CI passes, so merges sat waiting.

- **Core "Autonomy" merge checklist:** the CI item gains one exception. Where the
  project's rules name a local build check as its merge gate, run it on the PR's head
  commit and report the result in the PR; a CI check that did run must still not have
  failed. Every other project keeps the CI gate.
- **`build-deploy.md`:** a new "Build check (the merge gate)" section with the three
  steps (`xcodegen generate`, the existing compile check, `swiftlint lint --strict`).
- **`bootstrap.sh`:** the Build Check workflow is `workflow_dispatch` only, kept for
  sessions without Xcode.
- **`command-profile.md`, `ios-project-playbook.md`:** `[skip ci]` and cloud-session notes
  follow.

**Files affected:** `core/agents-core.md`, `packs/ios/rules/build-deploy.md`,
`packs/ios/command-profile.md`, `bootstrap.sh`, `ios-project-playbook.md`,
`.claude-plugin/plugin.json` (`version` `1.6.1` → `1.7.0`).

**What to do in your project:** recompose (`/playbook:upgrade`), then remove the
`pull_request:` trigger from `.github/workflows/build-check.yml`, in the same PR. An app
that keeps the trigger keeps the old rule: CI must pass on the PR's last push.

---

## 2026-11-16 — Plugin `v1.6.1` — `skip_app_version_update` only where `app_version` is unset

Bumps `.claude-plugin/plugin.json` from `1.6.0` to `1.6.1`; the merge commit gets the tag
`playbook--v1.6.1`. A patch release with one iOS rule fix, found by the Codex review of
Flara's 1.6.0 re-render.

- **`build-deploy.md`:** 1.6.0 said to pass `skip_app_version_update: true` in every
  metadata-only and screenshot-only lane. A lane that passes `app_version` explicitly never
  reads the version from an `.ipa`, and needs the update to create the next version after a
  release (fastlane 2.241.2, `deliver/lib/deliver/runner.rb` and `detect_values.rb`). The rule
  now asks for the flag only in lanes that don't pass `app_version`.

**Files affected:** `packs/ios/rules/build-deploy.md`, `.claude-plugin/plugin.json` (`version`
`1.6.0` → `1.6.1`).

**What to do in your project:** the same steps as 1.6.0. Leave a lane that passes
`app_version` as it is.

---

## 2026-11-16 — Plugin `v1.6.0` — core batch from inbox #88–#125, and the iOS round

Bumps `.claude-plugin/plugin.json` from `1.5.1` to `1.6.0`; the merge commit gets the tag
`playbook--v1.6.0`. A minor release: the core block gains rules in "Git", "Autonomy" and
"Handoffs and records", and installed plugins now receive the iOS pack changes in the entry
below.

- **Core "Git":** check for a running session before working in a worktree or branch you
  didn't create (#117); keep new work out of a merge's conflict resolution, and use
  `git show --remerge-diff` to see what a merge changed (#125); in zsh write
  `"${REF}:path"` (#124).
- **Core "Autonomy"** (approved by the owner on 2026-11-16): a hosted job that is never
  picked up by a runner is capacity, so re-run it (#88); when the host refuses an allowed
  step, ask once and don't route around it (#89); nothing wakes a session when CI passes, so
  say the merge resumes on the user's next message, and offer auto-merge only where required
  checks cover every check (#105).
- **Core "Handoffs and records":** a session that can't write `MANUAL-TASKS.md` or
  `WORKLOG.md` leaves the text in its PR description or report (#116).

**Files affected:** `core/agents-core.md`, `.claude-plugin/plugin.json` (`version` `1.5.1` →
`1.6.0`).

**What to do in your project:** iOS apps run `/playbook:upgrade` once the plugin is at
1.6.0; symlink-bridged repos re-run `bridge-symlink.sh` to refresh the core block.

---

## 2026-11-16 — Curate inbox #76–#126 into the iOS pack

No plugin version bump: installed plugins get these rules with the next release.

- **Screenshot sizes corrected** (`build-deploy.md`, `ios-project-playbook.md`): Apple now
  requires an "iPhone with Dynamic Island (medium display)" set (1206 × 2622 or 1179 × 2556);
  the 6.9" set is recommended, and iPhone Duo has its own set. Screenshots can't carry an
  alpha channel. The bootstrap capture defaults and shotsmith still target 6.9".
- **`deliver` traps** (`build-deploy.md`, `asc-troubleshooting.md`, `bootstrap.sh`): the
  bootstrap metadata and screenshot lanes now pass `skip_app_version_update: true`, so a
  leftover `.ipa` can't rename the App Store version. `deliver` reorders screenshots by file
  name and deletes App Review attachments on each metadata upload.
- **App Store Connect** (`asc-troubleshooting.md`): an In-App Event submitted alone is
  reviewed against the live version; offer codes replace in-app purchase promo codes.
- **Review guideline numbers** (`ios-project-playbook.md` §6.6): hidden features are 2.5.19
  and need reveal steps in the review notes.
- **Simulator, iPhone Duo, SwiftUI and Swift Testing traps** (`simulator.md`,
  `wwdc26-ios27.md`, `code-style.md`, `testing.md`, `screenshot-pipeline.md`).
- **Setup notes:** non-interactive `frames setup` and an Icon Composer `.icon` as the app
  icon (`ios-project-playbook.md`); `--scope user` for local MCP servers
  (`claude-code-plugins-setup.md`).

**Files affected:** the files named above, plus `tests/` for the compose fixture.

**What to do in your project:** add `skip_app_version_update: true` to `upload_metadata`
and `upload_screenshots` lanes that don't pass `app_version` (see 1.6.1), and plan a medium-display screenshot set for the next
submission. The rules arrive with the next `/playbook:upgrade` after a plugin release.

---

## 2026-11-05 — Plugin `v1.5.1` — finish a hook-rejected merge with `git commit`

Bumps `.claude-plugin/plugin.json` from `1.5.0` to `1.5.1`; the merge commit gets the tag
`playbook--v1.5.1`. A patch release with one core fix, found by the Codex review of the 1.5.0
re-render round.

- **Core "Git":** when a `commit-msg` hook rejects git's default merge message, git leaves the
  merge in progress (`MERGE_HEAD` stays). 1.5.0 said to run `git merge --no-commit` next,
  which then fails with "You have not concluded your merge". The rule now says to finish the
  merge with `git commit -m "chore(merge): bring in <branch>"`.

**Files affected:** `core/agents-core.md`, `.claude-plugin/plugin.json` (`version` `1.5.0` →
`1.5.1`).

**What to do in your project:** the same steps as 1.5.0; only the core block changes.

---

## 2026-11-05 — Plugin `v1.5.0` — stacked PRs, review fallback, delegation guide, iOS traps

Bumps `.claude-plugin/plugin.json` from `1.4.0` to `1.5.0`. After this merges, the merge
commit gets the tag `playbook--v1.5.0`; tag and manifest versions stay equal. Cached plugin
installs refresh only when the manifest version changes, so until then `/playbook:upgrade`
keeps composing the 1.4.0 source. It's a minor release: the core block gains rules in "Git",
"Autonomy", "Second opinions", "Code Review Rules" and "Session hygiene".

**What a 1.4.0 consumer gets** (the entries below have the details):
- **Core block:** `chore(merge):` for a merge a `commit-msg` hook rejects; retarget the next
  PR before deleting a stacked base; `[skip ci]` on intermediate pushes; a CI job that fails
  in seconds with no steps parks as a billing block when its annotations name payments or a
  spending limit; `/code-review` at high effort when Codex is out; a pointer to
  `tools/delegating.md`; the wiring-change finding; a fresh session after a long run's
  handoff.
- **Commands:** `/deploy` and `/release` read both profile folders and call
  `scripts/fastlane.sh` when it exists; `/preflight` checks that links resolve; `/status`
  flags prunable and merged worktrees.
- **iOS rules:** `build-deploy.md` gains the pull-request Build Check trigger, the ASC key
  for `-allowProvisioningUpdates` and the patch bump after approval; `legal-urls.md` the
  public `<app>-web` repo; `simulator.md`, `testing.md`, `code-style.md`, `app-intents.md`
  and the WWDC files the 2026-11-05 traps.
- Since 1.4.0, `bootstrap.sh`, `ios-project-playbook.md`, `getting-started.md` and `tools/`
  changed too; they reach new projects, readers and every session through `$PLAYBOOK_HOME`,
  not composed output.

**Files affected:** `.claude-plugin/plugin.json` (`version` `1.4.0` → `1.5.0`).

**What to do in your project:** iOS apps on the plugin run `/playbook:upgrade`; iOS apps on
the pinned submodule move the pin to the tag and recompose; iOS apps composed straight from
the playbook re-run `compose-claude.sh`; non-iOS repos re-run `bridge-symlink.sh` to refresh
the core block. The core block changes, so review the diff, and drop any project-owned copy
of the `[skip ci]` or stacked-merge rules.

---

## 2026-11-05 — Patch bump after approval; `scripts/fastlane.sh` for uploads

Owner decisions on inbox #67 and #61.

- **Version Lifecycle (#67).** After an approval, bump `MARKETING_VERSION` to the next
  **patch** (2.2.1 → 2.2.2), not the next minor, and raise it to minor or major when feature
  work starts. ASC lets you change a version's number until it's submitted (the API's
  `versionString` is editable, checked in Apple's docs 2026-11-05); `MARKETING_VERSION` must
  match. `build-deploy.md` and `ios-project-playbook.md` §6.5.
- **Upload wrapper (#61).** Bootstrap writes `scripts/fastlane.sh <beta|release|upload_metadata|upload_screenshots>`,
  generalized from Kendibah's `testflight-upload.sh`: it runs only on a clean `main`, uses
  Homebrew Ruby, logs to `$TMPDIR`, redacts the key ID and path from what it prints, keeps
  fastlane's report and README out of the repo, and undoes fastlane's `.pbxproj` and
  `Info.plist` edits. `/deploy` and `/release` call it and keep the inline command for
  projects without it. Because it's one named script, a
  `Bash(scripts/fastlane.sh:*)` allow rule in `.claude/settings.local.json` stops auto mode
  prompting; the user still approves each upload in chat (`getting-started.md`). New
  projects also ignore `/.claude/settings.local.json`.

**Files affected:** `bootstrap.sh`, `getting-started.md`, `ios-project-playbook.md`,
`packs/ios/commands/{deploy,release}.md`, `packs/ios/rules/build-deploy.md`.

**What to do in your project:** follow the patch-bump rule from the next approval. To adopt
the wrapper, copy `scripts/fastlane.sh` from a new bootstrap (or from this entry's
`bootstrap.sh` heredoc) and optionally add the allow rule; Kendibah's `testflight-upload.sh`
does the same job for `beta`.

## 2026-11-05 — Core: review fallback, stacked PRs, `[skip ci]`, delegation guide

> **Partially superseded by:** 2026-12-16 — Claude implements by default; Cursor retired as a
> delegate. Delegate only when the user asks, and ignore the Cursor launch recipe.

The guardrail half of the 2026-11-05 inbox round (#42–#75).

- **Core "Git":** finish a merge that a `commit-msg` hook rejects with
  `git commit -m "chore(merge): …"`; in a PR stack, retarget the next PR before deleting a
  merged branch, because deleting its base closes it.
- **Core "Autonomy":** `[skip ci]` on intermediate pushes and stacked-branch merge commits;
  fold small fixes and records into the next PR; a CI job that fails in seconds with no
  steps is usually a billing block, so park with one note.
- **Core "Second opinions":** if Codex is unavailable or out of quota, the merge review is
  Claude Code's `/code-review` at high effort, named in the PR; a delegate's code is never
  reviewed by its own vendor's model. A pointer to the new `tools/delegating.md` (roles,
  plan review before briefs, the brief, Cursor and Codex launch recipes, orchestrator
  chores).
- **Core "Code Review Rules":** in wiring changes, a required user step with no production
  caller is a finding.
- **Core "Session hygiene":** suggest a fresh session once a long run's handoff is written.
- **`/deploy` and `/release` step 1** read profile names from both profile folders; current
  Xcode keeps them in `~/Library/Developer/Xcode/UserData/Provisioning Profiles/`.
- **`build-deploy.md`:** pass the ASC API key to `xcodebuild -allowProvisioningUpdates` from
  an agent's shell, and keep profile backups out of the profile folders.
- **Bootstrap:** the Fastfile names the project and scheme literally (fastlane runs lane code
  from `fastlane/`, where `Dir.glob("*.xcodeproj")` finds nothing and the scheme turns nil);
  the commit-msg hook accepts `Merge …` subjects.

**Files affected:** `core/agents-core.md`, `tools/delegating.md` (new),
`packs/ios/commands/{deploy,release}.md`, `packs/ios/rules/build-deploy.md`, `bootstrap.sh`.

**What to do in your project:** the core block and command text arrive with the next plugin
release or re-render. By hand: in `fastlane/Fastfile`, replace `Dir.glob("*.xcodeproj").first`
with `"<App>.xcodeproj"` and `Dir.glob("*.xcodeproj").first.sub(".xcodeproj", "")` with
`"<Scheme>"` before the next upload (broadsheet, dachipari and teewye still carry the
template pattern); optionally add `|Merge .+` to the `conventional-commit` regex in
`lefthook.yml`.

## 2026-11-05 — Inbox round: iOS traps, legal pages in a public repo, bootstrap fixes

Curated inbox entries #31–#72 (mostly Kendibah, some Flara). API claims were checked against
the iOS 27.1 SDK interfaces and the EULA links with `curl`.

- **Legal pages.** App repos are private, and GitHub Pages serves private repos only on paid
  plans, so the pages bootstrap put in `docs/` returned 404. Bootstrap now writes the
  templates to `web/`, points the metadata URLs at `https://<org>.github.io/<app>-web/`,
  and its manual steps say to move the pages into that public `<app>-web` repo (Kendibah's
  pattern: `kendibah-web`, served on kendibah.com by Cloudflare Pages). `legal-urls.md` says
  why and gives Apple's working EULA URL (`…/dev/stdeula/`; `…/dev/stdevapps/` is 404). Its
  `update-legal-urls.sh` template now runs under GNU sed (`-i.bak` + `rm`) and skips
  `fastlane/metadata/review_information/`.
- **`/preflight`** gains a "Links resolve" step: every metadata and `LegalURLs` URL must
  return 200.
- **`/status`** flags prunable worktrees and worktrees already merged into the default branch.
- **Bootstrap:** `.swiftlint.yml` excludes `.claude` (agent worktrees failed `--strict`
  lint); `.gitignore` ignores `/.claude/launch.json`; no empty `Models`/`Views`/`Services`
  folders (XcodeGen drift between checkouts); a manual step to copy `.env.fastlane` in.
- **iOS pack rules:** Simulator tooling traps, what the Simulator can't prove, and device
  test loops (`simulator.md`); bounded async waits, version-relative fixtures, cancellation-
  faithful doubles and one more Swift Testing compile trap (`testing.md`); `reorderable`
  traps (`wwdc26-ios27.md`); `OpenIntent` + `TargetContentProvidingIntent` for controls that
  open the app, and `LiveActivityIntent` running in the app (`app-intents.md`,
  `wwdc25-ios26.md`); `Sendable` callback handlers, hex file names, SwiftUI and XcodeGen
  traps (`code-style.md`); size-only cache bounds (`privacy-manifest.md`); a pointer to the
  Grok Bot UI traps (`asc-troubleshooting.md`); a fake device server for capturing hardware
  apps (`screenshot-pipeline.md`).
- **`ios-project-playbook.md`:** §4.5 now prefers `OpenIntent` over the App Group bridge; new
  §4.6 on LAN and watch links; Grok Bot UI traps under the ASC cheat sheet; the legal
  checklist.
- **`tools/codex-review.sh`** names the repository in the prompt, since Codex starts in an
  empty scratch folder and could review nothing, or the wrong checkout.

**Files affected:** `bootstrap.sh`, `getting-started.md`, `ios-project-playbook.md`,
`.claude/commands/status.md`, `packs/ios/commands/preflight.md`, `packs/ios/rules/`
(`app-intents`, `asc-troubleshooting`, `code-style`, `legal-urls`, `privacy-manifest`,
`screenshot-pipeline`, `simulator`, `testing`, `wwdc25-ios26`, `wwdc26-ios27`),
`tools/codex-review.sh`.

**What to do in your project:** the rule and command text arrives with the next plugin
release or re-render. By hand, on contact: add `.claude` to `.swiftlint.yml`'s `excluded:`
and `/.claude/launch.json` to `.gitignore`; apply the two script fixes to
`scripts/update-legal-urls.sh`; if the legal pages are served from the private app repo,
move them to a public `<app>-web` repo; and replace any `stdevapps` EULA link with
`stdeula`.

## 2026-11-04 — Build Check runs on pull requests, not on every push

> **Partially superseded by:** 2026-11-16 — Plugin `v1.7.0`. Build Check is now
> `workflow_dispatch` only and the local build check is the merge gate; ignore this entry's
> `pull_request` trigger. Its billing notes still apply.

On a private repo, every macOS minute draws on the account's included Actions usage, and
macOS runners cost about ten times Linux per minute (GitHub Free, checked 2026-11-04: $12 a
month, about 190 macOS minutes at $0.062). Build Check ran on every push to every branch but
`main`, so an autonomous run that pushed ten stacked PRs and their merge commits, without
`[skip ci]`, used a month's allowance in four days, and GitHub blocked every later run.

- **Trigger.** The bootstrap template now runs Build Check on `pull_request` and
  `workflow_dispatch`. A branch with no PR runs nothing; run it there by hand with
  `gh workflow run build-check.yml --ref <branch>`.
- **`[skip build]` is gone.** It read `github.event.head_commit`, which `pull_request` events
  don't carry. `[skip ci]` in the head commit skips `pull_request` runs natively.
- **Docs.** `ios-project-playbook.md` §1.4 gives the new trigger, the `[skip ci]` rule for
  pushes to a branch with an open PR, the cost reason and the Actions budget setting. Cloud
  sessions open a PR (a draft is fine) to get a build.

**Files affected:** `bootstrap.sh` (the `build-check.yml` heredoc); `ios-project-playbook.md`;
`claude-code-plugins-setup.md`; `packs/ios/rules/build-deploy.md`; `tests/fixtures/legacy-intended.diff`
(the rule line is an intended legacy change).

**What to do in your project:** in `.github/workflows/build-check.yml`, replace the `push:` /
`branches-ignore: [main]` trigger with `pull_request:` and `workflow_dispatch:`, and delete the
job's `if: "!contains(github.event.head_commit.message, '[skip build]')"` line. The rule text in
`.claude/rules/build-deploy.md` follows with the next plugin release and `/playbook:upgrade`.
Merge the workflow change before stacked PRs, so each one picks it up when `main` is merged in.

## 2026-10-28 — Plugin `v1.4.0` — local merge review, Grok Bot, compose sim fix

Bumps `.claude-plugin/plugin.json` from `1.3.0` to `1.4.0`. After this merges, the merge
commit gets the tag `playbook--v1.4.0`; tag and manifest versions stay equal. Cached plugin
installs refresh only when the manifest version changes, so until then `/playbook:upgrade`
keeps composing the 1.3.0 source. It's a minor release: the core block gains a section and
changes its merge checklist.

**What a 1.3.0 consumer gets** (the entries below have the details):
- **Core block:** the "Grok Bot" section, with prompts that say what the agent may touch and
  read back permanent values; the Autonomy merge review is one local `codex-review.sh` run,
  and prose-only PRs skip it; "Playbook lessons" points to the `inbox.md` header for the
  entry format.
- **Commands and rules:** `/inbox` and the legacy capture rule point to the same header;
  `/capture-manual-surfaces` and the screenshot rule describe the checked Device Hub
  keystrokes.
- **Compose:** a non-default `PRIMARY_SIM` replaces only the `-destination` lines.
- Since 1.3.0, `bootstrap.sh`, PlaybookLauncher, `ios-project-playbook.md` and
  `getting-started.md` changed too; they reach new projects and readers, not composed output.

**Files affected:** `.claude-plugin/plugin.json` (`version` `1.3.0` → `1.4.0`).

**What to do in your project:** iOS apps on the plugin run `/playbook:upgrade`; iOS apps on
the pinned submodule move the pin to the tag and recompose; iOS apps composed straight from
the playbook re-run `compose-claude.sh`; non-iOS repos re-run `bridge-symlink.sh` to refresh
the core block. The Autonomy section changes, so review the diff.

---

## 2026-10-28 — Merge review is the local Codex review; prose-only PRs skip it

Two merge-checklist rules the owner approved on 2026-10-22 (the review rule reworded on
2026-10-27) were queued for the next core change; they land now, so one re-render round
carries them and the "Grok Bot" section below. The same round carries the inbox curation of
2026-10-28.

- **Merge review.** Under autonomy, the merge review is one local `tools/codex-review.sh` run,
  not the GitHub Codex bot, which kept stalling (one sat at "running" for over two hours). A
  session no longer waits for the bot, but still fixes any finding the bot has posted that
  meets the "Code Review Rules" bar. "Second opinions" no longer says the local review is
  never a merge item.
- **Prose-only PRs.** A PR that changes only prose needs no Codex review; publishing it still
  needs the user. The test is by path: touching `AGENTS.md`, `CLAUDE.md`, `.claude/`, hooks,
  workflows or code, or the playbook's `core/` or `packs/`, makes it not prose-only.
- **One home for the inbox entry format.** The `inbox.md` header owns it. The core block,
  the legacy capture rule (`playbook-inbox.md`) and `/inbox` now point there instead of
  carrying copies. Captures stay unnumbered, as before.
- **Grok Bot prompts** (inbox #30) say what the agent may touch, and read back any value that
  can't change once saved (an SKU, a product ID) before asking to save it.
- **Reference docs** (inbox #22, #27, #29): a pitfalls row for watch purchases that fail with
  NSCocoaErrorDomain 4097/4099; the SKU is permanent at record creation while the bundle ID
  can change until the first build upload; Kids apps use Made for Kids, not a primary
  category. The curation deferred two tvOS entries and discarded three.

**Files affected:** `core/agents-core.md` (merge checklist, "Second opinions", "Grok Bot",
"Playbook lessons"); `core/rules/playbook-inbox.md`; `.claude/commands/inbox.md`;
`tools/codex-review.sh` (header comment); `tests/test_compose_agents_md.py` and
`tests/fixtures/legacy-intended.diff` (the capture rule is now an intended legacy change);
`ios-project-playbook.md`; `getting-started.md`; `inbox.md`; `REFACTOR-PLAN.md`.

**What to do in your project:**
- **Opted-in projects:** re-render the core block in the same round as the "Grok Bot" entry:
  the next plugin release plus `/playbook:upgrade` for iOS apps, or `bridge-symlink.sh` for
  non-iOS repos. `/inbox` changes with it. The Autonomy section changes, so review the diff.
- **Legacy projects:** recompose to pick up the shorter capture rule and `/inbox`.

---

## 2026-10-28 — Compose swaps `PRIMARY_SIM` only in the `-destination` lines

With a `PRIMARY_SIM` other than the default, `compose-claude.sh` replaced every "iPhone 17 Pro"
in the composed `build-deploy.md` and `testing.md`. That also rewrote the screenshot table in
`build-deploy.md`: with `PRIMARY_SIM="iPhone Air"` the 6.9" row read "iPhone Air Max" (no such
device) and the 6.3" row read "iPhone Air". The swap now matches only `name=iPhone 17 Pro'` in
the two `xcodebuild -destination` lines. Output with the default sim is unchanged.

**Files affected:**
- `compose-claude.sh` — the `PRIMARY_SIM` substitution is anchored to the `-destination` lines
- `tests/test_compose_agents_md.py` — composes with a custom sim and checks both the destination
  lines and the table

**What to do in your project:**
- If `.env.project` sets a `PRIMARY_SIM` other than "iPhone 17 Pro", re-compose `.claude/`
  (`/upgrade`, or `compose-claude.sh`) to restore the screenshot table's device names.
- Otherwise nothing.

## 2026-10-28 — Core "Grok Bot" section: paste-ready prompts for website UIs

Grok Bot is xAI and Cursor's computer-use agent. It is too new for models to know,
so a session asked for "a prompt for Grok Bot" to do App Store Connect steps wrote a research
hand-off for the Grok chatbot instead. A new core section defines the term and the prompt: one
fenced block under its `MANUAL-TASKS.md` item, complete on its own, with the starting URL,
exact navigation paths and values, "only if offered" conditions, a stop-and-report rule for
screens that don't match, and an "ask me before clicking" step ahead of each irreversible
click. Sign-in, 2FA and payment stay with the user, secrets stay out of the prompt, and the
session checks the result through an API or CLI afterwards. This adopts inbox #21, Flara's
App Review submission, where pasted steps in this shape worked on the first try.

**Files affected:** `core/agents-core.md` (new "Grok Bot" section after "Handoffs and
records"); `inbox.md` (#21 removed as adopted); `REFACTOR-PLAN.md`.

**What to do in your project:**
- **Opted-in projects:** re-render the core block. iOS apps on the marketplace plugin get it
  with the next plugin release and `/playbook:upgrade`; non-iOS repos get it by re-running
  `bridge-symlink.sh`. The only diff is the new section.
- **Legacy projects** (core rules in `.claude/rules/`): nothing changes; the section reaches
  them when they opt in to the `AGENTS.md` layout.

---

## 2026-10-27 — Bootstrap's first commit is complete and well-formed

`bootstrap.sh` generated the Xcode project before later steps added `PrivacyInfo.xcprivacy`,
so the first commit carried a project without the privacy manifest, and the post-push build
check regenerated it into an uncommitted `project.pbxproj` change. Bootstrap now regenerates
just before that commit and no longer regenerates afterwards. The commit message also had no
blank line after its first line, which made the whole message the subject, and it hardcoded a
`Co-Authored-By: Claude` line, which the core Git rule forbids; the subject now stands alone and
the line is gone. Finally, `AGENTS.md` now gets the real Team ID instead of `YOUR_TEAM_ID`.

**Files affected:**
- `bootstrap.sh` — regenerate before the first commit, split the commit subject from its body,
  drop the co-author line, fill in the Team ID in `AGENTS.md`

**What to do in your project:**
- Nothing for existing projects. CI regenerates the project in its own workflows, so builds
  there were never missing the manifest.
- A project bootstrapped before this fix shows `project.pbxproj` as modified right after
  bootstrap: commit it on a `fix/` branch. If its `AGENTS.md` still says `YOUR_TEAM_ID`,
  replace it with the Team ID from `project.yml`.

## 2026-10-27 — Device Hub keystrokes checked

The owner checked the widget-capture keystrokes by hand in Device Hub on Xcode 27.1. Cmd+L
locks the simulator. Each Cmd+Shift+H acts as one swipe up from the home indicator: from the
lock screen the first press reveals the app that was open, the second goes to the Home Screen,
and on a later Home Screen page another press goes to the first page. The generated
`capture_widgets.sh` already pressed it twice, which is right; the docs now explain why and
drop their "unverified" notes.

**Files affected:** `bootstrap.sh` (`capture_widgets.sh` comments only);
`packs/ios/rules/screenshot-pipeline.md` (the Home Screen widget row);
`.claude/commands/capture-manual-surfaces.md` (the Cmd+L and Home Screen prompts);
`ios-project-playbook.md`; the legacy compose fixture.

**What to do in your project:** nothing now; the rule and command text ride the next plugin
release.

---

## 2026-10-27 — Plugin `v1.3.0` — curated iOS lessons and Device Hub

Bumps `.claude-plugin/plugin.json` from `1.2.3` to `1.3.0`. After this merges, the merge
commit gets the tag `playbook--v1.3.0`; tag and manifest versions stay equal. Cached plugin
installs refresh only when the manifest version changes, so until then `/playbook:upgrade`
keeps composing the 1.2.3 source. It's a minor release: composed rules gain guidance, and
`open -a Simulator` becomes Device Hub.

**What a 1.2.3 consumer gets** (the entry below has the details):
- **iOS pack rules:** pin one sim by UDID, Device Hub instead of Simulator.app, the
  `sync_screenshots` flag, XcodeGen regeneration before merge, two Swift Testing traps, where
  App Shortcuts surface, translation heading case and Siri phrases, the new required
  age-rating answers, and a refreshed `wwdc26-ios27.md`.
- **Commands:** the iOS `/wrapup` also humanizes `fastlane/metadata/en-US/release_notes.txt`;
  `/capture-manual-surfaces` opens Device Hub; `/conform` runs Check D only for iOS projects.
- Since 1.2.3, the `.xcode-version` pin (`bootstrap.sh`) and the StoreKit samples
  (`ios-project-playbook.md`) changed too; they reach new projects and readers, not composed
  output.

**Files affected:** `.claude-plugin/plugin.json` (`version` `1.2.3` → `1.3.0`).

**What to do in your project:** iOS apps on the plugin run `/playbook:upgrade` to recompose.
teewye-app and broadsheet-app, still on the pinned submodule, get it when they move to the
plugin. Non-iOS repos need nothing; their live links already serve the change.

---

## 2026-10-27 — iOS pack: 13 curated lessons, Device Hub, StoreKit samples that finish

The 21-entry inbox was checked against Xcode 27.1, Swift 6.4, fastlane 2.232, Apple's docs and
frames-cli's changelog, then curated: 13 lessons adopted in trimmed form, 7 discarded, 1 deferred. Xcode 27
removed Simulator.app, so every `open -a Simulator` now opens the selected Xcode's Device Hub.
The StoreKit 2 samples now finish verified transactions, and the iOS 27 rule no longer says
iOS 27 is in beta.

**Files affected:**
- `packs/ios/rules/simulator.md` — pin one sim by UDID when a device name repeats across runtimes.
- `packs/ios/rules/screenshot-pipeline.md` — Device Hub instead of Simulator.app; confirm a
  changed surface's new UI before capturing.
- `packs/ios/rules/build-deploy.md` — `sync_screenshots` needs
  `FASTLANE_ENABLE_BETA_DELIVER_SYNC_SCREENSHOTS=1`; in XcodeGen projects, regenerate and commit
  `project.pbxproj` before merge, or hand that to a local session.
- `packs/ios/rules/testing.md` — two Swift Testing compile traps.
- `packs/ios/rules/app-intents.md` — where App Shortcuts surface; `AppShortcuts.xcstrings` for
  localized apps that expose them.
- `packs/ios/rules/metadata-translation.md` — title-case headings; don't quote a Siri phrase a
  locale doesn't have.
- `packs/ios/rules/asc-troubleshooting.md` — the new required age-rating answers (`socialMedia`)
  and the query that finds them.
- `packs/ios/rules/wwdc26-ios27.md` — shipped state; use the Xcode MCP server's own tool names;
  optional headless `mcp-server`; a short iPhone Duo section.
- `packs/ios/command-profile.md` — `/wrapup` also humanizes `fastlane/metadata/en-US/release_notes.txt`.
- `.claude/commands/conform.md` — Check D runs only for iOS projects.
- `.claude/commands/capture-manual-surfaces.md`, `bootstrap.sh` (`capture_widgets.sh`) — Device
  Hub; its Cmd+L / Cmd+Shift+H keystrokes are unverified there.
- `ios-project-playbook.md` — StoreKit samples finish verified transactions (listener, launch
  drain, paywall handler) and compile in Swift 6 mode; StoreKit pitfalls; frames-cli 1.5.0 note.
- `tests/test_compose_agents_md.py`, `tests/fixtures/legacy-intended.diff` — the reviewed
  compose diff.

**What to do in your project:** iOS apps recompose, or take the next plugin release. A project
bootstrapped earlier keeps its own `fastlane/capture_widgets.sh`: replace its
`open -a Simulator` and `tell application "Simulator"` lines the next time you capture widgets.
Non-iOS repos need nothing; their live links pick up the `/conform` change.

---

## 2026-10-22 — New projects pin Xcode once, in `.xcode-version`

`bootstrap.sh` now emits the lean Xcode pin piloted in flara-app #65. A new project names its
Xcode in one file that CI reads at run time, instead of in each workflow.

- **`.xcode-version`** (`27.1`) is the project's only Xcode pin. `bootstrap.sh` writes it and
  `project.yml`'s `xcodeVersion` from the same `XCODE_VERSION` value.
- **Workflows:** `build-check.yml`, `testflight.yml` and `release.yml` select
  `/Applications/Xcode_<version>.app` from `.xcode-version` and print `xcodebuild -version`. A
  runner without that Xcode fails the step and lists the Xcodes it has. The runner label
  (`xcode-27`) stays written in each workflow, since it changes about once a year.
- **Build Check** also fails when `project.yml`'s `xcodeVersion` differs from `.xcode-version`.
  It strips whitespace, so a CRLF file passes, and compares fixed strings, so `2701` doesn't
  match `27.1`.
- **Bumping Xcode:** `ios-project-playbook.md` Appendix D ("When Xcode updates") now covers
  moving an app's CI and bumping the bootstrap pin.
- **`tests/test_compose_agents_md.py`** (51 tests):
  - The pin test runs bootstrap's pin section and checks the file and `project.yml` it writes,
    each workflow's runner label, and that no workflow names an Xcode version.
  - A new test runs the workflows' own scripts. The pin check passes the emitted pin, with LF
    or CRLF, and fails on `2701` and on a different version. Select Xcode fails, listing the
    installed Xcodes, when the pinned one is missing.

**In your project:** nothing to do. Only what `bootstrap.sh` creates changes; composed output
is unchanged. flara-app already has the pin. teewye-app and broadsheet-app still pin Xcode 26.3
in their workflows and adopt `.xcode-version` in their own PRs.

---

## 2026-10-22 — Plugin `v1.2.3` — restore only fastlane's files

A patch release that narrows 1.2.2. `git checkout -- .` would also discard tracked files
someone edited in the same checkout while the build and upload ran. `/deploy` and `/release`
now restore only the `.pbxproj` and `Info.plist` files that changed, at any depth:
`git diff --name-only -z -- '*.pbxproj' '*Info.plist' | xargs -0 git checkout --`. A plain
`git checkout` with those pathspecs fails outright in a repo that tracks no `Info.plist`.
If `git status --porcelain` still lists changes afterward, the command stops and asks. The
fallbacks point to the same step. The Codex review of the teewye follow-up PR found the
concurrent-edit risk, and a local Codex review found the pathspec failure.

**Files affected:** `packs/ios/commands/deploy.md`, `packs/ios/commands/release.md`;
`.claude-plugin/plugin.json` (`version` `1.2.2` → `1.2.3`); the legacy compose fixture.
After this merges, the merge commit gets the tag `playbook--v1.2.3`.

**What to do in your project:** iOS apps recompose. Non-iOS repos aren't affected.

---

## 2026-10-22 — Plugin `v1.2.2` — restore every file fastlane edits

> **Superseded by:** 2026-10-22 — Plugin `v1.2.3`. The restore is narrowed to the `.pbxproj`
> and `Info.plist` files that changed; ignore `git checkout -- .`.

A patch release. `increment_build_number` also writes `CFBundleVersion` into an `Info.plist`
that holds a literal build number, so restoring only `*.xcodeproj` (1.2.1) could still leave
`main` dirty and block the next run. `/deploy` and `/release` now restore with
`git checkout -- .`, in the step after the upload and in the fallback. Both commands require a
clean tree before fastlane runs, so this discards only fastlane's edits. The Codex review of
the broadsheet follow-up PR found this.

**Files affected:** `packs/ios/commands/deploy.md`, `packs/ios/commands/release.md`;
`.claude-plugin/plugin.json` (`version` `1.2.1` → `1.2.2`); the legacy compose fixture.
After this merges, the merge commit gets the tag `playbook--v1.2.2`.

**What to do in your project:** iOS apps recompose. Non-iOS repos aren't affected.

---

## 2026-10-22 — Plugin `v1.2.1` — `/deploy` and `/release` leave `main` clean

A patch release. The `beta` and `release` lanes set the build number and signing in the
Xcode project without committing them. `/deploy` and `/release` never handled those edits, so
`main` was left dirty and the next `/preflight` failed its clean-tree check. The Codex review
of the teewye refresh PR found this.

- Both commands now require a clean working tree before they start.
- After the upload, they restore fastlane's project edits with `git checkout -- *.xcodeproj`,
  the command their fallback already used. The build number comes from TestFlight on every
  run, so nothing is lost.
- The "Current State" update then goes on a `chore/` branch and through a PR, together with
  any commits fastlane made on `main`, so `main` is never committed to and stays clean.

**Files affected:** `packs/ios/commands/deploy.md`, `packs/ios/commands/release.md`;
`.claude-plugin/plugin.json` (`version` `1.2.0` → `1.2.1`); the legacy compose fixture.
After this merges, the merge commit gets the tag `playbook--v1.2.1`.

**What to do in your project:** iOS apps recompose (`/playbook:upgrade` on the plugin, or
compose from the bumped submodule). Non-iOS repos aren't affected.

---

## 2026-10-22 — Plugin `v1.2.0` — contract minor tag

Bumps `.claude-plugin/plugin.json` from `1.1.0` to `1.2.0`. After this merges, the merge
commit gets the tag `playbook--v1.2.0`; tag and manifest versions stay equal. Cached plugin
installs refresh only when the manifest version changes, so until now `/playbook:upgrade`
recomposed the 1.1.0 source and would have rolled back the autonomy changes below.

It's a minor release. Autonomy stays off unless the owner sets `PLAYBOOK_AUTONOMY=on`; the
drift fixes listed below change behavior everywhere.

**What a 1.1.0 consumer gets** (the dated entries below have the details):
- **Core block:** "Autonomy", "Second opinions" and "Code Review Rules"; `MANUAL-TASKS.md`
  items marked `approve`, `do` or `decide`; checkpoints commit and push only under autonomy.
- **Commands:** `/wrapup`, `/upgrade`, `/conform`, `/curate`, `/context-health` and
  `/playbook:upgrade` act on their own recommendation under autonomy and ask otherwise.
  `/status` lists unchecked `MANUAL-TASKS.md` items first.
- **Drift fixes, in effect now:** `/deploy` and `/release` never push `main` (fastlane
  commits go through a `chore/` PR), and `/preflight` expects `main`.
- **Fixes in this release:**
  - "Second opinions" now says to resolve `PLAYBOOK_HOME` the way "Playbook lessons" does,
    so the local Codex review also works when the variable lives only in
    `~/.config/playbook/config`.
  - Under autonomy, `/conform` still applies the auto-fixable items, but parks
    STALE_CORE_BLOCK for the user: re-rendering the core block changes the Autonomy
    guardrails.

**Files affected:** `.claude-plugin/plugin.json` (`version` `1.1.0` → `1.2.0`);
`core/agents-core.md` (one "Second opinions" sentence); `.claude/commands/conform.md` (step 4).

**What to do in your project:**
- **iOS apps on the marketplace plugin:** update the plugin, run `/playbook:upgrade`, and read
  the diff before committing. Flara was already recomposed from this source, so expect no
  diff there.
- **Submodule and symlink bridges:** re-render the core block (one sentence changed) and recompose or relink `/conform`.

---

## 2026-10-22 — Autonomy, lean: auto mode and native rules, no sandbox

The sandbox from the two entries below fenced the whole home folder from shell commands. It
needed a growing exemption list, kept Claude from editing its own settings, and prompted on
routine steps. This entry removes it, along with the guard hook, the installer and the
private word list. Autonomy now rests on Claude Code's auto mode, a few native rules and one
switch.

- **Switch:** the core "Autonomy" section applies when `~/.config/playbook/config` sets
  `PLAYBOOK_AUTONOMY=on` and the project doesn't set `autonomy: off`. The guard file no
  longer matters.
- **Reviews:** a merge needs one Codex review with no open finding that meets the bar in a
  new core `## Code Review Rules` section: data loss, publishing something private,
  irreversible actions, or a broken routine workflow. The GitHub Codex bot reads that heading
  from `AGENTS.md` and reviews once when a PR opens. "`ready to merge` within 3 rounds" is
  gone.
- **Second opinions:** a new core section runs `tools/codex-review.sh` once before building
  a plan with several moving parts, and after two failed attempts at the same problem. Its
  findings never gate a merge.
- **Settings:** `settings/autonomy.json` keeps deny rules for force pushes (`+` refspecs
  included) and explicit pushes to `main`. An auto-mode block covers pushing `main` in any
  other form, such as a bare `git push` while it's checked out. Ask rules cover the fastlane
  lanes that reach App Store Connect.
- **Personal folders:** Claude Code keeps stock access. `codex-review.sh` still has the OS
  deny Codex reads of personal folders, and now keeps a repo inside one of them readable.

**Files affected:** `core/agents-core.md` (the sandbox Git bullet is gone; new Autonomy switch
and checklist item; new "Second opinions" and "Code Review Rules"); `settings/autonomy.json`;
`tools/codex-review.sh` (runs from `$PLAYBOOK_HOME`; sandbox notes and the prompt-path check
removed; nested-repo carve-out); `tools/autonomy-guard.py`, `tools/install-autonomy.py` and
their tests removed; `REFACTOR-PLAN.md`.

**In your project:** re-render the core block (`/upgrade`, or re-run `bridge-symlink.sh` for
non-iOS repos). If you installed the earlier settings, restore your `settings.json.bak-*`
backup and merge `settings/autonomy.json` by hand. Delete `autonomy-guard.py`, the installed
`codex-review.sh` copy and `pii-words.txt` from `~/.config/playbook/`.

---

## 2026-10-22 — Autonomy settings: exempt the commands the sandbox breaks

> **Superseded by:** 2026-10-22 — Autonomy, lean. The sandbox and its exemptions are gone;
> ignore the standalone-command rule and the installer step.

The first canary run of the autonomy settings found three breaks inside Claude Code's
sandbox:
- `git push` couldn't authenticate, because the macOS keychain is unreachable;
- `gh` couldn't read its own config;
- `simctl` couldn't reach `CoreSimulatorService`, so iOS simulator builds and tests failed.
- Python couldn't load packages from `~/Library/Python` (user installs such as pytest),
  because the read fence covers the whole home folder.

`settings/autonomy.json` now runs `git push`, `git fetch`, `git pull`, `git clone`,
`git ls-remote`, `gh`, `xcodebuild`, `swift build`/`test`/`package` and `xcrun simctl` outside
the sandbox. The deny and ask rules and the guard hook still check
them before they run, which matches how they ran before the settings existed. Sandboxed
commands may also read `~/Library/Python`, which holds user-installed Python packages.
The broader `~/Library/Developer` and `~/Library/Caches` grants are gone, since
`xcodebuild` runs outside the sandbox and other apps keep data in those folders.
- An exemption matches only a standalone command, so the core "Git" rules now say to run
  these commands on their own, with no `cd … &&`, `git -C`, chains or pipes.
- `xcodebuild` and SwiftPM builds run repo build scripts and plugins unsandboxed. That's the same exposure as the
  Xcode MCP, which already runs outside the sandbox.
- The Codex reviewer is exempt only when invoked exactly as
  `~/.config/playbook/tools/codex-review.sh <prompt> <name>`, with no prefix or chain.
  `codex-review.sh` now says so.

**Files affected:** `settings/autonomy.json`; `core/agents-core.md` (one Git bullet); `tools/codex-review.sh` (header, plus a
`CODEX_REVIEWS_DIR` output override for tests); `tests/test_install_autonomy.py`, which now
passes inside the sandbox.

**In your project:** re-render the core block (one new Git bullet). The owner re-runs
`tools/install-autonomy.py`, which adds the new entries to `~/.claude/settings.json`. The
installer only adds entries. If you installed the earlier template, delete
`sandbox.filesystem.allowWrite` and the `~/Library/Developer` and `~/Library/Caches`
`allowRead` entries by hand, or restore the `settings.json.bak-*` backup first.

---

## 2026-10-22 — Autonomy guardrails: settings template, guard hook, installer

> **Superseded by:** 2026-10-22 — Autonomy, lean. The guard hook, installer and word list are
> removed and the settings are trimmed; ignore the install steps.

This adds the pieces the core "Autonomy" policy waits for. Installing them doesn't turn
autonomy on: the installer writes `PLAYBOOK_AUTONOMY=off`, and the owner switches it on after
a canary run.

**Files affected:**
- `settings/autonomy.json` (new), the user-level Claude Code settings:
  - `blockReadsOutsideWorkingDirectories`, and a sandbox that can't read personal folders and
    can write only to the project, temp and toolchain caches;
  - `deny` rules for force pushes and pushes to `main`;
  - `ask` rules for fastlane, releases, workflow dispatch, repo settings, secrets and
    simulator wipes;
  - the guard hook.
- `tools/autonomy-guard.py` (new), the PreToolUse hook:
  - it denies pushes to `main` or the default branch, force pushes and protected-branch
    deletions in any spelling, plus public pushes whose commits contain a secret or a word
    from the owner's private list;
  - it asks for tag pushes, `gh api` writes, and, while autonomy is off, commits, pushes,
    PR creation and merges;
  - it denies Edit/Write into the playbook from other projects, except Edits that append
    to `inbox.md`.
- `tools/install-autonomy.py` (new), the installer. It shows a diff, then:
  - merges the settings (extending lists) after backing up `settings.json`;
  - copies the guard and `codex-review.sh` to `~/.config/playbook/tools/`;
  - creates an empty `pii-words.txt`;
  - adds `PLAYBOOK_AUTONOMY=off`.

  `--dry-run` writes nothing. Re-running is safe.
- `tools/codex-review.sh` (new in the repo), the Codex reviewer:
  - it checks its arguments;
  - Codex runs under a `:workspace`-based permissions profile that denies reads of the same
    personal folders, which the OS enforces;
  - model, effort and tier can be overridden.
- `core/agents-core.md`: the guard file is `autonomy-guard.py`, not `.sh`.
- `tests/test_autonomy_guard.py`, `tests/test_install_autonomy.py` (new): 39 tests.

**In your project:** re-render the core block (one filename changed). Nothing else; the
installer is a one-time, per-machine step run by the owner.

---

## 2026-10-22 — Autonomy policy: stop asking about routine, reversible work

> **Partially superseded by:** 2026-10-22 — Autonomy, lean. `PLAYBOOK_AUTONOMY=on` alone
> switches autonomy on, and a merge needs one Codex review with no finding over the "Code
> Review Rules" bar instead of `ready to merge`.

The core gains an "Autonomy" section. When it applies, sessions no longer ask before routine
work. They commit to a task branch, push feature branches, open PRs, and merge a PR that
passes a checklist: tests and lint, CI when the repo has it, current `main`, and Codex's
`ready to merge`. A fixed list of actions still needs the user. Sessions park those in
`MANUAL-TASKS.md`, keep working, and send one notification when nothing else is left. The
autonomy steps stay off until the guard is installed (a later PR); until then every command
asks as before. The drift fixes below apply right away.

**Files affected:**
- `core/agents-core.md`:
  - a new "Autonomy" section: when it applies, the merge checklist, what always needs the
    user, the public-repo text check, and never stopping on a question;
  - checkpoints commit and push only under autonomy;
  - `MANUAL-TASKS.md` now also holds approvals and decisions, each marked `approve`, `do`
    or `decide`.
- `.claude/commands/wrapup.md`:
  - never commit or push the default branch;
  - a failing gate is parked under autonomy;
  - PRs are created and, if they pass the checklist, merged under autonomy.
- `.claude/commands/upgrade.md`, `conform.md`, `curate.md`, `plugin/commands/upgrade.md`:
  each step that asks now acts on its own recommendation under autonomy. It asks as before
  otherwise, including when the core block has no "Autonomy" section yet. `/curate` parks
  any adoption that touches a guardrail.
- `.claude/commands/context-health.md`: under autonomy, an unhealthy session commits and
  pushes a checkpoint, without opening or merging a PR.
- `.claude/commands/status.md`: unchecked `MANUAL-TASKS.md` items are listed first, and the
  briefing recommends the next item. It still changes nothing.
- Under autonomy only:
  - `packs/ios/command-profile.md`: `[skip ci]` stays off the last push before a merge.
  - `packs/ios/rules/metadata-translation.md`: translations are approved once, at the
    upload.
- Drift fixes, in effect now:
  - `packs/ios/commands/deploy.md`, `release.md`: no more pushing `main` after an upload.
  - `packs/ios/commands/preflight.md`: the git check expects `main`, matching `/deploy` and
    `/release`.
  - `packs/python/command-profile.md`: a failing test gate follows `/wrapup` stage 4.
  - `core/rules/git-workflow.md`: no hardcoded co-author line.
  - `ios-project-playbook.md`: merges go through PRs and ship nothing; no hardcoded
    co-author trailer; the `[skip ci]` note matches the pack.
- `COMMANDS-ARCHITECTURE.md`: documents the `autonomy: off` fact.
- `tests/`: the legacy compose fixture covers the new wording.

**In your project:**
- Opted-in projects: re-render the core block (`/upgrade`, or re-run `bridge-symlink.sh`
  for non-iOS repos).
- Composed iOS projects: recompose to pick up the command and pack changes.
- Plugin installs pick it up at the next plugin version.
- If merging to `main` deploys something live, add `autonomy: off` to `.claude/project.yml`,
  or note which paths are live in `AGENTS.md`.

---

## 2026-10-08 — New projects start in the `AGENTS.md` layout, on Xcode 27.1

`bootstrap.sh` now creates new iOS projects in the layout all six existing projects moved to
in Stage 1c (Step 5), and stops pinning Xcode 26.3.

- **Instructions file:**
  - Before compose runs, `bootstrap.sh` writes `AGENTS.md` from `CLAUDE-TEMPLATE.md` and makes
    `CLAUDE.md` a relative symlink to it. The template's empty core markers opt the project in,
    so compose renders the core block into `AGENTS.md` and copies only the ios pack's rules.
  - A missing template now stops bootstrap instead of skipping the file, so a new project
    can't silently start in the legacy layout.
  - `CLAUDE-TEMPLATE.md` takes the wording Flara and TeeWye adopted: the `AGENTS.md` title and
    intro, the markers, a pointer to the generated core, the Current State note, and
    `AGENTS.md` plus the symlink in the project tree. Its `##` sections are unchanged, so
    `/conform` Check D reads it as before.
- **Xcode 27.1** (needed to build for iPhone Duo):
  - `project.yml`'s `xcodeVersion` and every workflow's `xcode-select` move to 27.1.
    `build-check.yml` gets the select step it lacked.
  - The workflows run on GitHub's `xcode-27` runner, because `macos-26` has no Xcode 27.
    `xcode-27` is still a preview image: jobs may queue, and its label may change at GA.
  - In image 20261006, `Xcode_27.1.app` is the 27.1 beta (27A9269); Apple's RC is 27A9275.
    CI selects that beta. Building and uploading on that image are unverified until a new
    project's first run, and the TestFlight and release lanes may be refused until GitHub
    installs a non-beta 27.1.
  - `build-check.yml` builds for `generic/platform=iOS Simulator` instead of a named
    simulator, since the `xcode-27` image has no iPhone 17 Pro. `PRIMARY_SIM` still sets the
    local build and test simulator.
- **`tests/test_compose_agents_md.py`:** two new tests (39 in all).
  - Bootstrap's own instructions-file and compose lines produce a valid, idempotent opted-in
    layout with every template section.
  - `xcodeVersion`, each job's `xcode-select` and the runner label agree.

**In your project:** nothing to do. Only what `bootstrap.sh` creates changes; composed output
is unchanged. Apps that pin Xcode 26.3 in their own workflows (Flara, TeeWye, broadsheet)
move in their own PRs.

---

## 2026-10-07 — Plugin `v1.1.0` — contract minor tag

Bumps `.claude-plugin/plugin.json` from `1.0.1` to `1.1.0`. After this merges, the merge
commit gets the tag `playbook--v1.1.0`, the third marketplace **contract** tag. Tag version
and manifest version stay equal, following the v1.0.0 convention. Apps on the plugin have
been stuck on the June 1 source. This plugin declares a version, so new commits alone don't
refresh its cached installs; they refresh when the manifest version changes. This release
ships everything merged since.

It's a minor release: nothing below breaks a 1.0.1 project, and nothing needs a migration.
Most changes add something or are opt-in. A few change existing behavior in every project:
the attribution line, the `WORKLOG.md` entry format, and `/test` stopping on an unresolved
scheme. The `/playbook:upgrade` interface and the plugin layout haven't changed. A project without the
`AGENTS.md` markers still composes the legacy way and never calls Python.

**What a 1.0.1 consumer gets** (the dated entries below have the details):
- **New iOS pack rules:**
  - `wwdc26-ios27.md`, for iOS 27 and Xcode 27 awareness (2026-06-10)
  - `app-intents.md` and `simulator.md` (2026-06-04)
- **Changed iOS pack rules:**
  - `build-deploy.md`: a Ruby and bundler PATH section (2026-06-03), plus the Xcode 27 MCP
    names (2026-06-10)
  - `metadata-translation.md`: the two-surface split and the `TRANSLATION.md` glossary
    (2026-06-10)
  - `wwdc25-ios26.md`: its date header now defers to the iOS 27 rule (2026-06-10)
  - `screenshot-pipeline.md`: simulator state hygiene (2026-06-04)
  - `testing.md`: error-path testing (2026-06-04)
  - `asc-troubleshooting.md`: one sentence on checking fastlane and ASC behavior at the source
    (2026-10-01)
- **Compose:**
  - The scheme in the composed `xcodebuild` build and test lines is now filled in, from
    `XCODE_SCHEME` or else `project.yml`'s `name:`. Before this, `[APP_NAME]` was never
    replaced (2026-10-05).
  - Before writing anything, compose now checks that its sources exist, including each pack's
    `required.txt` (2026-10-01).
  - There's an opt-in `AGENTS.md` core block for projects that carry the markers (2026-10-01).
- **Commands:**
  - Commands now read and write "the instructions file": `AGENTS.md` when it has the markers,
    otherwise `CLAUDE.md` (2026-10-01).
  - `/wrapup` no longer hardcodes a `Co-Authored-By` line, and writes `WORKLOG.md` entries
    (when the project has that file) as `## [DATE] — [session focus]` (2026-10-01).
  - The iOS profile's `/test` step reports a scheme left as `[APP_NAME]` as an unconfigured
    runner instead of guessing (2026-10-05).
  - `/release` step 7 gets the Homebrew Ruby prefix, like steps 3 and 6 (2026-06-03).
  - `/conform` gains STALE_CORE_BLOCK, DUPLICATE_CORE and a shared scheme check (2026-10-01,
    2026-10-05).
- `bridge-symlink.sh` also understands the opt-in now (2026-10-05). Plugin consumers don't use
  that script.

**Files affected:**
- `.claude-plugin/plugin.json`: `version` `1.0.1` → `1.1.0`.
- `CHANGELOG.md`: restores the heading of the `v1.0.1` entry below, which a June edit had
  dropped.

**What to do in your project:**
- **iOS apps on the marketplace plugin:** update the plugin, run `/playbook:upgrade`, then read
  the diff before committing. Coming from 1.0.1, expect three new rule files
  (`wwdc26-ios27.md`, `app-intents.md` and `simulator.md`), several changed rules and commands,
  and the real scheme on the composed `xcodebuild` lines when it resolves. If it doesn't,
  compose warns and leaves `[APP_NAME]`; set `XCODE_SCHEME` in `.env.project`. Opting in to
  `AGENTS.md` is a separate step that each project takes in its own Stage 1c rollout PR.
- **Submodule and symlink bridges:** nothing to do. They don't read the plugin version.

## 2026-10-05 — `bridge-symlink.sh` understands the `AGENTS.md` opt-in

Non-iOS repos are bridged with live symlinks. A rule symlinked from outside the repo didn't
load on current Claude Code without an external-import approval, so the core rules weren't
reliably reaching devpulse, shotsmith or c3d. This prepares those repos for the `AGENTS.md`
layout (Stage 1c Step 0(a)).

- **Opted-in repos** (their `AGENTS.md` carries the playbook core markers):
  - The script validates the layout with `compose-agents-md.py check` before changing
    anything; an invalid layout leaves the repo untouched.
  - It links the universal commands and the pack profile as before, renders the block into
    `AGENTS.md`, and only then removes its own known core-rule links. So a failure never leaves
    a repo with neither the links nor the block.
  - Real files and other symlinks are kept, with a warning that `/conform` will report them as
    DUPLICATE_CORE.
  - The block is a rendered copy: re-run the script to refresh it.
- **Every run, both modes:**
  - The sibling layout (repo and playbook share a parent) is checked before anything changes.
    Previously a non-sibling repo got dangling links and then an abort.
  - Any later failure, whether a link that can't be created or re-pointed, a dangling link, or
    a failed render, is reported as possibly partial. Nothing is restored automatically.
  - The script prints the playbook revision it used, marked `+uncommitted` when the source has
    uncommitted edits.
- **Unmarked repos** with a valid layout get exactly the same links as before.
- **`tests/test_bridge_symlink.py`** (new): 11 tests.
  - Legacy links identical to `d525afb`; known core links replaced by the block; idempotence;
    block refresh.
  - A real file or a foreign symlink kept; an invalid layout changing nothing; a partial failure
    reported.
  - A failed command link reported as partial with the core links kept; a non-sibling layout
    changing nothing; the `+uncommitted` revision flag.
  - The last three fail against the first version of this change.

**Files affected:** `bridge-symlink.sh`, `tests/test_bridge_symlink.py`.

**What to do in your project:**
- Nothing yet. Non-iOS repos opt in during their own Stage 1c rollout steps (devpulse first).

## 2026-10-05 — Compose fills the Xcode scheme in the build and test lines

`packs/ios/rules/testing.md` and `build-deploy.md` shipped `xcodebuild … -scheme [APP_NAME]`,
and compose never filled it in. The iOS profile told `/test` that the line already carried the
project's scheme, so every composed iOS app had an unrunnable test command. The teewye canary
surfaced it.

- **New `resolve-xcode-scheme.sh`** prints the scheme as one shell word, or nothing.
  - **Source:** `XCODE_SCHEME` from the environment (composing callers load `.env.project`
    first), otherwise `project.yml`'s first top-level `name:`.
  - **Supported forms:** plain, double-quoted without escapes, or single-quoted (`''` = `'`), with
    an optional trailing comment. Empty, comment-only and every other YAML form count as
    unresolved.
  - **Quoting:** a name with anything outside `[A-Za-z0-9._+-]` is single-quoted, so
    `"Demo & Co"` becomes `'Demo & Co'`, one argument.
- **`compose-claude.sh`** substitutes that output for `[APP_NAME]` in those two rules. When the
  output is empty, it leaves the placeholder and prints a warning. The resolver is a required
  source, checked before writing.
- **`/conform`** gets the expected scheme from the same script (after loading `.env.project` the
  way compose's callers do), for both Check A and its auto-fix, so the two can't drift.
- **The iOS `command-profile`** `/test` step reports an unresolved placeholder as an
  unconfigured runner instead of guessing.
- **`bootstrap.sh`** composes with `XCODE_SCHEME` cleared. A new project's scheme is the
  `project.yml` it just wrote (`name:` and target are `$APP_NAME`), and that's what `/conform`
  resolves in a project with no `.env.project` of its own. So a value from the playbook-side
  setup file or the shell can't make the two disagree.
- **Tests:** the composed `xcodebuild` lines are split as a shell would split them, and the
  `-scheme` argument must be exactly the intended name.
  - Resolved cases: spaces, `&`, quoted `#`, apostrophes, `$()`/backticks, trailing whitespace,
    CRLF, and an `XCODE_SCHEME` override.
  - Unresolved forms: no `project.yml`, empty, comment-only, anchor, escaped, flow, nested-only.
  - Compose inserts exactly the resolver's output, and a missing resolver is rejected.
  - Bootstrap's real compose line, with `XCODE_SCHEME` set in the shell, gives the same scheme
    `/conform` resolves.
  - A project's own `.env.project` `XCODE_SCHEME` gives the same result through
    `/playbook:upgrade`'s sequence and `/conform`'s.
  - Copies of Flara, broadsheet and teewye resolve to `Flara`, `Broadsheet` and `TeeWye`.

**Files affected:** `resolve-xcode-scheme.sh` (new), `compose-claude.sh`, `bootstrap.sh`,
`.claude/commands/conform.md`, `packs/ios/command-profile.md`, `tests/test_compose_agents_md.py`,
`tests/fixtures/legacy-intended.diff`.

**What to do in your project:**
- iOS apps: recompose (`/playbook:upgrade`, or your bridge's compose) to get a runnable test and
  build line.
- If your scheme differs from `project.yml`'s `name:`, set `XCODE_SCHEME` in the project's own
  `.env.project` and recompose. Bootstrap ignores `XCODE_SCHEME`, because the project it
  generates always has `$APP_NAME` as its scheme.

## 2026-10-01 — AGENTS.md opt-in: a generated core block (canary)

Projects can now keep their instructions in `AGENTS.md`, with `CLAUDE.md` reduced to a
relative symlink to it (`ln -s AGENTS.md CLAUDE.md`). That layout was the only one tested
that loads the same in Codex, current Claude Code and Xcode's built-in Claude (2.1.154,
which predates Claude Code's own AGENTS.md support), whether launched from the repo root or
a subdirectory. A `CLAUDE.md` containing `@AGENTS.md` loaded `AGENTS.md` from the repo
root, but not in fresh, unapproved headless test launches from a subdirectory. Claude Code
documents an approval step for imports outside the working directory; whether an interactive
approval restores nested loading was not tested.
`AGENTS.md` carries a compact, generated "Shared workflow" block between fixed markers that
replaces the six `core/rules/` files.

- **`core/agents-core.md`** (new) is the source of the block: 60 lines, about 3.7 KB,
  replacing about 12 KB of core rules. It applies the review's behavior fixes: no automatic
  commit and push when a session degrades, attribution from host settings instead of a
  hardcoded co-author line, commits split by logical change instead of "~3 files", and
  provider-neutral wording.
- **`compose-agents-md.py`** (new) plus **`compose-claude.sh`**: a project opts in when its
  `AGENTS.md` contains `<!-- playbook:core:begin -->` and `<!-- playbook:core:end -->`.
  - Compose validates the whole layout before writing anything: exactly one of each marker,
    in order; `AGENTS.md` is a regular file; `CLAUDE.md` is a symlink whose target is
    exactly `AGENTS.md`, with any other symlink or file rejected; no `.claude/CLAUDE.md`.
  - It then replaces only the bytes between the markers and copies only pack rules.
  - Any invalid layout stops with no file changed.
  - Unmarked projects compose exactly as before and never invoke Python.
- **Compose checks its sources before writing, for every project.** The pack directory, the
  pack's new `required.txt` manifest (`packs/{ios,python}/required.txt`), the universal
  commands, `core/rules` (legacy) and the generator (opted-in) must all be present.
  - A missing one stops compose with nothing written. Before, a deleted `packs/ios/rules/`
    composed silently with no iOS rules.
  - A failure after writing begins is reported as possibly partial. Compose doesn't restore
    files itself.
- **Commands** (`/wrapup`, `/status`, `/inbox`, `/conform`, `/upgrade`,
  `/playbook:upgrade`, the iOS `command-profile`, `/deploy`, `/release`, `/feature`,
  `/review`) now read and write "the instructions file". That's `AGENTS.md` when it carries
  the markers, otherwise `CLAUDE.md`, so legacy projects behave as before.
  - `/wrapup` never edits the block, and writes to `AGENTS.md` itself. It also drops the hardcoded
    `Co-Authored-By` line in every project, and gains the worklog entry format.
  - `/conform` audits the block (STALE_CORE_BLOCK) and flags leftover core rules
    (DUPLICATE_CORE) without re-creating or auto-deleting them.
  - `/upgrade` never restores `core/rules/` into an opted-in project.
- **`packs/ios/rules/asc-troubleshooting.md`** gains one sentence: verify fastlane/ASC
  behavior against the installed source or the API. This keeps that instruction for
  opted-in projects, which no longer load `assertion-discipline.md`.
- **`tests/test_compose_agents_md.py`** (new): 30 acceptance tests.
  - Legacy output is pinned to a reviewed diff (`tests/fixtures/legacy-intended.diff`) against
    the pre-canary base.
  - Block rendering, idempotence, and CRLF and final-newline preservation.
  - Rejected layouts and missing sources must leave the tree unchanged.
  - A failure after writing begins is reported as possibly partial.

**Files affected:** `core/agents-core.md`, `compose-agents-md.py`, `compose-claude.sh`,
`packs/{ios,python}/required.txt`, `packs/README.md`, `tests/test_compose_agents_md.py`,
`tests/fixtures/legacy-intended.diff`, `.claude/commands/{wrapup,status,inbox,conform,upgrade}.md`,
`plugin/commands/upgrade.md`, `packs/ios/command-profile.md`,
`packs/ios/commands/{deploy,release,feature,review}.md`, `packs/ios/rules/asc-troubleshooting.md`.

**What to do in your project:**
- Nothing yet. This is a canary, so **don't opt projects in** until the teewye trial passes and
  the rollout is approved. Recomposing a legacy project picks up only the wording, attribution
  and ASC-sentence changes above.

## 2026-06-10 — Xcode 27 / WWDC26 agent-tooling wave: new awareness rule, localization split, first-party skills

Apple announced Xcode 27 + the iOS 27 betas at WWDC26 (2026-06-08): seven first-party
agent skills (exportable for any agent), agent-driven String Catalog localization,
Device Hub, and new frameworks (Foundation Models additions, Core AI). All claims below
were verified hands-on against beta build 27A5194q — re-verify at GM.

- **New `packs/ios/rules/wwdc26-ios27.md`** — platform awareness (iOS 27 / Xcode 27 /
  Swift 6.4 exist; Xcode 27 is Apple-silicon-only), the SDK-27 `@State`-is-now-a-macro
  source break (the obvious reorder fix is wrong — Apple's `swiftui-whats-new-27` skill
  is the authority), the verified skills-export command
  (`xcrun mcpbridge run-agent skills export` — blogs citing `xcrun agent skills export`
  are paraphrasing), where each agent discovers exported skills (**Claude Code does not
  read `~/.agents/skills`** — link into `~/.claude/skills`), and the new `xcode-tools`
  MCP tool families (device interaction, String Catalog localization; session-scoped to
  a workspace tab).
- **`wwdc25-ios26.md`** — "current date context" header now defers to the new rule (one
  home for "what's current"); its iOS-26 scar tissue is unchanged.
- **`metadata-translation.md`** — new "Two translation surfaces" section: in-app
  `.xcstrings` translation now has a first-party owner (Xcode 27's localization agents);
  this rule keeps owning ASC metadata. Adds the **`TRANSLATION.md` glossary contract** —
  one project-level glossary (chosen terms, do-not-translate list, regional variants
  like es-ES vs es-419, Apple's per-locale product names) consumed by *both* surfaces:
  Xcode's agents auto-read it via `CLAUDE.md`, and the `/release` metadata pass reads it
  too. Apple bundles locale style guides for 16 locales but none for Spanish/Portuguese,
  so for es/pt apps the glossary is the only style authority.
- **`build-deploy.md`** — the Xcode MCP Bridge entry now names `xcrun mcpbridge` and the
  Xcode 27 additions.
- **`claude-code-plugins-setup.md`** — new "Notable Tool Updates (June 2026)" section:
  `run-agent` (Xcode launches an Apple-signed Claude binary with an injected
  `xcode-tools` MCP config), the skills export, and the new tool families.

Verified with the byte-identical iOS compose-diff gate: only the new rule plus
`wwdc25-ios26.md`, `metadata-translation.md`, and `build-deploy.md` differ.

**Files affected:**
- `packs/ios/rules/wwdc26-ios27.md` — new.
- `packs/ios/rules/wwdc25-ios26.md` — date-context header defers to the new rule.
- `packs/ios/rules/metadata-translation.md` — two-surface split + `TRANSLATION.md` glossary contract.
- `packs/ios/rules/build-deploy.md` — MCP list names `xcrun mcpbridge` + Xcode 27 additions.
- `claude-code-plugins-setup.md` — June 2026 tool updates section.

**What to do in your project:**
- Run `/playbook:upgrade` (marketplace-bridged apps) to pick up the rules.
- Once you install Xcode 27: export the skills once per machine
  (`xcrun mcpbridge run-agent skills export --output-dir ~/.agents/skills --replace-existing`
  with Xcode running) and link the ones you want Claude Code to see into `~/.claude/skills/`.
- Multi-locale apps: create a `TRANSLATION.md` glossary and reference it from the
  project `CLAUDE.md` — both Xcode's localization agents and `/release` metadata
  translation will honor it. Especially valuable for es/pt locales.

## 2026-06-04 — Promote four iOS scar-tissue lessons into pack rules

Four hard-won lessons that had accrued as one app's Claude Code project memory are iOS-general,
so they move into the iOS pack where every app inherits them instead of each re-deriving the same
bug. Two new rules and two rule additions:

- **New `packs/ios/rules/app-intents.md`** — `AppShortcutsProvider` is hard-capped at 10 entries
  (enforced by `appintentsmetadataprocessor` at build time, invisible to SourceKit), and AppShortcut
  *dispatch* can fail on the simulator even for a shipping config — verify on a real device.
- **New `packs/ios/rules/simulator.md`** — install over a booted sim, never uninstall (uninstall
  cascades and wipes pinned widgets / Control Center / container state); and never strip entitlements
  with `CODE_SIGNING_ALLOWED=NO` or `CODE_SIGN_IDENTITY="-"` on entitlement-gated apps (CloudKit/MapKit/
  WeatherKit/App Attest trap at init).
- **`screenshot-pipeline.md`** — new "Sim state hygiene before XCUITest captures": reset persisted
  global `AppleLanguages`/`AppleLocale` + the app's appearance default before a capture run, or launch
  args lose and shots come out wrong theme/locale.
- **`testing.md`** — test the error paths with a throwing test double, not just the happy path
  (silent `catch` blocks have shipped and only surfaced on-device).

Verified with the byte-identical iOS compose-diff gate: only the two new rule files plus
`screenshot-pipeline.md` and `testing.md` differ.

**Files affected:**
- `packs/ios/rules/app-intents.md` — new.
- `packs/ios/rules/simulator.md` — new.
- `packs/ios/rules/screenshot-pipeline.md` — added the sim-state-hygiene section.
- `packs/ios/rules/testing.md` — added the error-path testing section.

**What to do in your project:**
- **iOS apps:** recompose (`/playbook:upgrade`, or your bridge's compose) to pick up the two new
  always-on rules and the two additions. No code change required — these are guidance/defense.

## 2026-06-03 — Document the Ruby/bundler PATH requirement in the iOS build-deploy rule

`/deploy` and `/release` ran fine, but **ad-hoc `bundle exec fastlane` calls** (outside those
commands) failed with a bundler-version error — they resolved to macOS system Ruby 2.6, which lacks
the bundler 4.0.3 that `Gemfile.lock` pins. Root cause: macOS `path_helper` (run by `/etc/zprofile`
in every login shell, including the agent's) front-loads `/usr/bin` ahead of
`/opt/homebrew/opt/ruby/bin`, so it defeats a Homebrew-Ruby prepend that lives only in `~/.zshenv`
(which runs *before* path_helper). The iOS pack was internally inconsistent and hid this: `deploy.md`
and `release.md` already prefixed their lanes with `export PATH="/opt/homebrew/opt/ruby/bin:$PATH"`,
but `build-deploy.md` — the always-loaded rule Claude consults to compose a bundler command ad hoc —
showed bare `bundle exec`. `build-deploy.md` now carries a **Ruby & bundler environment** section
naming the durable fix (one line in `~/.zprofile`, which runs *after* path_helper) and the ad-hoc
prefix; the one bare lane in `release.md` (step 7, `upload_screenshots`) was reconciled to match
steps 3/6. Verified with the byte-identical iOS compose-diff gate: only `.claude/rules/build-deploy.md`
and `.claude/commands/release.md` differ.

**Files affected:**
- `packs/ios/rules/build-deploy.md` — new "Ruby & bundler environment" section; the "Manual
  alternative" snippet now carries the Homebrew Ruby prefix.
- `packs/ios/commands/release.md` — step 7 (`upload_screenshots`) prefixed to match steps 3/6.

**What to do in your project:**
- **The durable fix is per dev machine, not a repo file:** add `export PATH="/opt/homebrew/opt/ruby/bin:$PATH"`
  to `~/.zprofile` (after the `brew shellenv` line, so it runs after path_helper). One line fixes Ruby
  for **every** repo in both your terminal and the agent's shell — no per-command prefix needed.
  Confirm with `zsh -l -c 'bundle -v'` → should print `4.0.3`.
- **iOS apps:** recompose (`/playbook:upgrade`, or your bridge's compose) to pick up the rule note. It's
  documentation/defense — the machine fix above is what actually resolves the failure.

## 2026-06-01 — Plugin `v1.0.1` — contract patch tag

Bumps `.claude-plugin/plugin.json` from `1.0.0` to `1.0.1` and tags `playbook--v1.0.1`, the second
marketplace **contract** tag (after `playbook--v1.0.0`). This is a patch release: no change to the
`/playbook:upgrade` interface, plugin layout, or compose behavior — it just rolls up the iOS
`build-deploy.md` pointer fix below into a pinnable version so consumers on `autoUpdate: true` pick it
up and pinned consumers can move deliberately. The tag version matches the manifest version, per the
v1.0.0 convention.

**Files affected:**
- `.claude-plugin/plugin.json` — `version` `1.0.0` → `1.0.1`.

**What to do in your project:**
- **iOS apps on the marketplace plugin:** nothing required; `autoUpdate` pulls the new source. Run
  `/playbook:upgrade` when you want the recomposed `.claude/` (only the corrected build-deploy pointer
  changes).

## 2026-06-01 — Fix dangling `_playbook/` doc pointer in the iOS build-deploy rule

The iOS `build-deploy.md` rule pointed at `` `_playbook/claude-code-plugins-setup.md` `` for MCP/plugin
setup. That relative path only resolved when a consuming app had the playbook as a `_playbook` git
submodule. As of Stage 1b Phase 2 (Flara canary, flara-app#56) iOS apps consume the playbook as a
marketplace plugin and have no `_playbook` directory, so the pointer dangled in every composed copy
(and would dangle for broadsheet + teewye on cutover). The setup guide *does* ship with the plugin
(`claude-code-plugins-setup.md` is at the repo root; marketplace `source` is `./`), so the fix points
at it by bare name plus the canonical GitHub URL — transport-invariant across the legacy submodule,
the symlink bridge, the marketplace plugin, and cloud sessions with no local playbook at all. No
submodule-relative path is reintroduced. Verified with the byte-identical iOS compose-diff gate: only
`.claude/rules/build-deploy.md` differs.

**Files affected:**
- `packs/ios/rules/build-deploy.md` — "Available Plugins & MCP Servers" pointer rewritten; the lone
  `_playbook/`-relative pointer in the entire marketplace-transported set (core/rules, packs/*/rules,
  packs/*/commands, command-profile, universal commands) — confirmed by grep.

**What to do in your project:**
- **iOS apps on the marketplace plugin:** run `/playbook:upgrade` to recompose `.claude/`; the only
  change is the corrected pointer in `.claude/rules/build-deploy.md`.
- **iOS submodule / symlink repos:** no action required — the new pointer resolves the same way.

## 2026-06-01 — Stage 1b: playbook now ships as a Claude marketplace plugin (iOS transport)

The shared playbook can now be consumed as a **versioned Claude marketplace plugin** instead of a
pinned `_playbook` git submodule. The plugin bundles `compose-claude.sh` plus the `core/` rules and
per-kind `packs/`, and exposes a single namespaced command, **`/playbook:upgrade`**, that
(re)composes a project's `.claude/` from the *installed plugin*. This is the Stage 1b "graduate iOS
apps to a marketplace" step. Two plugin limits shaped the design: plugin commands are
force-namespaced (so `/status` and friends must **not** ship as plugin commands — they stay
un-namespaced, written by compose), and plugins can't ship always-on `.claude/rules/` (plugin skills
are progressive-disclosure, which the playbook forbids for correctness-critical rules). Keeping
`compose-claude.sh` as the engine — now delivered *by* the plugin — preserves un-namespaced verbs,
always-on **cached** rules, and the existing `__PRIMARY_SIM__` marker substitution, so no
marker→`project.yml` migration is forced. Refresh is **on-demand** (`/playbook:upgrade`), never
automatic on session start; the plugin *source* may auto-update silently (`autoUpdate: true`) but
composed files change only when you run the verb and commit. `/conform` remains the drift detector.
**Release target: plugin `v1.0.0`**, tagged `playbook--v1.0.0` once this lands on `main` — the
first marketplace **contract** tag. From that tag onward, the `/playbook:upgrade` interface, plugin
layout, and compose behavior become a compatibility surface consumers pin to.

**Files affected:**
- `.claude-plugin/marketplace.json` (new) — marketplace `playbook` listing the single plugin
  (`source: "./"`, the repo root).
- `.claude-plugin/plugin.json` (new) — plugin `playbook` v1.0.0; declares only `commands:
  ["./plugin/commands"]`, so nothing else in the repo auto-registers (verified: 1 component,
  ~22 always-on tokens).
- `plugin/commands/upgrade.md` (new) — the `/playbook:upgrade` recompose-from-plugin command;
  resolves the source via `${CLAUDE_PLUGIN_ROOT}` (fallback `$PLAYBOOK_HOME`), reviews the diff,
  never auto-commits, never touches project-owned files.
- `compose-claude.sh` — unchanged; verified self-locating and path-independent (byte-identical
  output whether run from the repo or a simulated plugin cache).

**What to do in your project:**
- **Nothing yet for already-bridged repos.** This ships the marketplace; app cutover is staged.
- **iOS apps (when cut over):** add a committed `.claude/settings.json` registering the `playbook`
  marketplace (`{source: github, repo: xoloUno/claude-code-ios-playbook}`, `autoUpdate: true`) and
  enabling `playbook@playbook`; install the plugin; run `/playbook:upgrade` to recompose; then
  remove the `_playbook` submodule and `.playbook-version`. Flara is the canary; broadsheet +
  teewye follow.
- **Non-iOS symlink repos:** unaffected — they stay on live symlinks.

## 2026-06-01 — `/conform` Check G: catch silently-untracked rule files

`/conform` gained a check for a failure its content-diff (Check A) is blind to: a buggy project
`.gitignore` can silently keep a `.claude/rules/<name>.md` file from being tracked. When that
happens Check A still reports the file OK (its on-disk content matches the playbook) and `git
status` stays clean, so the rule is present in the current checkout but absent from version
control — it vanishes on a fresh clone. The new **Check G** lists each on-disk rule with `git
ls-files --error-unmatch`, then uses `git check-ignore -v` to tell the dangerous gitignored case
(status clean, an ignore pattern matches) apart from a merely untracked-new file, and reports the
offending `.gitignore` path:line:pattern. It is **advisory** — `/conform` surfaces the bad pattern
but never rewrites your project-owned `.gitignore`. This complements `bootstrap.sh`'s earlier
gitignore-anchor fix, which only protected *newly* bootstrapped projects; Check G catches existing
repos that carry the bug invisibly.

**Files affected:**
- `.claude/commands/conform.md` — new **Check G** (untracked rule files); a "Untracked rules" row
  in the report table; step 4/5 mark it HIGH-severity but advisory (excluded from auto-fix because
  the remediation edits the project's `.gitignore`); a closing note that it is detection-only.

**What to do in your project:**
- Nothing to install. **Non-iOS symlink-bridged repos** already serve the updated `/conform` through
  their live symlink; **iOS apps** pick it up on the next `compose-claude.sh <project> ios`. Run
  `/conform` and, if Check G flags a rule, repair the reported `.gitignore` pattern and `git add` the
  file yourself.

## 2026-06-01 — `/test` is now a universal run-the-suite verb; iOS test *generation* → `/gen-tests`

Phase C of the commands refactor generalizes `/test` with the same skeleton-plus-profile pattern
Phase A used for `/status` and `/wrapup`. The old `/test` *generated* Swift Testing tests; it never
ran anything. A universal *run-the-declared-suite* verb is a genuinely different command, so the two
were split rather than overloaded: `/test` now means "run my tests" (the way `npm test` / `cargo
test` / `pytest` mean it), and the iOS test-generation command moved to `/gen-tests`. The universal
`/test` resolves its command in priority order — `project.yml` `test_command`, else the kind
profile's default (`pytest -q` for Python, the `xcodebuild test` line in `testing.md` for iOS) —
and **no-ops cleanly** in a repo with no runner (it reports "no test runner configured" and stops,
the correct outcome for a docs or Dynamo project). This gives every symlink-bridged Python repo a
real `/test` for free (shotsmith runs its declared command) and keeps the iOS generation
behavior intact, just under a clearer name. The bridge now links six universal verbs (added `test`)
and `/conform` Check B/C were updated in lockstep.

**Files affected:**
- `.claude/commands/test.md` — **new** universal skeleton: load-first hook → resolve command →
  scope by `$ARGUMENTS` → run → report PASS/FAIL/SKIPPED. A read-only gate; mutates nothing.
- `packs/ios/commands/test.md` → `packs/ios/commands/gen-tests.md` — the Swift Testing *generation*
  command, renamed, content unchanged.
- `packs/python/command-profile.md`, `packs/ios/command-profile.md` — new `## /test` sections (the
  per-kind run command and how to scope/report it). iOS references the `xcodebuild test` line in
  `.claude/rules/testing.md` so the simulator stays single-sourced.
- `bridge-symlink.sh` — `COMMANDS` now includes `test` (six universal verbs bridged to non-iOS).
- `.claude/commands/conform.md` — Check B expected sets add `test` (iOS + non-iOS); Check C's
  iOS-pack list renames `test` → `gen-tests`.
- `packs/README.md` — command tables + counts (13 → 14 composed commands).

**What to do in your project:**
- **iOS apps:** on the next recompose you gain a universal `/test` (runs `xcodebuild test` per
  `testing.md`) and your old `/test` generation command is now `/gen-tests` — same behavior, new
  name. Nothing breaks; recompose with `compose-claude.sh <project> ios` when convenient.
- **Non-iOS symlink-bridged repos (devpulse, shotsmith, c3d):** re-run
  `<playbook>/bridge-symlink.sh <project> [pack]` once to add the new `test` symlink. A repo that
  declares `test_command` (or has a `tests/` dir) gets a working `/test`; one without (c3d) no-ops
  cleanly. The other five symlinks are unchanged. **`/test` runs `test_command` verbatim, so the
  declared fact must actually run in your environment** — prefer `python3 -m pytest -q` over a bare
  `pytest -q` if the console script isn't guaranteed on PATH (this bit shotsmith on a machine where
  `pytest` wasn't installed as a standalone entry point).

The shared git rule is composed into every iOS app and, since the Phase B symlink bridge,
linked live into every non-iOS repo (devpulse, shotsmith, c3d-bridge-modeler) — yet it still
welded iOS/App-Store specifics into a *core* file: a Swift-only `globs`, a `dev`-centric branch
model, a `ui` commit type, and a session-end block mandating `[skip ci]` local-vs-cloud, a
`CLAUDE.md` "Current State" update, `WORKLOG.md`, and `release-notes-draft.md`. Those session-end
record steps already have a home — the iOS `command-profile.md` `## /wrapup` owns `[skip ci]` and
release notes, and the universal `/wrapup` handles "Current State" / `WORKLOG` *only-if-present* —
so the rule carried a redundant, kind-specific second copy that non-iOS sessions were reading as if
it applied to them. The rule is now universal: broad `globs: **/*`, `main` + `feature/*` / `fix/*`
with `dev` noted as an optional integration branch, the generic commit types (`ui` marked
pack-added), and a one-line pointer that session-end record mutations are driven by `/wrapup` + the
project's `command-profile`. The dead `Remote: github.com/YourOrg/[REPO_NAME]` placeholder — never
substituted in composed or symlinked copies — is dropped.

**Files affected:**
- `core/rules/git-workflow.md` — removed the iOS-isms (Swift globs, `dev`-only strategy, `ui` type,
  the `[skip ci]` / Current-State / `WORKLOG` / release-notes session-end bullets, App-Store tag
  example, dead remote placeholder); deferred session-end record steps to `/wrapup` + the profile

**What to do in your project:**
- **iOS apps:** nothing — `[skip ci]`, release notes, prose-humanizer, and scope already live in
  `packs/ios/command-profile.md`; on the next recompose the rule simply loses its redundant copy.
  Behavior is unchanged.
- **Non-iOS symlink-bridged repos:** nothing to do — the live symlink already serves the cleaned
  rule, so your git guidance no longer carries Swift or App-Store assumptions.

## 2026-06-01 — `.gitignore`: comments on their own lines + anchored scratchpads

The canonical screenshot `.gitignore` block — emitted by `bootstrap.sh` and
documented in `packs/ios/rules/screenshot-pipeline.md` — used **inline trailing
comments** (`fastlane/screenshots/   # raw + framed`). `.gitignore` has no
inline-comment support, so git reads the spaces and `#` text as part of the
pattern and the line matches nothing — a silent no-op that never ignored the
regenerable screenshot dirs. Comments now sit on their own lines, and the
regenerable `fastlane/shotsmith/upload-staging/` dir is ignored alongside
`screenshots/` and `composed/`. Separately, `bootstrap.sh` emitted **unanchored**
`MANUAL-TASKS.md` / `WORKLOG.md`; on case-insensitive macOS (`core.ignorecase=true`)
the first also matched `.claude/rules/manual-tasks.md` (verified with
`git check-ignore`), silently leaving that rule file untracked. Both scratchpad
patterns are now anchored to the project root (`/MANUAL-TASKS.md`, `/WORKLOG.md`).

**Files affected:**
- `bootstrap.sh` — emitted `.gitignore`: anchored scratchpad patterns; screenshot
  comments moved onto their own lines; added `fastlane/shotsmith/upload-staging/`
- `packs/ios/rules/screenshot-pipeline.md` — same comment fix + `upload-staging/`;
  added a caution that `.gitignore` has no inline-comment support

**What to do in your project:**
- Newly-bootstrapped projects get the fix automatically.
- Existing projects: `/upgrade` won't rewrite an existing `.gitignore`, so fix it by
  hand — move any `pattern   # comment` onto its own line, anchor `/MANUAL-TASKS.md`
  and `/WORKLOG.md`, and add `fastlane/shotsmith/upload-staging/`. Then run
  `git check-ignore -v .claude/rules/manual-tasks.md`: a reported match means the
  file was silently untracked — `git add` it once the anchor is in place.

## 2026-06-01 — `bridge-symlink.sh`: live-symlink bridge for non-iOS repos

The non-iOS repos under `~/dev` (devpulse, shotsmith, c3d-bridge-modeler) join the shared
source the way the iOS apps already did — except by **live symlink** rather than a pinned
submodule + composed copies, since they're local interim utilities, not distributed products.
`bridge-symlink.sh <target> [pack]` points a repo's `.claude/` back into this tree: the core
rules, the five universal commands (`status`, `wrapup`, `conform`, `context-health`, `inbox`),
and — only when a `[pack]` is named and ships one — that pack's `command-profile.md`. The links
are relative, so the `~/dev` tree can move and still resolve, and there is no compose step or
version pin: the repo always runs the current shared source. It is surgical and idempotent —
re-running just re-points the links; it never `rm -rf`s `.claude/`, never overwrites a real file
(a bespoke command must be `git rm`'d first), and never touches a project-owned
`settings.local.json`, `project.yml`, or `command-profile.local.md`. Excluded from the bridge:
`capture-manual-surfaces` (iOS-only), `upgrade` (moot when the source is always current), and
`curate` (playbook-only). `/conform` Check B is made bridge-aware to match: on a symlink-bridged
non-iOS repo it now expects exactly those five shared commands and no longer reports the two
intentional exclusions (`upgrade`, `capture-manual-surfaces`) as missing — composed-iOS behavior
is unchanged (it still expects the full set, gated on the `build-deploy.md` iOS heuristic).

**Files affected:**
- `bridge-symlink.sh` — new; the non-iOS symlink bridge (counterpart to `compose-claude.sh`)
- `.claude/commands/conform.md` — Check B made bridge-aware (the bridged five on non-iOS symlink
  repos; `upgrade` / `capture-manual-surfaces` are intentional exclusions there, not drift)
- `CLAUDE.md` — Map section notes the script (this root guide is not distributed downstream)

**What to do in your project:**
- iOS apps: nothing — they stay on the pinned-submodule + `compose-claude.sh` path.
- A non-iOS repo under `~/dev`: bridge or relink its `.claude/` with
  `_playbook/bridge-symlink.sh . [pack]` (e.g. `. python`); pass no pack for a kind-of-one.

## 2026-06-01 — Universal `/status` + `/wrapup` skeleton + per-kind command profiles

`/status` and `/wrapup` collapse from four hand-diverged variants — the playbook repo's
own, the downstream iOS template, and the bespoke c3d and shotsmith copies — into **one
universal skeleton** per command, the same file every project runs. Kind- and
project-specific behavior is layered on at runtime from a profile the skeleton loads,
not forked into the command file: `command-profile.md` (the kind layer, shipped per pack)
plus an optional project-owned `command-profile.local.md` and `project.yml`. The skeleton
is platform-agnostic — `@{upstream}` (never `origin/main`), `CLAUDE.md` / `WORKLOG.md` /
`MANUAL-TASKS.md` reads guarded with "if present", nothing about `[skip ci]` — and
`/wrapup` keeps a load-bearing order (branch route → record mutations → validation gates →
stage → commit → push) so work never lands on `main` and no gate or changelog step ends up
after the commit. The downstream `/status` + `/wrapup` **templates are deleted**; the
skeleton plus its profile replaces them. Separately, the inbox/runtime path token is
retargeted `PLAYBOOK_PATH` → `$PLAYBOOK_HOME` (resolved live in a symlinked repo, still
baked to an absolute path in composed copies), and `/conform` is brought in line with the
carved `core/` + `packs/` layout: Check A now audits `core/rules` + the project's
`packs/<pack>/rules` (not the defunct `.claude/rules`), Check C expects the six iOS commands
only when iOS-pack rules are present, and Check F recognizes the carved source layout.

**Files affected:**
- `.claude/commands/status.md`, `.claude/commands/wrapup.md` — rewritten as universal
  skeletons with a load-first profile hook
- `packs/ios/command-profile.md`, `packs/python/command-profile.md` — new kind layers,
  every step conditional (iOS: Dependabot / build / `.playbook-version`→`/upgrade` /
  release-notes / prose-humanizer / `[skip ci]` / scope; Python: pytest gate /
  CHANGELOG-unreleased / CI / version-file sync)
- `.claude/command-profile.local.md` — the playbook's own escape hatch (CHANGELOG +
  `Superseded by:` logic, downstream-visible decision, inbox count, stale-branch prune)
- `.claude/templates/commands/{status,wrapup}.md` — **deleted** (superseded)
- `compose-claude.sh` — copies `packs/<pack>/command-profile.md` →
  `.claude/command-profile.md`; inbox `sed` retargeted to the `$PLAYBOOK_HOME` token
- `.claude/commands/{inbox,conform,upgrade}.md`, `core/rules/playbook-inbox.md` —
  `PLAYBOOK_PATH` → `$PLAYBOOK_HOME` with the env → config → legacy-line resolution order;
  `/conform` Checks A/C/F made pack-aware (Check A audits `core/rules` + `packs/*/rules`;
  Check C gated on `.claude/rules/build-deploy.md`; Check F recognizes the carved layout)
- `.gitignore`, `packs/README.md` — track the playbook's `command-profile.local.md`;
  document the three-tier profile model

**What to do in your project:**
- **iOS apps (pinned submodule):** nothing now — you keep your current `/status` +
  `/wrapup` until a deliberate re-pin (Stage 1b). On the next recompose you pick up the
  universal skeleton + `packs/ios/command-profile.md` automatically; behavior is
  equivalent (Dependabot, build, release-notes, prose-humanizer, `[skip ci]`, scope all
  preserved in the iOS profile).
- **Non-iOS repos:** the symlink bridge lands these as a separate per-repo PR (Phase B) —
  no action yet.
- If you hand-maintain `playbook-inbox.md`, note the token is now `$PLAYBOOK_HOME`;
  composed copies still resolve to an absolute path, so `/inbox`, `/conform`, and
  `/upgrade` keep working unchanged.

---

## 2026-05-23 — PlaybookLauncher: SwiftUI macOS app for project creation

New `PlaybookLauncher/` directory contains a SwiftUI macOS app that wraps
`bootstrap.sh` with a form UI. Instead of manually editing `.env.playbook` and
`.env.project` then running the script, you fill in text fields and click Create.
Developer identity fields persist across runs (set once, reuse for every project).
Bundle ID and repo name auto-derive from your domain and app name. Bootstrap output
streams live in a log sheet.

**Files affected:**
- `PlaybookLauncher/` — new directory (project.yml + 5 Swift source files)

**What to do in your project:**
- Nothing — this is a playbook-level tool, not copied into downstream projects

## 2026-05-21 — Fix bootstrap env file quoting and project directory placement

`bootstrap.sh` failed immediately when `PRIMARY_SIM` contained spaces (e.g.
`iPhone 17 Pro`) because the `.env.project.example` template didn't quote its
values. Bash parsed `PRIMARY_SIM=iPhone 17 Pro` as "set variable to `iPhone`,
then execute `17` as a command" and exited with error 127. Both `.env.*.example`
templates now quote all values. Separately, the script created the new project
directory relative to CWD, which put it inside the playbook when run as
`bash bootstrap.sh` from within `_playbook/`. It now always creates projects as
siblings of the playbook directory.

**Files affected:**
- `.env.project.example` — all values quoted (fixes the `PRIMARY_SIM` crash)
- `.env.playbook.example` — all values quoted for consistency
- `bootstrap.sh` — project directory created via `$SCRIPT_DIR/..` instead of CWD

**What to do in your project:**
- Nothing — these only affect newly-bootstrapped projects
- If you copied `.env.project.example` to `.env.project` before this fix, add quotes around any values that contain spaces (especially `PRIMARY_SIM`)

---

## 2026-05-13 — Metadata translation rule + `/wrapup` note on locale drift

> **Partially superseded by:** 2026-06-01 — Universal `/status` + `/wrapup` skeleton +
> per-kind command profiles. The `metadata-translation.md` rule is unchanged; only the
> `/wrapup` locale-drift note moved — out of the deleted `.claude/templates/commands/wrapup.md`
> and into the prose-humanizer step of `packs/ios/command-profile.md`.
>
> **Partially superseded by:** 2026-10-22 — Autonomy policy. Under autonomy, translations are
> written on a task branch, merged before `/release`, and approved once, with the App Store
> Connect upload, instead of before writing. Without autonomy, approval before writing
> still applies.

Codifies the multi-locale App Store metadata workflow into a new rule:
**en-US is the source of truth, humanized continuously via `/wrapup`;
non-English locales drift during dev cycles and get retranslated fresh at
`/release` time.** This is the token-efficient pattern — translation runs
once per release, not every commit.

The rule documents which metadata files get translated (`description.txt`,
`name.txt`, `subtitle.txt`, `keywords.txt`, `promotional_text.txt`,
`release_notes.txt`), which don't (URL files — handled by `legal-urls.md`),
the release-time translation procedure, ASC character limits per file, and
skip conditions for single-locale apps.

The downstream `/wrapup` template's prose-humanizer step gained a note
pointing at the new rule so future sessions understand the locale drift is
intentional.

**Files affected:**
- `.claude/rules/metadata-translation.md` — new rule
- `.claude/templates/commands/wrapup.md` — added a 3-line note in step 8 referencing the rule

**What to do in your project:**
- Run `/upgrade` to pull the new rule + updated wrapup template
- If your project has multiple locales, the next `/release` will follow the new pattern automatically — Claude Code reads the rule and asks before writing translations
- If your project is single-locale (en-US only), nothing changes — the rule's skip conditions short-circuit on day one

---

## 2026-05-13 — Wire prose-humanizer into `/wrapup` for release notes and App Store metadata

> **Partially superseded by:** 2026-06-01 — Universal `/status` + `/wrapup` skeleton +
> per-kind command profiles. The prose-humanizer step still runs unchanged, but it moved
> out of the deleted `.claude/templates/commands/wrapup.md` into `packs/ios/command-profile.md`
> (the iOS kind layer); the locale-skip rules are identical.

The downstream `/wrapup` template now invokes the `prose-humanizer` subagent
on `release-notes-draft.md` and `fastlane/metadata/en-US/description.txt`
when either was modified in the session. This catches AI-tells (decorative
adjectives, inflated verbs, significance padding) at the natural choke point
before commit — App Store reviewers and end users both penalize text that
reads obviously AI-written.

Non-English `description.txt` locales are explicitly skipped — they're
translations, and the humanizer doesn't preserve translation accuracy.

**Files affected:**
- `.claude/templates/commands/wrapup.md` — new step 8 invokes the humanizer subagent on touched user-facing prose; existing steps renumbered (8→9, 9→10, etc.)

**What to do in your project:**
- After running `/upgrade` to pull the updated template, your project's `.claude/commands/wrapup.md` will include the humanizer step. Make sure the plugin is installed first: `claude plugin install writing-prose-like-a-human-for-agents@writing-prose-like-a-human-for-agents` (marketplace must be added — see `claude-code-plugins-setup.md` §11).
- If you don't install the plugin, the step is a no-op and the wrap-up flow falls through cleanly.

---

## 2026-05-13 — Prose humanizer pass across playbook docs, rules, commands, and templates

Ran the `writing-prose-like-a-human-for-agents` plugin's `prose-humanizer`
subagent across every prose surface in the playbook. Net change: **-16 lines
across 29 files** (192 deletions, 176 insertions). The pass cuts decorative
adjectives (`complete`, `production-ready`, `seamless`, `vibrant`), inflated
verbs (`leverages`, `showcases`, `serves as`), significance inflation
(`pivotal`, `critical`, `genuinely`), and trailing participial editorializing.
No code blocks, file paths, commands, or technical content were modified.

The playbook now includes the prose humanizer in its recommended Tier 2
plugin list with a `/release` usage hook for downstream projects to clean
their App Store metadata and release notes pre-submission.

**Files affected:**
- 6 top-level docs: `README.md`, `getting-started.md`, `ios-project-playbook.md`, `CLAUDE-TEMPLATE.md`, `claude-code-plugins-setup.md`, `CONTRIBUTING.md`
- 15 rules: every file under `.claude/rules/`
- 6 commands: every file under `.claude/commands/` except `inbox.md` and `status.md` (already lean)
- 2 templates: `.claude/templates/commands/status.md`, `.claude/templates/commands/wrapup.md`

**What to do in your project:**
- Newly-bootstrapped projects pick up the cleaner prose automatically.
- Existing projects: optional. Run `/upgrade` to pull the latest rule files into your project if you want the consistent prose. No behavior changes — the rules' substance is identical, only the surrounding prose is tightened.
- Adopt the humanizer in your own workflow: install via `claude plugin install writing-prose-like-a-human-for-agents@writing-prose-like-a-human-for-agents` (marketplace must be added first — see `claude-code-plugins-setup.md` §11). Then run `use prose-humanizer on <file>` before App Store metadata submission or any user-facing prose ship.

---

## 2026-05-13 — Plugin/MCP setup refresh: deprecated GH MCP, new plugins, Xcode 26.5

GitHub's `@modelcontextprotocol/server-github` npm package was deprecated and
archived in early 2026; the playbook now points to GitHub's official hosted
server at `https://api.githubcopilot.com/mcp/`. Four new plugins are
documented (Tier 1: `swift-lsp`, `programming-swift-skill`; Tier 2:
`pr-review-toolkit`, `writing-prose-like-a-human-for-agents`). The
`apple-platform-build-tools` marketplace install string was corrected — the
marketplace's internal name (`apple-platform-build-tools`) differs from its
repo slug (`apple-platform-build-tools-claude-code-plugin`), and the prior
example used the slug. Xcode 26.5 agentic features and the XcodeBuildMCP
v2.5 `extraArgs → launchArgs` breaking rename are now flagged.

**Files affected:**
- `claude-code-plugins-setup.md` — GitHub MCP §1 fully rewritten (deprecation note + hosted/Docker install); XcodeBuildMCP §2 version pin dropped, breaking-rename callout added; Apple Platform Build Tools §3 install string and JSON example corrected with explanatory callout; new Tier 1 entries §6 (Swift LSP) and §7 (Swift Programming Language Skill); new Tier 2 entries §10 (PR Review Toolkit) and §11 (Prose Humanizer with `/release` usage hook); "Notable Tool Updates (May 2026)" section added; Betterleaks URL corrected to `betterleaks/betterleaks` (was `AikidoSec/betterleaks`)
- `getting-started.md` — GitHub MCP install command updated to hosted server + deprecation note

**What to do in your project:**
- If `~/.claude/settings.json` references `apple-platform-build-tools@apple-platform-build-tools-claude-code-plugin`, rename the **plugin@marketplace** part to `apple-platform-build-tools@apple-platform-build-tools`. Keep the `repo` URL itself full-length (`kylehughes/apple-platform-build-tools-claude-code-plugin`).
- If you still have the deprecated GitHub MCP installed (`claude mcp list` shows `npx -y @modelcontextprotocol/server-github`), migrate: `claude mcp remove github && claude mcp add --transport http github https://api.githubcopilot.com/mcp/ --header "Authorization: Bearer $GH_TOKEN"`.
- Optional: install the four new plugins. See `claude-code-plugins-setup.md` §6, §7, §10, §11 for commands.
- Grep your scripts/skills for `extraArgs` — rename to `launchArgs` if you find any (XcodeBuildMCP v2.5 breaking rename). Most projects won't have hits.

---

## 2026-05-05 — `/status` and `/wrapup` tailored to the playbook repo itself

> **Superseded by:** 2026-06-01 — Universal `/status` + `/wrapup` skeleton + per-kind
> command profiles. The two-version model (downstream template + playbook-specific copy)
> is retired: both commands are now one universal skeleton that loads a per-kind/per-project
> profile at runtime, and `.claude/templates/commands/{status,wrapup}.md` are deleted.

The playbook now ships **two** versions of the `/status` and `/wrapup` slash
commands: one for downstream iOS projects (the existing CLAUDE.md / WORKLOG.md /
MANUAL-TASKS.md flow) and one for the playbook repo itself (a docs/tooling repo
with `CHANGELOG.md` and `inbox.md` instead). Bootstrap continues to emit the
downstream version into new projects — there's no behavior change for any
bootstrapped project.

**Files affected:**
- `.claude/templates/commands/status.md` — new home of the downstream `/status`
  template. Identical contents to the previous `.claude/commands/status.md`.
- `.claude/templates/commands/wrapup.md` — new home of the downstream `/wrapup`
  template. Identical contents to the previous `.claude/commands/wrapup.md`.
- `.claude/commands/status.md` — rewritten as a playbook-specific session
  briefing (branch + `git status` + `CHANGELOG.md` head + `inbox.md` count).
- `.claude/commands/wrapup.md` — rewritten with playbook-specific wrap-up
  steps (CHANGELOG entry rules, branch routing for the playbook's own PRs).
- `bootstrap.sh` — the slash-command copy step now sources from both
  `.claude/commands/` (everything except `curate.md`) and
  `.claude/templates/commands/` (downstream-only variants).

**What to do in your project:**
- Nothing. Re-running `/upgrade` or re-bootstrapping is a no-op for
  `/status` and `/wrapup` content — the templates carry the same instructions
  they did before. This entry exists so a downstream session reading the
  CHANGELOG knows the bootstrap structural change is intentional and inert.

---

## 2026-05-03 — shotsmith spun off to its own repo: `xoloUno/shotsmith`

shotsmith no longer ships in this playbook. It now lives at
[github.com/xoloUno/shotsmith](https://github.com/xoloUno/shotsmith) with its
own release cadence, its own CHANGELOG, and a standalone Claude Code skill.

This is a **clean break** — no transition window, no backward-compat path.
Flara (the only consumer at the time of the split) migrated atomically in
the same release.

### Why now

The earlier `2026-05-03 — appshot retirement` entry settled the question of
"is shotsmith ready?" but kept the in-tree-with-the-playbook install model.
A user-driven re-weigh of the trade-offs landed on three reasons to spin off
ahead of the original "2+ project users" criterion:

1. **Decoupled release cadence** — shotsmith bug fixes ship without waiting
   for a playbook PR window; playbook docs ship without dragging in-flight
   shotsmith state.
2. **Cleaner mental model** — `templates/`, `tests/`, `bin/`, etc. live
   unambiguously in the shotsmith repo. The playbook's role is "tell
   projects how to use shotsmith," not "ship shotsmith."
3. **Standalone Claude Code skill** — `skill/SKILL.md` in the new repo,
   user-installed at `~/.claude/skills/shotsmith/SKILL.md`, gives any
   agent in any project shotsmith awareness with no per-project setup.

The "schema stability for external users" concern that the original criterion
guarded against is mitigated by keeping the new repo private through smoke-test,
and by deferring PyPI publication until a second consumer surfaces.

### What changed in the playbook

**Deleted:**
- `tools/shotsmith/` — entire directory, ~30 files. History preserved in
  the new repo via `git subtree split --prefix=tools/shotsmith`.
- `bootstrap.sh` `# --- shotsmith install (symlink playbook tool into project bin/) ---`
  section — the bootstrap-emitted `bin/shotsmith` symlink to
  `$PLAYBOOK_DIR/tools/shotsmith/bin/shotsmith`.
- `bin/` from the bootstrap-emitted project `.gitignore`.

**Added/updated:**
- `bootstrap.sh` `# --- shotsmith install check ---` section — `command -v
  shotsmith` check that prints a friendly install hint (`pipx install git+...`)
  if shotsmith isn't on PATH. Bootstrap doesn't hard-block on optional tooling.
- `bootstrap.sh` `:compose_screenshots` lane — invokes `shotsmith pipeline`
  from PATH (was `./bin/shotsmith pipeline`); guarded by an
  `unless system("command -v shotsmith")` install-check.
- `ios-project-playbook.md` Phase 5 Track B — install instructions
  switched from "from `tools/shotsmith` in the playbook" to
  `pipx install git+https://github.com/xoloUno/shotsmith.git@v0.2.0`.
  Project layout diagram drops `bin/shotsmith`.
- `tools/shotsmith/templates/...` references in Phase 5 Track B switched
  from local relative paths to GitHub URLs in the new repo.

### What changed in the new shotsmith repo

(Documented in the standalone repo's `CHANGELOG.md`; summarized here for
playbook readers.)

- `LICENSE` file (MIT — license already declared in pyproject.toml).
- `pyproject.toml` enriched with `[project.urls]` and PyPI classifiers
  (Beta, MIT, macOS, Python 3.9-3.12, Multimedia/Graphics, Build Tools).
- Standalone `CHANGELOG.md` seeded with v0.2.0 release notes.
- `skill/SKILL.md` — Claude Code skill mirroring the frames-cli pattern.
- `.github/workflows/test.yml` — pytest CI on macos-latest × Python 3.10/3.11/3.12.
- README softened (5 playbook-specific references re-framed for a
  general audience).

### To adopt in your project

1. **Pull the playbook via `/upgrade`** — the bootstrap symlink section is
   gone, and `:compose_screenshots` now invokes `shotsmith` from PATH.
2. **Install shotsmith on the machine** (one-time):
   ```bash
   pipx install git+https://github.com/xoloUno/shotsmith.git@v0.2.0
   ```
3. **(Optional) Install the Claude Code skill:**
   ```bash
   git clone https://github.com/xoloUno/shotsmith.git ~/Code/shotsmith   # if not already
   mkdir -p ~/.claude/skills/shotsmith
   ln -s ~/Code/shotsmith/skill/SKILL.md ~/.claude/skills/shotsmith/SKILL.md
   ```
4. **If your project hardcodes `tools/shotsmith/bin/shotsmith` or
   `./bin/shotsmith`** in its Fastfile or scripts, replace with `shotsmith`
   on PATH. Add an install-check that surfaces the pipx hint on miss.
5. **Re-run `bundle exec fastlane compose_screenshots`** — should produce
   byte-identical output to the previous in-tree shotsmith. If it doesn't,
   `shotsmith verify --config <path>` will name the cause.

### Repo visibility

`xoloUno/shotsmith` started private and flips to public after Flara's
end-to-end smoke test passes. By the time you see this CHANGELOG entry on
main, the repo should be public.

---

## 2026-05-03 — shotsmith 0.2.0: `manual_inputs` config block + Superseded-by convention + vestigial lane cleanup

> **Superseded by:** 2026-05-03 — shotsmith spun off to its own repo: `xoloUno/shotsmith`. The `tools/shotsmith/` directory referenced by this entry no longer exists; install shotsmith via `pipx install git+...` instead. Capability surface (manual_inputs, stage step, `shotsmith stage` subcommand, the verify-end-to-end win) is preserved verbatim in the standalone repo's v0.2.0 release.

Three follow-ups from the Phase 6 wrap-up landed together. All three came
out of the same `/curate` pass on `inbox.md` plus the user's call-out that
the inbox's `manual_inputs` deferral was worth promoting now for the
end-to-end `verify` benefit.

### 1. shotsmith **0.2.0** — `manual_inputs` config block + `stage` step + `stage` subcommand

The `manual_inputs` config block declares which manual-gesture captures
(Live Activity, Home Screen widget, Control Center) shotsmith should stage
into `raw/` before framing. It replaces the per-project Fastfile staging
block (`~10 lines of Ruby in :compose_screenshots`) with a single
source-of-truth in `shotsmith/config.json`:

```json
"manual_inputs": {
  "iphone": {
    "source": "../manual-captures/{locale}",
    "files": [
      "90_LockScreen_LiveActivity.png",
      "91_HomeScreen_Widget.png",
      "92_ControlCenter.png"
    ]
  }
}
```

**Why now (the user's question):** the verify-end-to-end win. Without
`manual_inputs`, a missing manual capture surfaces only via `input_mapping`
indirection in the frame step ("source X.png not found in raw/"). With
`manual_inputs` declared, `shotsmith verify` names the missing source file
directly:

```
❌ iphone/es-MX: manual_inputs source(s) missing in
   /…/manual-captures/es-MX: 91_HomeScreen_Widget.png
```

Concretely shipped:

- `shotsmith/config.py` — new `ManualInputs` + `ManualInputDevice`
  dataclasses; `manual_inputs` parsed and validated at config load
  (string/list/non-empty/required-field checks); `Config.manual_source_dir(device, locale)`
  helper.
- `shotsmith/stage.py` (new, ~110 lines) — `stage_locale()` copies declared
  files from `<source>/<file>` into `<raw_dir>/<file>` per (device, locale).
  Returns `StageResult` with written + skipped lists. Skipped reasons name
  missing source files specifically. No-op when `manual_inputs` isn't
  configured.
- `shotsmith/pipeline.py` — `VALID_STEPS` now `("capture", "stage", "frame", "compose")`;
  `DEFAULT_STEPS` now `("stage", "frame", "compose")`. Stage runs after
  capture (if invoked) and before frame. Aborts pipeline with
  `PipelineError` if any declared source file is missing.
- `shotsmith/__main__.py` — new `shotsmith stage --config X` subcommand
  with `--dry-run`. Prints `ℹ️ No manual_inputs declared in config — stage is a no-op.`
  when not configured.
- `shotsmith/verify.py` — declares a hard error for each missing
  `manual_inputs` source (file or whole dir). Also flagged when
  `pipeline.verify_strict: true`, so a bad config aborts pipeline before
  any work.
- `tests/test_stage.py` (new) — 9 tests covering staging, dry-run,
  missing-source reporting, locale template expansion, multi-device
  no-ops, and config validation rejection paths.
- `tests/test_verify.py` — 3 new tests for `manual_inputs` source-missing
  errors.
- `tests/test_pipeline.py` — 3 new tests for stage step ordering, abort on
  missing source, and `DEFAULT_STEPS` regression guard.
- `templates/config.example.json` — bumped to demonstrate `manual_inputs`.
- `tools/shotsmith/README.md` — new "Manual inputs" subsection + updated
  Usage section listing 5 subcommands (was 4).
- VERSION / pyproject.toml / `__init__.py` — bumped to 0.2.0.

**Test count:** 67 → 83 (16 new). All pass.

### 2. `bootstrap.sh` — `:compose_screenshots` simplified, vestigial lanes deleted

The bootstrap-emitted `:compose_screenshots` lane no longer has its own
staging logic — it's now a one-line wrapper around `./bin/shotsmith pipeline`
(staging is shotsmith's job via the `manual_inputs` block). Error message
points the user at `shotsmith verify` for diagnostics.

Two vestigial fastlane lanes deleted (~25 lines):

- `:screenshots` — ran XCUITest then called `frame_screenshots`. Wrote to
  the old flat `<locale>/*_framed.png` layout that doesn't match shotsmith
  v2's `<locale>/<device>/raw/` contract. Projects on shotsmith write a
  project-specific `scripts/capture-screenshots.sh` instead.
- `:frame_screenshots` — wrapped `frames -o <dir> <dir>*.png` in the same
  flat layout. Replaced by shotsmith's `frame` step which handles the
  per-device subdir contract.

Lanes remaining: `:beta`, `:release`, `:widget_screenshots`,
`:compose_screenshots`, `:upload_metadata`, `:upload_screenshots`. The
`:widget_screenshots` lane lost its trailing `frame_screenshots` call but
otherwise stayed (still useful for projects driving widget capture via
simctl scripts; new projects should prefer `/capture-manual-surfaces`).

### 3. Superseded-by banner convention + 3 backfilled entries

Adopted from a 2026-05-03 Flara `/curate` finding that walking 8 days of
CHANGELOG entries surfaced three already-retracted items.

- New section **"Superseded-by convention"** in CHANGELOG.md header
  documents the syntax (`> **Superseded by:** YYYY-MM-DD — <title>. <one
  sentence>.`) and the `Partially superseded by:` variant.
- Banners backfilled on three stale entries:
  - **2026-04-27 — Track B replaced: appshot-cli + Apple Frames CLI** →
    superseded by today's appshot retirement.
  - **2026-04-26 — Screenshot pipeline hardening** → partially superseded
    by the 2026-05-03 rule files (`status-bar-overrides.md`,
    `screenshot-pipeline.md`).
  - **2026-04-25 — Control Center capture lane (Quartz drag)** →
    superseded by 2026-05-03 agent-driven manual-capture loop.

**Why this matters:** `/upgrade`'s date-cursor model walks CHANGELOG
entries forward from the project's `.playbook-version`. A project on a
multi-version skip would otherwise silently follow retracted guidance
(install appshot-cli, wire up Quartz drag) before being told to remove it
days later. The banner makes the retraction visible in the same pass.

### 4. Inbox curation

Three entries from `inbox.md` processed:

- **adopted** — 2026-05-03 Playbook (deferred shotsmith CLI work) →
  `manual_inputs` shipped (item 1 above).
- **adopted** — 2026-05-03 Flara (Superseded-by banner) → convention +
  backfill shipped (item 3 above).
- **deferred** — 2026-04-27 HVACApp internal/team archetype + parallel-tasks
  worktree workflow. Both are sizable doc/scaffold additions worth their
  own focused session.

**To adopt in your project:**

1. Pull via `/upgrade` (no manual steps needed for the core update —
   shotsmith updates automatically via the `bin/shotsmith` symlink).
2. **If your project has a `:compose_screenshots` Fastfile lane that
   stages manual-captures via Ruby:** simplify it to the one-line wrapper
   shown in `bootstrap.sh`. Add a `manual_inputs` block to your
   `fastlane/shotsmith/config.json` matching the surfaces you have. Run
   `./bin/shotsmith verify --config fastlane/shotsmith/config.json` to
   confirm the new contract before recapturing.
3. **If your project has `:screenshots` and/or `:frame_screenshots`
   lanes:** delete them — your `:compose_screenshots` lane already
   handles the framing step via shotsmith. Keep your project-specific
   `scripts/capture-screenshots.sh` (or equivalent) for the XCUITest
   capture step.

---

## 2026-05-03 — appshot retirement + watch composition cleanup (Phase 6 finished)

**What changed:** Closes out Phase 6 of the long-running shotsmith plan
(`thank-you-so-much-drifting-cocoa.md`) by finishing the appshot retirement
and aligning the playbook's watch-screenshot rule with what Flara actually
ships. Three files touched.

### 1. `bootstrap.sh` — appshot scaffolding deleted, shotsmith install wired

- **Deleted** the entire `# --- appshot-cli scaffolding (Track B …)` section
  (~99 lines) — `fastlane/appshot/.appshot/config.json`, the iPhone/iPad
  caption JSON skeletons, the `mkdir -p fastlane/appshot/{screenshots,…}`
  scaffolding, and the bootstrap-emitted `scripts/patch-appshot.sh` (the
  22-line monkey-patch that bumped appshot v2's caption font-size cap).
- **Deleted** the `appshot — keep config + captions` `.gitignore` block
  (`fastlane/appshot/screenshots/`, `fastlane/appshot/final/`,
  `fastlane/appshot/.appshot/config.backup.json`).
- **Deleted** the `:appshot_screenshots` fastlane lane (~36 lines —
  staged `_framed.png` siblings into the appshot input dir, ran
  `appshot build --no-frame --langs <lang>`, copied output back).
- **Added** a `# --- shotsmith install (symlink playbook tool into project bin/) ---`
  section. Bootstrap now creates `bin/shotsmith` as a symlink to
  `$SCRIPT_DIR/tools/shotsmith/bin/shotsmith` so the
  `:compose_screenshots` lane's `./bin/shotsmith pipeline` invocation works
  out of the box. Symlink rather than copy means projects pick up shotsmith
  updates automatically when `/upgrade` syncs the playbook.

### 2. `ios-project-playbook.md` Phase 5 Track B — full rewrite

The "Track B — appshot-cli + Apple Frames CLI" subsection (~148 lines —
two-CLI pipeline diagram, `npm install -g appshot-cli` + `patch-appshot.sh`
install, `fastlane/appshot/` directory layout, the `parseFontName` `Bold`
suffix gotcha, the `:appshot_screenshots` lane invocation per locale) is
**replaced** with "Track B — shotsmith (when you need captions + gradients
+ multi-locale)". The new section:

- Points at `.claude/rules/screenshot-pipeline.md` as the durable contract
  (two-input-tree pattern, four artifact layers, agent-driven manual
  capture loop, watch checklist) — that rule auto-loads in any project.
- Documents the shotsmith install (`pip install -r requirements.txt` once;
  bootstrap symlinks `bin/shotsmith`).
- Walks the new directory layout with `fastlane/manual-captures/` tracked
  vs. `fastlane/screenshots/` regenerable.
- Shows the v2 `config.json` schema (subtitle, dither, `input_mapping`,
  per-device overrides) and points at the three bundled gradient presets
  (`mauve`, `royal-purple`, `apple-music`).
- Replaces the per-locale `appshot_screenshots` invocation with the
  single-shot `bundle exec fastlane compose_screenshots` lane (multi-locale
  in one pass).
- Explicitly calls out **watch is screen-only** — ASC submissions are raw
  `simctl io screenshot` output with no framing/gradient/caption (Path 1;
  the watch hardware corner-radius would clip the art anyway).

The "Recommended Workflow by Project Stage" table (Phase 5) drops the
"Caption / Background" column and merges it into "Frame + Caption +
Background", with the marketing-heavy row pointing at
`fastlane compose_screenshots` (Track B / shotsmith) instead of
`appshot_screenshots`.

### 3. `.claude/rules/screenshot-pipeline.md` — watch section aligned to Flara reality

- **Intro paragraph** rewritten to declare ASC watch submissions are
  screen-only PNGs from `simctl io screenshot` (no bezel, no gradient, no
  caption), citing Flara v2.1 (2026-04-28) production verification: Apple
  accepted the framed upload, but the watch hardware's display
  corner-radius clipped the gradient and caption corners at viewing time.
- **Gotcha #1** ("composed marketing PNG must be at exact size") reframed
  for direct simctl output (no scaling, no padding).
- **Gotcha #3** flipped — the answer is now "don't frame on the ASC path"
  (frames-cli's bezels include strap; the hardware corner-radius would clip
  added art anyway), not "draw the bezel directly in ImageMagick."
- **`scripts/compose-watch-marketing.sh` subsection** (~85-line
  ImageMagick recipe — concentric titanium ring + black inner ring +
  gradient + caption at 422×514) removed entirely. Replaced with a short
  "Staging into the composed-output dir" subsection showing the ~5-line
  Ruby snippet that stages raw watch PNGs into the composed-output tree
  alongside iPhone/iPad so a single `upload_screenshots` ships everything.

**Net diffstat:** ~290 lines deleted, ~210 lines added across the three
files. Bootstrap leaves projects with a working `compose_screenshots`
pipeline cold; the appshot scaffolding is gone for good.

**Why now:** The shotsmith tool itself shipped 2026-04-27 and Flara
migrated to it on the same date. The playbook's bootstrap and Phase 5 doc
got partially updated but kept the appshot scaffolding alongside the new
shotsmith lane — a freshly-bootstrapped project ended up with both, with
appshot as the documented Track B path while shotsmith hung in the air.
This entry retires the dead scaffolding so new projects get shotsmith by
default and don't have to discover the migration.

**To adopt in your project:**

1. Pull via `/upgrade`. New `bin/shotsmith` symlink will appear; updated
   `ios-project-playbook.md` Phase 5 Track B will be visible in the
   playbook checkout.
2. **If your project still has appshot scaffolding** (likely if it was
   bootstrapped before 2026-05-03):
   - `git rm -rf fastlane/appshot/`
   - `git rm scripts/patch-appshot.sh`
   - Remove the `appshot — keep config + captions` block from your
     project `.gitignore`.
   - Remove the `:appshot_screenshots` lane from your `fastlane/Fastfile`.
   - `npm uninstall -g appshot-cli` (optional cleanup).
   - Migrate captions: translate `fastlane/appshot/.appshot/captions/*.json`
     into `fastlane/shotsmith/captions.json` (schema in the playbook §Phase 5
     Track B and `tools/shotsmith/README.md`). Translate the gradient/font
     from `.appshot/config.json` into `fastlane/shotsmith/config.json`.
   - Add `mkdir -p bin && ln -sfn /path/to/_playbook/tools/shotsmith/bin/shotsmith bin/shotsmith`
     if your bootstrap predates 2026-05-03.
3. **If your project never adopted appshot:** the new symlink is the only
   change; the bootstrap `:compose_screenshots` lane already targets
   shotsmith.

**Project-side reference for the migration:** Flara's commit history
between 2026-04-27 and 2026-05-03 has the full migration recipe — search
the commits referencing `compose-watch-marketing.sh` deletion and the
shotsmith pipeline cutover.

---

## 2026-05-03 — Agent-driven manual-capture pipeline + Control Center retirement

**What changed:** The screenshot pipeline now formally documents a **two-input-tree
pattern** with four artifact layers, replaces the unreliable Quartz-drag Control
Center automation with an **agent-driven loop**, and ports the watch screenshot
pipeline. Three new files plus targeted bootstrap and Phase 5 edits.

### 1. New rule — `.claude/rules/screenshot-pipeline.md`

The canonical reference for App Store screenshot pipelines. Covers:

- **The two-input-tree pattern** — split inputs into `fastlane/manual-captures/`
  (tracked, "once per release" manual-gesture inputs) and
  `fastlane/screenshots/<locale>/<device>/raw/` (gitignored, regenerable XCUITest
  output). Solves three problems at once: small git history, versionable manual
  inputs, legible cadence intent.
- **The four artifact layers** — `manual-captures/` + XCUITest `raw/` →
  `framed/` → `composed/`.
- **The agent-driven capture loop** — Claude Code runs the prep (boot, locale,
  status bar, app launch) and the user performs Simulator gestures and types
  `ready` in chat between surfaces. Sidesteps `read -p`'s EOF-on-stdin issue
  and is more reliable than scripted Quartz drag.
- **Surface gesture inventory** — Live Activity (`90_LockScreen_LiveActivity`),
  Home Screen widget (`91_HomeScreen_Widget`), Control Center (`92_ControlCenter`).
- **Inlined fallback script** (`scripts/capture-manual-surface.sh`) for
  non-Claude-Code workflows.
- **Watch capture checklist** with the seven gotchas (ASC dimensions per device
  class, alpha rejection requiring `PNG24:` ImageMagick prefix, frames-cli
  bezels include band/strap so use ImageMagick concentric rings instead, sheet
  auto-presentation needing a deferred `Task.sleep(for:)`, ScrollViewReader
  scroll-to races, demo-data shape per screen, locale switching is per-launch-arg).
- Inlined `scripts/capture-watch-screenshots.sh` and
  `scripts/compose-watch-marketing.sh` using `WATCH_SIM` from `.env.project`
  (never hardcoded sim model name).

### 2. New slash command — `.claude/commands/capture-manual-surfaces.md`

Drives the agent-driven loop end-to-end. Reads `.env.project` and
`shotsmith/config.json`, walks each (locale × surface) pair, prepping the
simulator and capturing on the user's `ready` cue. Lenient parsing
(`ready`/`done`/`go`/`ok` advance; `redo`/`back`/`skip`/`cancel` for control
flow). Verifies each PNG exists and is non-empty before advancing.

### 3. Bootstrap.sh edits

- **Deleted** the entire `cat > fastlane/capture_control_center.sh << 'CAPTURECC'`
  heredoc (~110 lines of Quartz-drag automation that was unreliable across
  machines and accessibility-permission states). Bootstrap stops emitting this
  script.
- **Deleted** the `:control_center_screenshot` Fastfile lane.
- **Added** a `:compose_screenshots` Fastfile lane that stages
  `fastlane/manual-captures/<locale>/` into the iPhone `raw/` tree, then runs
  `./bin/shotsmith pipeline`. shotsmith's `input_mapping` renames the `90/91/92_`
  prefixes to canonical caption names.
- **Added** `fastlane/manual-captures/README.md` emission — a discoverability
  doc that explains what lives there, when to recapture, the "once per release"
  cadence, and how the compose lane stages files.
- **Updated** the emitted `.gitignore` to ignore `fastlane/screenshots/` and
  `fastlane/shotsmith/composed/` with an explicit comment line above declaring
  `fastlane/manual-captures/` is **intentionally tracked**.

### 4. Phase 5 update — `ios-project-playbook.md` Step 2.6

Replaced the entire "Control Center Capture (Control Widget apps only)"
subsection (~75 lines of Quartz-drag setup, Accessibility-permission
prerequisites, and troubleshooting table) with a much shorter "Manual-capture
surfaces" subsection that directs to the rule + slash command, calls out the
opt-in nature of this step (apps without LA / widgets / Control Widget skip
it), and documents the `compose_screenshots` lane.

### 5. Inbox curation

Removed the **2026-04-28 Flara watch pipeline entry** (lines 105–170 — the
seven-gotcha watch checklist, now inlined in `screenshot-pipeline.md`) and the
**2026-05-03 Flara two-input-tree entry** (lines 172–247 — the directory
naming + README discoverability suggestions, all adopted). Replaced with a
small deferred entry naming two shotsmith CLI changes (mirror subcommand;
`manual_inputs` config block) flagged for a future shotsmith-focused session.

**To adopt in your project:**

1. Pull via `/upgrade`. New rule (`screenshot-pipeline.md`) and slash command
   (`/capture-manual-surfaces`) propagate automatically.
2. **If your app ships a Live Activity, Home Screen widget, or Control Widget:**
   - Decide whether to migrate to the new flow now or defer.
   - To migrate now: `git rm fastlane/capture_control_center.sh` (the old
     Quartz-drag script — bootstrap no longer emits it). `mkdir -p
     fastlane/manual-captures` (or re-run bootstrap to get the README).
     Run `/capture-manual-surfaces` to recapture into the new directory.
     Update your `.gitignore` per the comment block in the rule. Add a
     `:compose_screenshots` lane to your Fastfile (template in bootstrap.sh).
   - Move existing `fastlane/screenshots/<locale>/iPhone 6.9" Display/9*_*.png`
     captures into `fastlane/manual-captures/<locale>/` to preserve them.
3. **If your app has no manual-gesture surfaces:** ignore — no action needed.

---

## 2026-05-03 — shotsmith 0.1.1: Pillow diagnostic

**What changed:** `tools/shotsmith/bin/shotsmith` now catches a missing-Pillow
`ImportError` and prints the exact `pip install` command for the active Python
interpreter, instead of letting a raw traceback bubble up. Sourced from
`requirements.txt` so the version pin stays in one place. Also bumped to
`0.1.1` (in `__init__.py`, `pyproject.toml`, and `VERSION`) and added a
**Requirements** section to the shotsmith README.

**Why:** Stock macOS resolves `python3` to `/usr/bin/python3` (3.9), which does
**not** ship with Pillow. A fresh-Mac contributor running `./bin/shotsmith`
hits an `ImportError: No module named PIL` traceback with no obvious next step.
The friendly diagnostic identifies the active Python explicitly and prints a
copy-paste-ready install command.

**To adopt in your project:** `/upgrade` will pull the new shotsmith. No
project-side change required.

---

## 2026-05-03 — New rule: status-bar overrides

**What changed:** New `.claude/rules/status-bar-overrides.md` documents the canonical
`xcrun simctl status_bar override` block that every screenshot-capture script must run
before launching the target app, and explains *why* each of the seven flags exists
(`--time "9:41"`, `--dataNetwork hide`, `--batteryState charged`, `--batteryLevel 100`,
`--cellularBars 4`, `--wifiBars 3`, `--operatorName ""`).

**Why:** A downstream session refactored capture scripts in a single commit and silently
dropped `--operatorName ""` and `--dataNetwork hide` from all of them. The drop wasn't
caught for weeks because the captures still rendered — just with "Carrier" visible in
the status bar and the Control Center status row wrapping to two rows. By the time it
surfaced, those flags had to be re-added across multiple scripts. The new rule
documents the flags' rationale so the next refactor leaves them alone.

**To adopt in your project:**

1. Pull the new rule via `/upgrade`.
2. If you've recently refactored any `fastlane/capture_*.sh` or
   `scripts/capture-*.sh` script, audit it against the canonical block in the rule.
3. Re-capture one screenshot per script and verify: 9:41, no carrier name, no 5G/LTE
   label, full bars on both icons, full battery + lightning bolt. For Control Center
   specifically, confirm the Wi-Fi icon stays on the same row as cellular.

---

## 2026-04-28 — Inbox curation: assertion discipline, legal URLs, ASC troubleshooting, Fastfile UTF-8

**What changed:** Four playbook adoptions from the 2026-04-28 inbox triage. Three new
`.claude/rules/` files plus a defense-in-depth `before_all` block in the bootstrapped
Fastfile template.

### 1. New rule — `.claude/rules/assertion-discipline.md`

Extends the auto-memory "Before recommending from memory" discipline (which covers code
paths and feature flags) to higher-stakes claim categories: **App Store rendering rules**
(e.g. watch screenshots are NOT rendered inside a stylized watch frame), **repo
visibility / GH Pages tier** (run `git remote -v` + `gh repo view --json visibility`
before recommending public/private toggles), **fastlane / ASC operational behavior**,
and **simulator capabilities**. Includes the concrete verification commands for each
category. Triggered by a planning session where two factual mistakes (claiming watch
screenshots get an automatic stylized frame; suggesting a private→public repo toggle to
"fix" Pages, which would have exposed all source) landed in quick succession from
training-memory recall.

### 2. New rule — `.claude/rules/legal-urls.md`

Single-source-of-truth pattern for privacy/terms/marketing/support URLs across Swift
code AND fastlane metadata. Two pieces:

- `<App>/Configuration/LegalURLs.swift` — `enum LegalURLs { static let base = ... }`
  referenced from every SwiftUI view.
- `scripts/update-legal-urls.sh` — idempotent migration script that takes a base URL
  and rewrites the Swift constant plus every locale's `privacy_url.txt`,
  `marketing_url.txt`, `support_url.txt`, **and embedded privacy/terms links inside
  `description.txt`**.

The `description.txt` rewrite is the key insight — privacy/terms links embedded inline
in the app description need to stay in sync with the dedicated URL fields, or ASC review
can flag a broken privacy link in the description. The `sed` pattern matches only URLs
ending in `/privacy.html` or `/terms.html`, so Apple's EULA URL and unrelated marketing
links are untouched.

Reference implementation in Flara: `Flara/Configuration/LegalURLs.swift` +
`scripts/update-legal-urls.sh`.

### 3. New rule — `.claude/rules/asc-troubleshooting.md`

Documents the **fastlane screenshot verify hang** — `fastlane upload_screenshots` (or
`release` with screenshots) appears to hang for tens of minutes after all files have
already uploaded successfully because ASC's verify endpoint returns 500 transiently
during high-load periods. Fix: kill the lane, run a direct ASC API query to confirm
state. Includes a `scripts/asc-query.rb` helper (~30 lines, JWT-signed) and bash
wrapper for general-purpose ASC sanity checks (build state, version state, screenshot
sets, etc.).

### 4. Fastfile template — `before_all` UTF-8 hook (`bootstrap.sh`)

Added to the bootstrapped `fastlane/Fastfile` template as defense-in-depth:

```ruby
before_all do
  ENV["LC_ALL"] ||= "en_US.UTF-8"
  ENV["LANG"] ||= "en_US.UTF-8"
  ENV["LANGUAGE"] ||= "en_US.UTF-8"
end
```

The `/deploy` and `/release` slash commands already prepend `LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8`
exports, and `ios-project-playbook.md` §1.5 + §1.6 document this. The `before_all` block
ensures lanes invoked directly (without the slash command's wrapper) don't crash with
`invalid byte sequence in US-ASCII` from gym's error handler.

**To adopt in existing projects:**

1. Re-bootstrap or copy the three new rule files into `.claude/rules/`:
   - `assertion-discipline.md`
   - `legal-urls.md`
   - `asc-troubleshooting.md`
   (Or run `/upgrade` once it picks up this CHANGELOG entry.)
2. For the Fastfile UTF-8 hook: add the `before_all` block above to your project's
   `fastlane/Fastfile`, just below `default_platform(:ios)`. Optional but cheap.
3. For the legal-URLs pattern: opt-in. If your app has hosted legal pages, follow
   `legal-urls.md` to extract `LegalURLs.swift` + the update script. Use the Flara
   implementation as reference.
4. For the ASC query helper: opt-in. If you've hit the screenshot-verify hang or want
   to script ASC checks, drop `scripts/asc-query.rb` from the rule into your project.

---

## 2026-04-27 — `/conform` slash command (full-state playbook audit)

**What changed:** New `/conform` slash command lives at
`_playbook/.claude/commands/conform.md` and gets copied into every newly bootstrapped
project by the existing copy loop in `bootstrap.sh` (lines 1336–1342). Bootstrap.sh
needs no changes — the loop already picks up any `.md` file in
`_playbook/.claude/commands/` except `curate.md`.

`/conform` complements `/upgrade`: where `/upgrade` is delta-driven (replays CHANGELOG
entries since the last `.playbook-version` date), `/conform` is state-driven (directly
compares the project's current shape against the playbook source, regardless of
CHANGELOG history). Use it when CHANGELOG entries may have been missed, after a long
absence, or when adopting the playbook on an existing project.

**Audit categories (six checks):**

1. **Stale playbook-copied rule files** (`.claude/rules/*.md`) — diff against playbook
   source, accounting for `PLAYBOOK_PATH` and `PRIMARY_SIM` substitutions. Auto-fixable.
2. **Stale playbook-copied commands** (`.claude/commands/*.md`, excluding `curate.md`) —
   diff against playbook source. Auto-fixable.
3. **Missing bootstrap-emitted commands** — checks for `feature`, `test`, `review`,
   `deploy`, `release`, `preflight`. Manual fix only (heredoc context not reproducible
   from `/conform`).
4. **CLAUDE.md template gaps** — H2 sections present in `CLAUDE-TEMPLATE.md` but absent
   from project's `CLAUDE.md`. Advisory only — never auto-edits CLAUDE.md.
5. **Doc bloat** — presence of `MILESTONES.md`, `FEEDBACK.md`, or `SESSION-*.md` /
   `LOG-*.md` patterns at project root. Advisory; points to Appendix C migration
   walkthrough.
6. **Stranded `.claude/` files** — files in project's `.claude/rules/` or
   `.claude/commands/` that aren't in playbook source AND aren't bootstrap-emitted
   commands. Advisory — could be intentional custom keepers.

**Appendix C updated:** the "Future: `/conform` slash command (roadmap)" subsection in
`ios-project-playbook.md` is replaced with the active "`/conform` slash command
(full-state audit)" describing the actual command behavior.

**To adopt in existing projects:**

1. Copy `<playbook>/.claude/commands/conform.md` into your project's
   `.claude/commands/conform.md`, OR re-bootstrap a fresh project and copy the file
   from there.
2. Run `/conform` to perform the first audit. Recommended order: `/upgrade` first
   (CHANGELOG-driven), then `/conform` (state-driven catch-all).

---

## 2026-04-27 — Inbox curation: Control Widget intents, PRIMARY_SIM, SwiftData tests, migration appendix

**What changed:** Four playbook adoptions from the 2026-04-27 inbox triage:

1. **Control Widget intent pattern** — new §4.5 in `ios-project-playbook.md` covering
   the App Group bridge for `AppIntent`-backed Control Widgets on iOS 26. The
   `OpensIntent(OpenURLIntent(...))` return path silently drops the URL; use a shared
   App Group UserDefaults handoff instead. One-line cross-reference added to
   `.claude/rules/wwdc25-ios26.md`.

2. **`PRIMARY_SIM` env var** — `bootstrap.sh` now reads `PRIMARY_SIM` from
   `.env.project` (default `iPhone 17 Pro`) and substitutes it into the GitHub Actions
   build destination, the emitted `preflight.md`, and (via post-cp sed) the build-deploy
   and testing rule files. Lets iPad-first projects bootstrap with
   `PRIMARY_SIM=iPad mini (A17 Pro)` without manual edits. Screenshot device list
   (Snapfile) is unchanged because ASC submission requirements are project-independent.

3. **SwiftData test target gotcha** — new "SwiftData test target setup" subsection in
   `.claude/rules/testing.md`. Shared `@Model` files compiled into both the host app
   AND the test bundle (when `TEST_HOST` is set) crash SwiftData on first
   `context.insert(...)` because the same Swift type exists twice in one process.
   Use `@testable import` only.

4. **Migration appendix** — new Appendix C in `ios-project-playbook.md` walking through
   the five-step consolidation pass for projects adopting the playbook later. Existing
   "Maintaining the Playbook" appendix renumbered to D; "Glossary" renumbered to E.
   Includes a roadmap note for the future `/conform` slash command (full-state audit
   complementing `/upgrade`'s delta-driven model).

**Bootstrap-emitted artifacts (changed):**
- `.env.project.example` — adds `PRIMARY_SIM` line
- `bootstrap.sh` — fallback default + three substitutions for `PRIMARY_SIM`

**To adopt in existing projects:**

1. Run `/upgrade` to refresh `.claude/rules/{wwdc25-ios26,testing}.md`.
2. If your project is iPad-first or multiplatform, set `PRIMARY_SIM` in your
   project's `.env.project` and re-run any rule-file refresh.
3. If your project ships a Control Widget backed by an `AppIntent`, audit your intent
   return values for `OpensIntent(OpenURLIntent(...))` and migrate to the App Group
   bridge per §4.5.

---

## 2026-04-27 — `/preflight` slash command + `verify-review` user-level skill

**What changed:** Two new agent affordances to address recurring friction surfaced by
`/insights`:

1. **`/preflight` slash command (project-emitted)** — Pre-deploy gate that validates
   simulator availability, ASC metadata character limits, metadata field completeness
   per locale, git state, marketing version, and build number *before* `/deploy` or
   `/release` runs. Catches the recurring trio of foot-guns (missing simulators,
   char-limit overflows, forgotten `promotional_text`) before kicking off a long
   build/upload cycle.

2. **`verify-review` user-level skill (global)** — Forces grep-before-classify on every
   external review finding (Codex output, lint reports, gh PR review comments, security
   scan results). Each finding gets verified against the actual codebase and classified
   `TRUE_POSITIVE` / `FALSE_POSITIVE` / `NEEDS_INFO` with evidence; no edits are made
   until the user approves the classification. Lives at
   `~/.claude/skills/verify-review/SKILL.md` so it activates across every repo, not
   just iOS projects.

**Bootstrap-emitted artifacts (new):**

- `.claude/commands/preflight.md` — heredoc in `bootstrap.sh` next to `deploy.md` and
  `release.md` (project-specific because it depends on the `fastlane/metadata/` and
  `project.yml` paths).
- `.claude/rules/code-style.md` Slash Commands table updated to list `/preflight`
  between `/review` and `/deploy`.

**To adopt in existing projects:**

1. Run `/upgrade` to refresh `code-style.md` (table now lists `/preflight`).
2. Copy the `preflight.md` heredoc body from `bootstrap.sh` into
   `.claude/commands/preflight.md`, OR re-bootstrap a fresh project and copy the
   generated file.
3. Optional: add a "Run `/preflight` first; abort on FAIL" reminder at the top of
   your project's `deploy.md` and `release.md` command files.

**For `verify-review`** (one-time global install):

```bash
mkdir -p ~/.claude/skills/verify-review
cp _playbook/reference/verify-review-SKILL.md ~/.claude/skills/verify-review/SKILL.md
# (or write the file manually using the content from the skill file)
```

The skill activates automatically when you paste a review report, reference a PR review
URL, or ask Claude to "address" / "fix" / "act on" / "triage" findings from an external
tool.

**Why this matters:** Insights data showed (a) three deploy sessions blocked by ASC
char-limit violations or missing `promotional_text` fields, and (b) at least two
sessions where Claude rubber-stamped Codex false-positives until the user pushed back.
Both are mechanical to prevent with the right scaffolding.

---

## 2026-04-27 — Track B replaced: appshot-cli + Apple Frames CLI (no more AppMockUp)

> **Superseded by:** 2026-05-03 — appshot retirement + watch composition cleanup (Phase 6 finished). Track B is now shotsmith; do **not** install appshot-cli or run `patch-appshot.sh` from this entry — that scaffolding has been removed.

**What changed:** §Phase 5 Track B (marketing screenshots with captions and
gradient backgrounds) now recommends a CLI pipeline — `appshot-cli` layered on
top of Apple Frames CLI — instead of AppMockUp Studio. Web-based mockup tools
(AppMockUp, AppDrift, AppLaunchpad) are removed entirely. The new pipeline is
scriptable, agent-friendly, reproducible, and produces designs that are easier
to tune across releases.

**Pipeline:**

```
raw simctl/UITest PNGs
        ↓ frames CLI (Track A)
framed PNGs
        ↓ appshot build --no-frame
final marketing PNGs
        ↓ deliver
App Store Connect
```

**Bootstrap-emitted artifacts (new):**

- `fastlane/appshot/.appshot/config.json` — starter with sunset gradient
  (`#FF5F6D → #FFC371`) and "New York Small Bold" caption font. Tune per
  project.
- `fastlane/appshot/.appshot/captions/{iphone,ipad}.json` — caption skeletons
  with placeholders for two screenshots; format is
  `{filename: {lang: caption}}`.
- `fastlane/appshot/screenshots/{iphone,ipad}/` — staged input dirs (gitignored).
- `fastlane/appshot/final/` — appshot output dir (gitignored).
- `scripts/patch-appshot.sh` — idempotent patch that bumps appshot v2's
  caption font caps. Tunable via `APPSHOT_IPHONE_FONT` / `APPSHOT_IPAD_FONT`
  env vars (defaults: 115 / 130). **Re-run after every `npm install -g
  appshot-cli`** — patches live inside `node_modules/`.
- `appshot_screenshots` lane in the bootstrap Fastfile. Stages framed PNGs
  per locale, runs `appshot build --langs <lang>`, copies captioned output
  back to the deliver dirs. Defaults: `locale:en-US lang:en`. Multi-locale
  projects call once per locale (`bundle exec fastlane appshot_screenshots
  locale:es-ES lang:es`).
- `frame_screenshots` lane updated to **automatically preserve raws** in
  `fastlane/screenshots/{locale}/<device>/raw/` on first run. Re-framing
  with a different bezel color or re-captioning with new copy no longer
  requires re-capturing on the simulator. Lesson learned from Flara, where
  the `raw/` discipline was added too late.
- `.gitignore` updated for appshot intermediates.

**Caption font naming gotcha (documented):** appshot's `parseFontName` only
recognizes the literal suffixes `Bold` and `Italic`. To get the bold weight of
a macOS optical-size variant (e.g. New York Small, New York Medium), the font
name must literally end in `Bold`. Apple's font license permits SF Pro and
the New York family for marketing materials about Apple-platform apps.

**One-time install (manual, per machine):**

```bash
npm install -g appshot-cli
./scripts/patch-appshot.sh
```

**Recommended Workflow table** updated to reflect the new flow with a
separate "Caption / Background" column.

**To adopt in existing projects:**
1. Run the install commands above.
2. Copy `fastlane/appshot/`, `scripts/patch-appshot.sh`, the `.gitignore`
   additions, and the `appshot_screenshots` lane (plus the `raw/`
   preservation block in `frame_screenshots`) from a freshly-bootstrapped
   project — or run `/upgrade` if you have it wired up.
3. Edit `.appshot/config.json` and `.appshot/captions/{iphone,ipad}.json`
   for your project's gradient, font, and copy.
4. Capture + frame: `bundle exec fastlane screenshots`.
5. Caption: `bundle exec fastlane appshot_screenshots` (per locale).
6. Upload: `bundle exec fastlane upload_screenshots`.

**Why no more AppMockUp:** the web UI is janky, breaks reproducibility (manual
clicks per run), and isn't agent-driveable. Hand-tuned CLI config that lives
in the repo is faster to iterate and survives across releases.

---

## 2026-04-26 — Screenshot pipeline hardening (status bar, snapshot races, uninstall warning)

> **Partially superseded by:** 2026-05-03 — Agent-driven manual-capture pipeline + Control Center retirement. The status-bar fix is now codified in `.claude/rules/status-bar-overrides.md`; the widget/Control Center heredoc fixes are moot because those scripts are no longer emitted (replaced by the agent-driven `/capture-manual-surfaces` flow). Only un-migrated projects still acting on this entry need the heredoc edits — fresh bootstraps don't.

Five lessons curated out of the playbook inbox after the Flara v2.0 screenshot
session. All five fix real bugs or prevent ~10–15 minute foot-guns.

**What changed:**

1. **`bootstrap.sh` status-bar overrides** — `capture_widgets.sh` and
   `capture_control_center.sh` heredocs now include `--dataNetwork hide` and
   `--operatorName ""`. Without these flags, the 5G/LTE label takes width next
   to the cellular bars and pushes the Wi-Fi icon onto a second row inside
   Control Center. Affects every project bootstrapped before today.
2. **Playbook §Phase 5 — "Reference: cleanest manual status-bar override"**
   subsection added (after Step 1) with the full `simctl status_bar` command and
   a caveat that `--time` only sets the *visible status-bar time/date display*,
   not the iOS system clock (so Calendar widgets / Lock Screen big date /
   Notification Center always show today's actual date — there is no public
   `simctl date` and no simulator-only workaround as of iOS 26).
3. **Playbook §Phase 5 — "XCUITest tips that save reshoots"** subsection added.
   Two patterns: (a) prefer direct accessibility-identifier taps over
   `press(forDuration:)` + contextMenu items in screenshot tests — direct taps
   are dramatically more reliable; (b) any service that reads `UserDefaults` in
   `init()` (theme manager, settings singleton) must also synchronously check
   `-FASTLANE_SNAPSHOT` there — SwiftUI evaluates the first body using
   whatever `init()` produced *before* `.task` runs, so XCUITest can capture
   a frame using the persisted user value (e.g., dark mode) even when `.task`
   later corrects it. Includes a 10-line code example.
4. **Playbook §Phase 5 §2.5 + §2.6 — `simctl uninstall` warning** added. Never
   `xcrun simctl uninstall <DEVICE> <BUNDLE_ID>` in a capture pipeline.
   Uninstall removes the app **and all of its extensions/widgets** — wiping
   the user's manual placements of home-screen widgets, Lock Screen Live
   Activity widget, and Control Center widget. Reinstall does not bring those
   layouts back.

**To adopt in existing projects:**
- If your project's `fastlane/capture_widgets.sh` or
  `fastlane/capture_control_center.sh` predates 2026-04-26, replace the
  `xcrun simctl status_bar … override …` line with the new flag set (see
  playbook §Phase 5 reference command).
- If your project has a custom theme manager or settings singleton that reads
  `UserDefaults` in `init()`, add the `-FASTLANE_SNAPSHOT` synchronous check
  to prevent the dark/light race in screenshot tests.

---

## 2026-04-25 — Control Center capture lane (Control Widget apps)

> **Superseded by:** 2026-05-03 — Agent-driven manual-capture pipeline + Control Center retirement. The `control_center_screenshot` lane and `fastlane/capture_control_center.sh` helper are no longer emitted by bootstrap. Use `/capture-manual-surfaces` instead — the user performs the swipe, Claude Code captures the screenshot. Do **not** wire up the Quartz drag from this entry on new projects.

**What changed:** Added a `control_center_screenshot` Fastlane lane and a
`fastlane/capture_control_center.sh` helper for apps that ship a Control
Widget (ControlKit, iOS 18+). Control Center has no Simulator keyboard
shortcut, so the lane drives a synthesized mouse swipe via Python's
`Quartz CGEventPost` (PyObjC ships with Xcode Command Line Tools — no
extra dep).

**How it works:**
1. Boots the target simulator, overrides the status bar (9:41 / full signal).
2. Reads Simulator.app's window position via AppleScript.
3. Runs an inline Python script that posts a 25-step left-mouse drag from
   the top-right corner of the simulated screen down ~600pt, simulating
   the user pulling Control Center down.
4. Captures via `xcrun simctl io ... screenshot` once CC has settled.
5. Dismisses with Cmd+Shift+H and chains `frame_screenshots` unless
   `frame:false` is passed.

**One-time prerequisite — Accessibility permission:** synthesized mouse
events to another app require Accessibility permission. macOS prompts the
first time you run the lane (or silently refuses and Control Center stays
closed). Grant your terminal app access in **System Settings → Privacy &
Security → Accessibility**.

**When to use this:** only if your app ships a Control Widget. Without one,
Control Center shows just iOS defaults — no app-specific marketing value.
Skip the lane on apps that don't have a `ControlWidget` target.

**Affected files:** `bootstrap.sh` (new `capture_control_center.sh` HEREDOC
+ new `control_center_screenshot` lane in Fastfile), `ios-project-playbook.md`
§Phase 5 (new Step 2.6 with prerequisite walk-through and a troubleshooting
table), `.claude/rules/build-deploy.md` (lane added to the quick reference).

**Action needed in your project (Control Widget apps only):**
1. Re-run `bootstrap.sh` against the project, or copy
   `fastlane/capture_control_center.sh` over and paste the new lane into
   the Fastfile.
2. Grant Accessibility permission to your terminal app (one-time per machine).
3. Run `bundle exec fastlane control_center_screenshot` to verify the swipe
   actually opens Control Center. If it doesn't, recheck the Accessibility
   permission — the script reports successfully but the gesture is suppressed
   without it.

---

## 2026-04-25 — Lock-screen + home-screen widget capture lane

**What changed:** Added a `widget_screenshots` Fastlane lane and a companion
`fastlane/capture_widgets.sh` helper to the bootstrap. The lane drives `xcrun
simctl` plus a small AppleScript to do what Fastlane `snapshot` can't: capture
the simulator's lock screen (with a Live Activity) and home screen (with a
widget) for App Store screenshots.

**How it works:**
1. Boots the target simulator (default: iPhone 17 Pro Max), overrides the
   status bar to 9:41 / full signal / charged.
2. Launches the app with `-WIDGET_DEMO_MODE YES -FASTLANE_SNAPSHOT YES` so the
   app can auto-start a deterministic Live Activity for capture (you wire the
   launch-arg check into your `@main` App).
3. Sends Cmd+L via AppleScript to lock the simulator, captures the lock screen
   with the Live Activity visible.
4. Goes home (Cmd+Shift+H), captures the home screen with the widget.
5. Optionally chains `frame_screenshots` to apply Apple Frames.

**One-time manual prep per simulator:** drop the widget on the home screen via
the simulator UI once — the placement persists in the simulator's
`CoreSimulator` data container across boots, so subsequent automated runs find
the widget already in place.

**Known limitations** (documented inline in §Phase 5):
- Dynamic Island is a compositor overlay and doesn't appear in `simctl
  screenshot` output — capture those on a real device.
- StandBy mode requires a real device charging in landscape; no simulator path
  on iOS 26.
- Simulator must hold focus during the AppleScript `keystroke` calls (don't
  run on a machine where you're actively typing).

**Affected files:** `bootstrap.sh` (new `capture_widgets.sh` HEREDOC + new
`widget_screenshots` lane in Fastfile), `ios-project-playbook.md` §Phase 5
(new Step 2.5 section), `.claude/rules/build-deploy.md` (lane added to the
quick reference list).

**Action needed in your project:**
1. Re-run `bootstrap.sh` against the project, or copy `fastlane/capture_widgets.sh`
   from the playbook and add the `widget_screenshots` lane to your Fastfile.
2. Add the `-WIDGET_DEMO_MODE` launch-arg branch in your `@main` App that
   starts a canned `ActivityKit` activity.
3. Manually place the widget on the home screen of each capture simulator
   (one-time per device).
4. Run `bundle exec fastlane widget_screenshots` to verify; outputs land at
   `fastlane/screenshots/en-US/iPhone 6.9" Display/9{0,1}_*.png`.

---

## 2026-04-25 — Doc fixes: `.env.project` flow + XcodeBuildMCP install command

**What changed:** Two stale doc paths fixed after a Codex review pass.

1. **`.env.project` flow** — `README.md` (TL;DR + Setup) and `ios-project-playbook.md`
   §0.2 still told users to "edit `bootstrap.sh`" with `APP_NAME`, `BUNDLE_ID`, etc.
   That path was deprecated when the script switched to reading `.env.playbook` +
   `.env.project`. Both docs now point users at the env-file flow that
   `getting-started.md` already documented correctly. README also gained a
   `.env.project.example` row in the Files table.

2. **XcodeBuildMCP install command** — `claude-code-plugins-setup.md` was missing
   the trailing `mcp` subcommand on both `claude mcp add` snippets (lines 81 and
   94). Current `xcodebuildmcp` is a multi-command CLI (`mcp`, `init`, `setup`,
   `tools`, `simulator`, …) — without the `mcp` subcommand, the binary just
   prints help and exits, so the MCP server never starts. `getting-started.md`
   was already correct; both files are now in sync.

**Affected files:** `README.md`, `ios-project-playbook.md` §0.2,
`claude-code-plugins-setup.md`.

**Action needed in your machine setup:**
- If you ran the bare `claude mcp add ... xcodebuildmcp@latest` command from an
  older copy of `claude-code-plugins-setup.md` and XcodeBuildMCP isn't actually
  showing up in `/mcp` inside Claude Code, re-run with the trailing `mcp`:
  ```bash
  claude mcp remove XcodeBuildMCP
  claude mcp add --transport stdio XcodeBuildMCP -- npx -y xcodebuildmcp@latest mcp
  ```
- No project-level changes — these are doc + per-machine MCP config fixes only.

---

## 2026-04-24 — Screenshot simulators updated to ASC's two accepted sizes

**What changed:** Phase 5 and `bootstrap.sh` Snapfile now capture on only the two
simulators whose output pixel dimensions ASC actually accepts as submissions:

- **iPhone 17 Pro Max** (1320×2868, 6.9") — replaces iPhone 14 Plus
- **iPad Pro 13-inch (M5)** (2064×2752) — unchanged

Per [Apple's current screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/),
6.9" is the primary required iPhone size (6.5" is a fallback when 6.9" is absent),
and ASC auto-scales the 6.9" submission down to 6.5", 6.3", 6.1", and older sizes.
Same scaling applies from iPad 13" → 11". Uploading only 6.3" iPhone or 11" iPad
screenshots blocks "Add for Review."

**Why this matters:**
- One simulator run (two devices) replaces the previous three-device capture.
- Apple Frames CLI has a native iPhone 17 Pro Max frame — auto-detection is exact,
  no fallback to an older bezel.
- Aligns with 2026 indie-dev consensus (Screenhance, FrameHero, SplitMetrics,
  MobileAction guides all recommend capturing at the largest accepted size and
  leaning on ASC auto-scale).

**AppMockUp escape hatch:** If you want iPhone 17 Pro or iPad Pro 11" as your
*visible* marketing frame (because those are your users' most common devices),
route through Track B — AppMockUp composites at ASC canonical resolutions
regardless of source capture size, so you can show any device while still meeting
ASC's pixel-dimension requirement.

**Affected files:** `ios-project-playbook.md` §Phase 5 (Required Device Sizes
table, important note, Snapfile sample, Apple Frames CLI device-detection note),
`bootstrap.sh` (Snapfile HEREDOC), `.claude/rules/build-deploy.md` (simulator
table).

**Action needed in your project:**
1. Update `fastlane/Snapfile` — replace `iPhone 14 Plus` with `iPhone 17 Pro Max`.
2. Delete any existing 6.5"-only screenshots in `fastlane/screenshots/en-US/iPhone 6.5" Display/`
   after the next capture run (or let `clear_previous_screenshots(true)` handle it).
3. If you had manually uploaded 6.3" or 11" screenshots to ASC, replace them with
   the 6.9" / 13" sets on your next submission.

---

## 2026-04-23 — Chain frame_screenshots into screenshots lane

**What changed:** The bootstrapped `screenshots` Fastfile lane now calls
`frame_screenshots` at the end, so `bundle exec fastlane screenshots` captures AND
frames in one command. Running framing standalone against pre-captured screenshots is
still supported via `bundle exec fastlane frame_screenshots`.

**Affected files:** `bootstrap.sh`, `ios-project-playbook.md` §Phase 5,
`.claude/rules/build-deploy.md`

**Action needed in your project:** If your Fastfile was bootstrapped with the earlier
separate lanes, update the `screenshots` lane to call `frame_screenshots` after
`capture_screenshots`. See `bootstrap.sh:344-350`.

---

## 2026-04-23 — Apple Frames CLI is the default framing tool

**What changed:** Phase 5 Screenshot Workflow in `ios-project-playbook.md` now recommends
Federico Viticci's [Apple Frames CLI](https://github.com/viticci/frames-cli) as the
default framing step, replacing AppMockUp Studio as the first-choice tool. AppMockUp
stays as "Track B" for marketing designs that need captions and branded backgrounds.

- **New Track A (default) in Step 2** — install + setup instructions, Fastlane-friendly
  one-liner, device-detection note (1284×2778 auto-frames as iPhone 13 Pro Max; no
  iPhone 14 bezel exists in the library).
- **New Fastfile lane `frame_screenshots`** in `bootstrap.sh` — runs `frames` on each
  device subfolder under `fastlane/screenshots/en-US/`.
- **Updated "Recommended Workflow by Project Stage" table** — Apple Frames CLI across
  all stages; AppMockUp reserved for marketing-heavy apps.
- **Removed `frameit` mention** — superseded by Apple Frames CLI.
- **Optional Claude Code skill** — the CLI ships a skill at `skill/SKILL.md`; install
  once to `~/.claude/skills/frames-cli/SKILL.md` for agent-native flag awareness.

**Affected files:** `ios-project-playbook.md`, `bootstrap.sh`,
`.claude/rules/build-deploy.md`

**Action needed in your project:**
1. Install the CLI: `git clone https://github.com/viticci/frames-cli.git && cd frames-cli && pip3 install Pillow && ln -s "$(pwd)/frames" ~/.local/bin/frames && frames setup`
2. (Optional) Install the Claude Code skill from `frames-cli/skill/SKILL.md` to `~/.claude/skills/frames-cli/`
3. If your Fastfile was bootstrapped before today, add the `frame_screenshots` lane (see `bootstrap.sh:350-355`) and call it between `fastlane snapshot` and `fastlane upload_screenshots`

---

## 2026-04-21 — CloudKit sync patterns added to §4.4

**What changed:** Three lessons from the Flara project added to §4.4 CloudKit & Push
Notifications in `ios-project-playbook.md`:

- **CKQuery + encrypted fields pitfall** — new row in Common CloudKit Pitfalls table:
  never use `CKQuery` on encrypted-only record types in Production; use
  `recordZoneChanges(since: nil)` instead.
- **Debounce push pattern** — cancel-and-debounce concurrent `save()` calls to prevent
  last-writer-wins race conditions under `savePolicy: .changedKeys`.
- **Three sync triggers** — always implement silent push + 15s polling + pull-to-refresh;
  `CKDatabaseSubscription` alone is unreliable on TestFlight/low battery.

**Affected files:** `ios-project-playbook.md`
**Action needed in your project:** Review your CloudKit sync layer against these patterns.

---

## 2026-04-10 — Externalize config to env files, fix bootstrap path resolution

**What changed:** `bootstrap.sh` no longer requires manual editing. All configuration is
loaded from two gitignored env files:

- **`.env.playbook`** — identity and credentials (Team ID, GitHub org, ASC keys). Set once.
- **`.env.project`** — app-specific vars (APP_NAME, BUNDLE_ID, REPO_NAME, MINIMUM_IOS).
  Edit before each bootstrap run.

**Bug fixes:**
- Fixed two `BASH_SOURCE[0]` relative path resolution bugs that caused bootstrap to fail
  after `cd`-ing into the new project directory (lines 905 and 943). Both now use
  `SCRIPT_DIR` resolved once at script start.

**New files:**
- **`.env.project.example`** — template for per-project config

**Updated files:**
- **`bootstrap.sh`** — sources env files, validates required vars, removed hardcoded placeholders
- **`.gitignore`** — added `.env.project`
- **`getting-started.md`** — updated one-time setup (add `.env.playbook` step) and
  per-project workflow (use `.env.project` instead of editing script). Steps renumbered
  from 5 to 4.

**How to upgrade your project:** No project-side changes needed — this only affects the
playbook's bootstrap workflow. Existing projects are unaffected.

---

## 2026-04-09 — Session lifecycle commands, /upgrade, testing + privacy rules

**What changed:** Major expansion of slash commands and rules:

**New slash commands:**
- **`/status`** — automated session startup briefing (replaces the startup checklist rule).
  Shows project state, branch, last session summary, flags for uncommitted changes,
  pending manual tasks, stale rules, and open Dependabot PRs.
- **`/wrapup`** — automated session end (replaces the end checklist rule). Commits,
  updates CLAUDE.md Current State, writes WORKLOG entry, updates release notes, pushes.
- **`/upgrade`** — syncs a project with playbook changes. Reads CHANGELOG.md, identifies
  entries newer than the project's `.playbook-version` marker, walks through each change
  with apply/skip/manual recommendations.
- **`/context-health`** — session hygiene gauge. Reports uncommitted files/lines, push
  status, WORKLOG freshness. Recommends checkpoint when indicators are high.

**New rules:**
- **`testing.md`** — testing strategy for solo indie v1 (what to test, what to skip,
  Swift Testing conventions, no-mock persistence philosophy)
- **`privacy-manifest.md`** — when and how to update PrivacyInfo.xcprivacy, required
  reason API categories, third-party SDK guidance

**Removed:**
- **`session-checklists.md`** — replaced by `/status` and `/wrapup` commands

**Other changes:**
- `bootstrap.sh` now copies all playbook slash commands (except `/curate`) into projects
- `bootstrap.sh` creates `.playbook-version` file for `/upgrade` tracking
- Slash commands table in `code-style.md` updated with all 10 commands

**Playbook files affected:** `.claude/commands/` (4 new), `.claude/rules/` (2 new, 1 removed),
`bootstrap.sh`, `.claude/rules/code-style.md`

**How to upgrade your project:**

1. Delete `.claude/rules/session-checklists.md` (replaced by commands)
2. Copy new rules from playbook `.claude/rules/`: `testing.md`, `privacy-manifest.md`
3. Copy new commands from playbook `.claude/commands/`: `status.md`, `wrapup.md`,
   `upgrade.md`, `context-health.md`
4. Create `.playbook-version` in project root with today's date:
   ```
   # Last synced with playbook CHANGELOG
   2026-04-09
   ```
5. Update the slash commands table in `.claude/rules/code-style.md` (add `/status`,
   `/wrapup`, `/upgrade`, `/context-health`)

---

## 2026-04-09 — Add cross-project playbook inbox with slash commands

**What changed:** New `inbox.md` file in the playbook root serves as a shared inbox where
Claude Code sessions in any bootstrapped project can log lessons learned, gotchas,
suggestions, and patterns. Two slash commands drive the workflow:

- **`/inbox {lesson}`** — available in every bootstrapped project. Logs a structured
  entry (date, project, category, context, lesson, suggested action) to the playbook's
  `inbox.md`. Can be run with an argument or interactively.
- **`/curate`** — available in the `_playbook/` directory. Walks through inbox entries
  one by one, recommends adopt/defer/discard, makes adopted changes to playbook files,
  and cleans up processed entries.

A `.claude/rules/playbook-inbox.md` rule provides guidance on what qualifies as inbox-worthy.
`bootstrap.sh` substitutes the absolute playbook path into the rule and copies the `/inbox`
command at project creation time.

**Playbook files affected:** `inbox.md` (new), `.claude/rules/playbook-inbox.md` (new),
`.claude/commands/inbox.md` (new), `.claude/commands/curate.md` (new), `bootstrap.sh`,
`.claude/rules/code-style.md` (slash commands table)

**How to upgrade your project:**

1. Copy `.claude/rules/playbook-inbox.md` from the playbook into your project's
   `.claude/rules/`
2. Replace `PLAYBOOK_PATH` in the copied file with the absolute path to your
   `_playbook/` directory (e.g. `~/Code/_playbook`)
3. Copy `.claude/commands/inbox.md` from the playbook into your project's
   `.claude/commands/`

---

## 2026-04-09 — Restructure CLAUDE-TEMPLATE.md: extract rules to .claude/rules/

**What changed:** CLAUDE-TEMPLATE.md reduced from 542 lines to ~190 lines. All operational
rules (git workflow, build/deploy, code style, WWDC25, session checklists, manual tasks,
work log) extracted into path-scoped `.claude/rules/` files that Claude Code loads
automatically by glob match. Two new rules added:

- **session-health.md** — context window awareness, proactive checkpointing, crash recovery
- **git-workflow.md** — now includes git timing guidance (commit early and often)

The core CLAUDE-TEMPLATE.md retains only project identity: overview, tech stack, UI
direction, data models, monetization, scope rules, key decisions, and App Store metadata.

`bootstrap.sh` updated to copy `.claude/rules/` files into bootstrapped projects.

**Playbook files affected:** `CLAUDE-TEMPLATE.md`, `bootstrap.sh`, `.claude/rules/` (new)

**How to upgrade your project:**

1. Create `.claude/rules/` directory in your project root
2. Copy all `.md` files from the playbook's `.claude/rules/` into your project's
   `.claude/rules/`
3. Remove the following sections from your project's `CLAUDE.md` (they now live in rules):
   - Code Style & Conventions
   - Automated Quality Tools
   - WWDC25 & iOS 26 Awareness
   - Git & Version History
   - Build & Deploy
   - Session Startup Checklist / Session End Checklist
   - Manual Tasks Handoff Rule
   - Work Log Rule
4. Add a note near the top of your `CLAUDE.md` pointing to `.claude/rules/`:
   > Operational rules (git workflow, build/deploy, code style, WWDC25, session checklists,
   > manual tasks, work log, session health) live in `.claude/rules/` and are loaded
   > automatically by path glob. Do not duplicate them here.

---

## 2026-04-09 — Public release: PII scrub + .env.playbook pattern

**What changed:** Scrubbed all personal identifiers, Apple Developer credentials,
and hardcoded org/domain references to prepare the playbook for public GitHub release.

- All Team IDs, ASC Key IDs, Issuer IDs, email, name, and domain replaced with
  generic placeholders (`YOUR_TEAM_ID`, `com.example.*`, etc.)
- Added `.env.playbook.example` — users copy to `.env.playbook` and fill in their
  own values. `.env.playbook` is gitignored.
- `bootstrap.sh` config section now has a comment pointing to `.env.playbook`
- File paths using absolute `/Users/...` replaced with `~` shorthand
- Example project names generalized to `MyApp`

**Playbook files affected:** All files.

**How to upgrade your project:**

1. Copy `.env.playbook.example` to `.env.playbook` and fill in your Apple Developer
   credentials (Team ID, ASC Key ID, Issuer ID, org, email, domain)
2. Add `.env.playbook` to your global gitignore if not already covered

---

## 2026-04-08 — CloudKit & Push Notifications gotchas + async init pattern

**What changed:** Added §4.4 covering CloudKit + Push Notifications integration
gotchas learned across multiple projects. Also added async init and
debugging tips to §3.3 Code Style.

New coverage:
- **CloudKit pitfalls table** — "Invalid bundle ID" fix, Simulator flakiness,
  Production schema immutability, CKError.unknownItem on empty containers
- **aps-environment rule** — use `development` in source; Xcode handles production
- **Self-healing async init pattern** — mutation paths re-verify preconditions,
  with Swift code example for CloudKit push
- **print() debugging tip** — when Logger categories don't surface in Xcode console

**Playbook files affected:** `ios-project-playbook.md`

**How to upgrade your project:**

These are reference sections — no project file changes needed. If your project
uses CloudKit, review §4.4 for gotchas. The async init pattern (§4.4) and
debugging tip (§3.3) apply to any project.

---

## 2026-04-02 — Automated release lane with metadata and screenshots

**What changed:** The release pipeline is now fully automated. Previously the `release`
lane skipped both metadata and screenshots (`skip_metadata: true`). Now it syncs metadata
from `fastlane/metadata/en-US/` to App Store Connect on every release.

New additions:
- **Pre-populated metadata files** — `name.txt`, `description.txt`, `release_notes.txt`,
  URLs auto-filled with GitHub Pages links; new `promotional_text.txt` and `marketing_url.txt`
- **Deliverfile** — configures `deliver` with safe defaults (`force: true`, no auto-submit)
- **Snapfile** — configured for required ASC device sizes (6.5" iPhone, iPad 13")
- **ScreenshotTests.swift** — UI test template for automated screenshot capture
- **Commented-out UI test target** in `project.yml` (uncomment after `fastlane snapshot init`)
- **3 new Fastlane lanes:** `screenshots`, `upload_metadata`, `upload_screenshots`
- **release.yml** — GitHub Actions workflow for App Store release (manual dispatch)
- **`/release` slash command** — validates metadata, syncs, builds, uploads, tags

**Playbook files affected:** `bootstrap.sh`, `CLAUDE-TEMPLATE.md`

**How to upgrade your project:**

1. Create `fastlane/Deliverfile`:
   ```ruby
   app_identifier CredentialsManager::AppfileConfig.try_fetch_value(:app_identifier)
   force true
   submit_for_review false
   automatic_release false
   precheck_include_in_app_purchases false
   ```

2. Create `fastlane/Snapfile` (update scheme and devices for your app):
   ```ruby
   # Devices matching ASC required screenshot sizes
   devices([
     "iPhone 14 Plus",             # 6.5" — REQUIRED for submission (1284x2778)
     "iPad Pro 13-inch (M5)"      # 13"  — REQUIRED for submission (2064x2752)
   ])
   languages(["en-US"])
   scheme("YourAppUITests")
   output_directory("./fastlane/screenshots")
   clear_previous_screenshots(true)
   override_status_bar(true)
   ```
   **Important:** ASC requires iPhone 6.5" screenshots (1284x2778). iPhone 17 Pro
   outputs 6.3" resolution — it does NOT satisfy this requirement. Use iPhone 13 Pro Max
   or iPhone 14 Plus for the mandatory 6.5" size.

3. Populate `fastlane/metadata/en-US/` files with real content (name, description,
   keywords, release notes, URLs). Add `promotional_text.txt` and `marketing_url.txt`.

4. Add 3 new lanes to your `Fastfile` (`screenshots`, `upload_metadata`,
   `upload_screenshots`) — see `bootstrap.sh` for the full lane definitions.

5. Update the `release` lane: change `skip_metadata: false`, add `force: true`.

6. Copy `.github/workflows/release.yml` from `bootstrap.sh` (mirrors `testflight.yml`
   but runs `fastlane release`).

7. Copy `.claude/commands/release.md` from `bootstrap.sh`.

8. Add `/release` row to your `CLAUDE.md` slash commands table.

9. Create `fastlane/screenshots/en-US/` directory and `fastlane/screenshots/.gitkeep`.

10. (Optional) Create `YourAppUITests/ScreenshotTests.swift` and uncomment the UI test
    target in `project.yml` after running `bundle exec fastlane snapshot init`.

---

## 2026-04-02 — Harden /deploy command (profile check, PATH fix, cleanup)

**What changed:** The `/deploy` slash command now checks that provisioning profiles are
installed locally *before* running fastlane. Previously, fastlane would modify
`project.pbxproj` with signing settings, then fail when profiles were missing — leaving
dirty project files that had to be manually restored.

Also fixed: SwiftLint now uses full Homebrew path (`/opt/homebrew/bin/swiftlint`), the
fastlane invocation includes PATH and locale exports in both template versions, and the
fallback section now includes `git checkout -- *.xcodeproj` to restore project files.

**Playbook files affected:** `bootstrap.sh`, `ios-project-playbook.md` (deploy command)

**How to upgrade your project:**

Replace `.claude/commands/deploy.md` with the updated version. Key changes:
1. New step 1 checks `~/Library/MobileDevice/Provisioning Profiles/` for required
   profiles before running fastlane — stops early if missing
2. SwiftLint uses full path: `/opt/homebrew/bin/swiftlint lint --strict --quiet`
3. Fastlane invocation includes PATH + locale exports:
   `export PATH="/opt/homebrew/opt/ruby/bin:$PATH" && export LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8 && set -a && source .env.fastlane && set +a && bundle exec fastlane beta`
4. Fallback now restores project files: `git checkout -- *.xcodeproj`

See `bootstrap.sh` or `ios-project-playbook.md` for the full updated command.

---

## 2026-04-02 — Fix lefthook pre-commit hooks (PATH + glob)

**What changed:** Two fixes to `lefthook.yml`:

1. **PATH fix:** Claude Code sessions don't always inherit the full shell PATH, so
   Homebrew-installed binaries (`gitleaks`, `swiftlint`) fail with `command not found`.
   Fixed by using full paths (`/opt/homebrew/bin/...`).

2. **Glob fix:** Lefthook's default glob matcher (`gobwas`) treats `**` as matching 1+
   directories, not 0+. So `*.{swift}` only matched root-level files and missed
   subdirectories. Fixed by adding `glob_matcher: doublestar` (standard behavior where
   `**` matches 0+ directories) and using `**/*.{swift}` as the glob pattern.

**Playbook files affected:** `bootstrap.sh`, `ios-project-playbook.md` (lefthook template
+ troubleshooting table)

**How to upgrade your project:**

Replace your `lefthook.yml` with:

```yaml
glob_matcher: doublestar

pre-commit:
  parallel: true
  commands:
    swiftlint:
      glob: "**/*.{swift}"
      run: /opt/homebrew/bin/swiftlint lint --strict --quiet {staged_files}
    gitleaks:
      run: /opt/homebrew/bin/gitleaks protect --staged --verbose

commit-msg:
  commands:
    conventional-commit:
      run: |
        MSG=$(head -1 "{1}")
        echo "$MSG" | grep -qE '^(feat|fix|docs|refactor|test|chore|ui|perf|ci)(\([a-z0-9-]+\))?!?: .{1,72}$' || \
        (echo "❌ Commit message must follow conventional commits format" && \
         echo "   Example: feat(live-activity): add stop button" && exit 1)
```

The `commit-msg` hook uses only shell builtins (`head`, `grep`, `echo`) so it doesn't
need the PATH fix.

---

## 2026-04-02 — Document multi-target fastlane signing for app extensions

**What changed:** Added comprehensive guidance for signing app extensions (widgets, share
extensions, etc.) in fastlane and CI. The bootstrap Fastfile template now includes
comments showing where to add extension targets. Section 4.1 in the playbook now covers
the full multi-target setup: Fastfile changes, CI provisioning profile installation,
GitHub secrets, and Apple Developer Portal checklist.

**Playbook files affected:** `ios-project-playbook.md` (§4.1 expanded),
`CLAUDE-TEMPLATE.md` (callout added to Build & Deploy), `bootstrap.sh` (Fastfile comments)

**How to upgrade your project:**

If your app has extension targets (widgets, etc.):
1. Update your `Fastfile` to add a `targets:` filter to the existing
   `update_code_signing_settings` call for the main app target
2. Add a second `update_code_signing_settings` block for each extension target with
   its own `profile_name`, `bundle_identifier`, and `targets` filter
3. Update `export_options.provisioningProfiles` in `build_app` to include all bundle IDs
4. Apply the same changes to both `beta` and `release` lanes
5. In `testflight.yml`, update the "Install provisioning profile" step to install
   each extension's profile as a separate `.mobileprovision` file, and update cleanup
6. Add `PROVISIONING_PROFILE_<EXT>` GitHub secrets for each extension

If your app is single-target, no changes needed.

---

## 2026-04-02 — Add WORKLOG.md session diary pattern

**What changed:** Projects now use a separate `WORKLOG.md` file as a gitignored session
diary. CLAUDE.md remains the stable reference doc; WORKLOG.md tracks what happened
session by session (what changed, decisions, blockers). This keeps CLAUDE.md clean and
gives new sessions rich context without re-reading the codebase.

**Playbook files affected:** `CLAUDE-TEMPLATE.md`, `bootstrap.sh`,
`ios-project-playbook.md`, `getting-started.md`

**How to upgrade your project:**

1. Add `WORKLOG.md` to your `.gitignore` (alongside `MANUAL-TASKS.md`)
2. Create `WORKLOG.md` in your project root with this header:
   ```markdown
   # [APP_NAME] Work Log

   > Session diary for Claude Code sessions. Reverse-chronological.
   > CLAUDE.md is the reference doc; this file tracks what happened session by session.
   > This file is gitignored — local scratchpad only.

   ---
   ```
3. In your `CLAUDE.md`, update the "Current State" callout to:
   > Update this section and WORKLOG.md at the end of every session. CLAUDE.md gets a
   > summary update; WORKLOG.md gets the detailed session diary entry.
4. Add to your Session Startup Checklist (as step 2, after reading CLAUDE.md):
   - **Read `WORKLOG.md`** — review recent session history for context
5. Add to your Session End Checklist (after updating Current State):
   - **Update `WORKLOG.md`** with detailed session diary entry
6. Add the "Work Log Rule" section to your CLAUDE.md (see `CLAUDE-TEMPLATE.md` for
   the full section including entry format and rules)
7. If your CLAUDE.md has accumulated session history in the Current State section,
   migrate it into WORKLOG.md entries and trim Current State back to a summary
