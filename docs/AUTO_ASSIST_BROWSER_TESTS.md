# Auto Experience Browser Tests

Date: 2026-12-06  
Browser: Chromium-based in-app browser against the local range-enabled server

## Results

| Journey | Result | Evidence |
| --- | --- | --- |
| Open and enter | PASS | Loader reached 100%; Enter without sound removed the lock and started the intro. |
| Start Auto Experience | PASS | State changed from `IDLE` to `PLAYING`; scroll and fall canvas advanced. |
| Spider-Man synchronization | PASS | Canvas frames advanced with scroll-derived story progress; no independent seeking path exists. |
| STOP midway | PASS | State changed to `PAUSED`; measured drift was 0 px over 1.2 s. |
| Manual scrolling after STOP | PASS | Manual scroll changed position while the state remained `PAUSED`. |
| Resume | PASS | Continued from current location; observed transition movement was approximately 4.2 px, not a restart. |
| Complete experience | PASS | Reached 18,261.76/18,262 px, `COMPLETED`, and displayed Replay experience. |
| Console | PASS | No captured warnings or errors during the complete desktop journey. |
| 375 px mobile | PASS | No horizontal overflow; automatic playback and zero-drift STOP verified. |
| Reduced motion | PASS | Headless Chrome with forced reduced motion rendered `aria-disabled="true"` on the control. |
| Visibility pause | PARTIALLY VERIFIED | Handler and state transition are implemented; browser tab-selection automation did not reliably begin playback before hiding the tab. |
| Physical touch/device decoding | NOT VERIFIED | Requires a physical or emulated mid-range mobile device with performance tracing. |

## Responsive checks

- 375 x 812: passed width and control-layout check.
- Default desktop browser (~1024 px CSS width): completed full workflow.
- Prior audit confirmed no overflow at 768 and 1440 px; source changes preserve the same page layout and only compact the HUD control below 760 px.
- 1920 px was not available in the current in-app browser session.

## Build and validation

This repository is a static HTML/CSS/JavaScript project and has no package manifest or production build command. Validation used:

- `node --check js/main.js`
- `git diff --check`
- Local range-enabled production-style static server
- Real-browser functional journey
- Headless Chrome reduced-motion DOM verification

No dependencies were installed.

