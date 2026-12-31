# Cat Cursor investigation and Animal Cursor Studio

## Version 2 · 2026-12-30 · Gesture, audio and editor verification

From the authorised studio project run node Tests/browser.mjs --focused or the full node Tests/browser.mjs. The original test failed before the animation table existed. The revised suite passed 16 seek, wrap and step checks, seven emulated gestures, cancellation, three nonzero analyser peaks and silence after mute. Browser signals cannot verify human hearing. Use DEVICE-CHECK.md for physical devices. No real phone was connected.

For authorised online sampling use node Tests/browser.mjs --sites --gestures. Enable touch before reloading the page. Without reload the reference kept desktop controls. Observe visible button.on states and sample changing frame counters. Keep the resulting site-gestures.json private. Avoid copying artwork. The rabbit's 16 counts and estimated playback speeds are documented in ANIMATION-SYSTEM.md. Keep peak contact count until the last release, cancel pending holds on movement, blur and pointer cancellation, and test both short and broad reversals. Frame timing and gesture thresholds remain approximations.

Studio-Workstation supervisors with editor permission can run node CommandCentre/test.js and ./CommandCentre/Test-CursorEditor.ps1. The VS Code 1.151.1 test verified the centre.cursorStudio tree item, command, preview data and active tab in Command Centre 1.3.4. Exit code alone missed an early failure in an untrusted fixture. Require the unique verified.json marker. The disposable fixture process disables workspace trust only for its synthetic test root. Never disable trust for an operator workspace. Chrome and editor test profiles remain private. The normal installed extension was not changed. Build the VSIX with python -I -B CommandCentre/package.py. The cursor-editor recovery group covers the runtime and tests.

Updated release Animal-Cursor-Studio-1.zip contains 47 files. From the workstation run python -I -B RunLibrary/cursor_studio.py --release 1 for the matching evidence check. Add --capture only for authorised new archives. Run 2026-12-30T18-05-33-849Z-a0735805 reopened via viewer.load. The original release remains separately sealed.

Version 1 · 2026-12-30 · Windows Chrome 159.0.8154.113 · Node v26.14.0

## Browser tools and evidence

The three public targets were https://play.catcursor.space/ (interactive playground), https://www.catcursor.space/pets.html (catalogue) and https://www.catcursor.space/ (product description). Use real interactions for behaviour. Public documentation and web lookups were supporting evidence. Keep site imagery and recordings private. No desktop app, paid package, proprietary artwork, music or source was needed.

Playwright was unresolved in isolated Python and local Node during this investigation. The working fallback was installed Chrome through Node built-ins, without a package install. Puppeteer was not used. External application permission applies only to the current task. Do not inherit it from this record.

Within the authorised Animal-Cursor-Studio project, inspect Tests/browser.mjs. The complete original script is also in the sealed ZIP described in repository.md. It uses child_process.spawn, fs and pathToFileURL. Resolve the authorised Chrome binary first. The recorded Windows path was C:/Program Files/Google/Chrome/Application/chrome.exe. Use headless mode, a fresh ignored project-local .chrome-* user data directory, disabled sync and background networking, and --remote-debugging-pipe. Never use a personal profile. The runner creates profiles and does not delete them. Plan authorised cleanup after Chrome exits.

1. Connect CDP on child streams 3 and 4. Frame JSON with a null byte, preserve partial chunks, match replies by id and set timeouts. Create and attach a target with flatten enabled and include sessionId on page calls.
2. Enable Network, Runtime, Page and Performance. Log request types, exceptions and console errors. In the offline test call Network.emulateNetworkConditions with offline true before navigating to the file URL. Check for attempted HTTP and HTTPS requests even when blocked. The initial sandbox timed out at Network.enable. A permitted retry succeeded. A timeout alone cannot diagnose a site outage.
3. Use Emulation.setDeviceMetricsOverride at 1280×800 and 390×844. Drive Input.dispatchMouseEvent through slow and fast circles, zigzags, exit, return, holds, clicks, drag and wheel. Enable touch emulation for touchStart, touchMove and touchEnd. Repeat equivalent paths on the local build. Verify coordinate offsets separately.
4. Record Page.captureScreenshot frames, timestamps and Performance.getMetrics. Use Runtime.evaluate for DOM state and safe public signals. A canvas context probe can initialise an unused surface. Script strings do not establish runtime calls. Buttons alone missed links, labels and select options. Inspect visible controls and wait for state changes. Never automate purchases, authentication, downloads or unrelated navigation.
5. Close only the owned session. Treat recordings as timed samples. Keep site evidence outside shared releases.

## Reproduction and findings

Run node build.mjs in the project, then node Tests/browser.mjs for local offline checks. The optional node Tests/browser.mjs --sites needs a fresh approved online session and overwrites private observations. Preserve prior evidence before rerunning. Use browser tools only within permission.

Play exposed eight pet choices, Canvas 2D surfaces, animation controls, sound on/off and a rabbit Sleep sequence of 32 frames. The catalogue listed 24 paid add-ons and one free unicorn during the visit. No exact motion constants or full audio pipeline were established. See the project's RESEARCH.md, WEBSITE-ANALYSIS.md, IMPLEMENTATION-ANALYSIS.md and ANIMAL-INVENTORY.md.

## Implementation

source/page.html supplies the shell. settings.js validates bounded JSON, stores settings and builds controls. art.js draws original pixel pets and a cached background. engine.js tracks pointers, delayed steering, collision proxies, poses, toys and opt-in Web Audio effects. main.js drives visible requestAnimationFrame updates and timing. build.mjs combines the modules into Animal-Cursor-Studio.html. No runtime server, CDN, Node or Python dependency. Open the HTML in Chrome, move or tap, change pet or mode, pause and step, reset, close the tab.

Use bounded substeps up to 1/120 second and cap elapsed time at 70 ms. Subtract damping times velocity from spring attraction beyond the follow radius. Cap acceleration and speed, apply exponential friction, then integrate position. Separate jump height from planar steering. Limit audio voices and particles. Check hidden tabs and low-resource mode. All-pairs separation scales quadratically.

The recorded 18 assertions included selection, tracking, storage, in-memory JSON export/import, theme, mute, frame step, sleep, edges and stability. Additional checks covered console exceptions, requests and mobile overflow. For 1, 5, 10, 20 and 50 pets measured average FPS was 57.84, 59.54, 60.01, 60.00 and 60.00. Samples lasted about 2.2 seconds each. Do not use these as universal performance promises. Physical mobile devices, audio listening, restart persistence, exact parity and long runs were not verified. See recordings/results.json, TEST-REPORT.md and PERFORMANCE-REPORT.md.
