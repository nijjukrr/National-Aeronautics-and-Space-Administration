# Auto Experience Implementation

Date: 2026-12-06

## Architecture

The implementation preserves the existing single-page structure, Lenis instance, canvas films, audio, visual effects, and single `requestAnimationFrame` loop.

Auto Experience is now a five-state controller:

- `IDLE`: manual scrolling; the progress rail follows the current document position.
- `STARTING`: captures the current normalized progress and prepares a short transition.
- `PLAYING`: elapsed time advances normalized progress and maps it to document scroll.
- `PAUSED`: retains the exact scroll/media position and allows unrestricted manual control.
- `COMPLETED`: holds at the end and offers replay.

The default full journey is configured by `AUTO_DURATION_MS = 30000`. Resuming uses the remaining fraction of the same 30-second timeline, so it does not restart or change pace.

## Synchronization

One normalized value drives the automatic journey. Each animation frame maps it to the current maximum scroll offset. The existing visual engine reads that scroll position in the same master frame and derives:

- Spider-Man sequence frame.
- Type-world transforms.
- Story and project transitions.
- Portal film frame.
- HUD chapter and progress.
- Audio envelopes.

No interval, second RAF loop, duplicate smooth-scroll engine, or continuous video seeking was added.

## Frame-cache design

The previous implementation retained 704 `Image` objects indefinitely. The new `Seq` cache:

- Loads a small opening window.
- Prioritizes the current frame and nearby future/previous frames.
- Limits concurrency.
- Drops stale queued work after a large timeline movement.
- Evicts the farthest decoded images when the cache cap is reached.
- Clears image event handlers and source references during eviction.
- Defers portal priming until it is within four viewports or Auto Experience forecasts it.

Desktop cache limits are 34 fall frames and 28 portal frames. Mobile limits are 22 and 18. The underlying media files remain unchanged.

The authored fall timeline ends at frame 424. Active sequence loading therefore uses frames 0-424. Original frames 425-464 remain on disk, and direct content references such as the menu preview for frame 440 continue to work.

## Interaction rules

- Clicking while playing stops immediately and enters `PAUSED`.
- Clicking while paused resumes from current scroll position.
- Wheel, touch, or navigation-key input pauses automatic playback.
- Opening navigation pauses automatic playback.
- Hiding the document pauses playback and requires deliberate resume.
- Reduced-motion users receive manual mode; continuous automatic scrolling is disabled.
- Completion does not restart automatically. Replay explicitly returns to the start.

## Files changed

- `index.html`: accessible Auto Experience control, supporting copy, live status, and progress rail.
- `css/style.css`: state styling and compact mobile presentation.
- `js/main.js`: bounded cache and normalized state machine.
- Documentation in `docs/`.

