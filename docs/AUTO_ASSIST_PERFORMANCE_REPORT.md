# Auto Experience Performance Report

Date: 2026-12-06

## Baseline

- 465 fall frames plus 239 portal frames were eventually retained as reachable `Image` objects.
- Theoretical decoded RGBA exposure was approximately 3.35 GiB if all decoded surfaces remained resident.
- Portal loading began immediately after the fall loader completed, regardless of proximity.
- Auto duration depended on page pixel height. The audited desktop layout implied approximately 83 seconds.

## Implemented comparison

| Area | Before | After |
| --- | --- | --- |
| Fall cache | Up to 465 retained images | 34 desktop / 22 mobile maximum |
| Portal cache | Up to 239 retained images | 28 desktop / 18 mobile maximum |
| Portal start | Immediately after fall loading | Within four viewports or forecast by Auto Experience |
| Fall active range | 0-464 loaded | 0-424 loaded by the cinematic timeline |
| Auto duration | Pixel-height dependent, ~83 s in audit | 30 s full normalized timeline |
| Animation loops | One | One |
| Smooth-scroll engines | Lenis only | Lenis only |

The new maximum retained sequence surfaces are approximately 220 MiB on desktop and 142 MiB on mobile at source dimensions if every cached image has a full RGBA decode simultaneously. Actual browser memory may differ because decoded surfaces are browser-managed. This is an upper-bound calculation, not a live heap measurement.

## Runtime observations

- A complete desktop Auto Experience rendered through the fall, project sections, portal, and contact ending.
- Browser console: zero warnings and zero errors captured during the completed journey.
- STOP scroll drift over 1.2 seconds: 0 px.
- Resume transition movement observed: approximately 4.2 px before normal progression, with no large jump.
- Completion: scroll position 18,261.76 px of an 18,262 px maximum; state `COMPLETED`.
- Mobile width: 361 px client width and 361 px scroll width at a 375 px viewport; no horizontal overflow.
- Mobile STOP drift over 0.7 seconds: 0 px.

## Loading behavior

The local server log confirmed that the initial sequence request window begins with fall frames 0-5 rather than all frames. During a complete automatic journey, frames are progressively requested as their timeline regions are reached. The portal requests begin only near the portal portion of the journey.

The full journey can still transfer most active frames because every frame is needed for playback. The improvement is bounded decoded retention and deferred work, not removal of visual fidelity.

## Measurements not available

The available browser automation did not expose reliable live process memory, Chrome tracing, or long-task/FPS telemetry. No 60 FPS or zero-jank claim is made. A representative mid-range physical phone and Chrome Performance recording remain recommended before publication.

