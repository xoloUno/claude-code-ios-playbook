---
description: App Intents / App Shortcuts gotchas — the 10-entry build-time cap, unreliable simulator dispatch, where shortcuts surface, and running control and Live Activity buttons in the app
globs: **/*Intent*.swift, **/*Shortcut*.swift, **/*AppShortcuts*.swift
---

# App Intents & App Shortcuts

Empirically-verified traps when working with `AppShortcutsProvider` / App Intents. Each costs
real debugging time because it doesn't surface where you'd first look.

## `AppShortcutsProvider` is hard-capped at 10 entries

`AppShortcutsProvider.appShortcuts` accepts at most **10 entries per app**. Going over fails the
build:

> error: Found N App Shortcuts, but each app may have at most 10

The cap is enforced by **`appintentsmetadataprocessor`** (an Xcode build phase), **not** by
SourceKit or the Swift compiler — so the file compiles, SourceKit looks happy, and the failure
only appears during a full build's app-intents processing step. Easy to miss when iterating
without building. Apple's guidance ("between 4 and 10 of the most useful shortcuts", WWDC22
"Implement App Shortcuts with App Intents") is enforced as a hard upper bound.

The limit is on the **registered entry count**, not source lines — a
`for case in SomeEnum.allCases` loop inside `AppShortcutsBuilder` compiles but still generates
too many entries at build time and is rejected.

**When an app has more than ~10 first-class actions**, the pattern is:

1. Register the most broadly-useful subset (≤10, including any generic "open picker" entry).
2. Use a **parameterized intent** (e.g. `StartIntent(target: SomeEnum)`) so Siri voice-matches
   `"<verb> <any value>"` via the enum's `caseDisplayRepresentations` — one entry covers the
   whole set.
3. Layer dynamic `UIApplication.shared.shortcutItems` (a separate API, with its own ~4-entry
   home-screen limit) for recency-driven menu entries. The two coexist cleanly.

A quick count when you need one: `grep -c "AppShortcut(" <YourShortcutsProvider>.swift`.

## AppShortcut dispatch can fail on the Simulator — verify on a real device

AppShortcut **dispatch** (tapping a shortcut from Spotlight or the Shortcuts app) has been seen
to fail on the Simulator even for a known-good, shipping configuration: the shortcuts appear in
Spotlight / Shortcuts (so metadata extraction works), but tapping returns "Shortcuts couldn't
find shortcut" / "Unable to run app shortcut". Verified on the iOS 26.5 simulator (2026-05-14)
against an App Store configuration that dispatched correctly on a real device with the **same
binary**. Sim reboot, erase, app reinstall, and fresh DerivedData did **not** fix it — it's a
simulator-only dispatch failure, not an app bug.

**Apply:**

- Do not iterate on `AppShortcutsProvider` changes through the Simulator — each cycle burns
  install/test/erase time confirming nothing. Verify dispatch on a **real device** (TestFlight
  build) before committing follow-ups.
- The build-time surfaces ARE checkable without a device: the 10-cap above, and the extracted
  `.appintents/extract.actionsdata` metadata (`autoShortcuts` count, `phraseTemplates`,
  `shortTitle`, `systemImageName`). Inspect those to confirm what the metadata processor
  produced — they catch build-time issues (wrong icon, missing phrase), not runtime dispatch.
- Mixing pre-baked and parameterized variants of the same intent type may not coexist cleanly;
  verify on a real device before relying on it.

## Where App Shortcuts surface — and their phrases per locale

App Shortcuts appear in **Spotlight, the Shortcuts app and Siri**. They do **not** appear on the
app icon's long-press menu, which shows Home Screen quick actions (`UIApplicationShortcutItem`),
a separate API. Write device test steps for the real surfaces.

If a localized app exposes App Shortcuts, give it an `AppShortcuts.xcstrings` with phrases for
each locale. Without one, the Siri phrases exist only in the development language.

## Controls and Live Activity buttons that run in the app

- **A control that opens the app to a destination:** give it an intent that adopts
  `OpenIntent` and `TargetContentProvidingIntent`, compile that intent into both the app and
  the widget extension, and use it as `ControlWidgetButton(action:)`. The scene's
  `.onAppIntentExecution(IntentType.self) { intent in … }` receives it with its target before
  the scene becomes active, and `perform()` runs in the app process, on cold, warm and
  foreground taps (iOS 27.0 Simulator). Files that use `onAppIntentExecution` need
  `import AppIntents` next to SwiftUI. Never return `OpenURLIntent` with a custom scheme from
  a control: the URL is dropped.
- **A button that must run through the app's own model:** a plain `AppIntent` from a widget
  or control runs in the widget extension. Two system intent types run in the app's process
  even when the button lives in the extension, so one command path serves the app, Siri, the
  Lock Screen and Control Center. Pick by where the button is:
  - **On a Live Activity, or a button that starts one:** `LiveActivityIntent`.
  - **On a Home Screen widget or a Control Center control:** `AudioPlaybackIntent`. iOS 27
    hands a `LiveActivityIntent` from those to the Shortcuts runner, which waits 3 s after
    `perform()` returns for a Live Activity to start, and the widget or control drops taps
    until then. With `AudioPlaybackIntent` a widget press went from about 5 s to under 0.2 s
    (iOS 27.3, Simulator and device). The conformance only picks the process: the app needn't
    play audio. Not yet checked: whether it interrupts other audio playing on the phone.

  Compile the intent into both targets and put its `perform` body behind an app-only
  compilation condition (`SWIFT_ACTIVE_COMPILATION_CONDITIONS: "$(inherited) <APP>_APP"` on
  the app target). An intent launch has no scene, so work a `.task` starts (StoreKit
  listener, store load) must also be reachable from the intent, through an idempotent
  `start()`.
- To see where a press spends its time and which process runs it, on the Simulator:
  `xcrun simctl spawn <UDID> log stream --level debug`, filtered to the `com.apple.shortcuts`
  subsystem and chronod's `interactions` category.
- Darwin notifications don't launch or resume a suspended app, so an extension-to-app relay
  built on them works only while the app is in the foreground.

See [`simulator.md`](simulator.md) for the broader "the simulator lies" gotchas.
