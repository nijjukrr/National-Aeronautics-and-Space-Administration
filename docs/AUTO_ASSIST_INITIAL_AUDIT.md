# Auto Assist Initial Audit

Date: 2026-12-06  
Repository state audited: `main` at `f4a5395956e5a5bfb3005fdd950169ec81ae449f`

## Scope and status

This was a read-only architecture, media, performance, and browser audit. No application source, media, dependency, or deployment file was changed. The only added file is this report.

The repository is a single-page, framework-free cinematic portfolio. The README is directionally correct about the scroll-driven storytelling, Lenis integration, and two frame-sequence films, but its asset inventory is stale: the cloned repository does contain the full frame sequences, audio, and intro video.

## Existing animation architecture

- `index.html` contains one long document split into sticky story, work, about, services, portal, and contact sections.
- `css/style.css` supplies sticky stages, responsive layouts, transforms, opacity transitions, grain, shake, marquee, cursor, and reduced-motion overrides.
- `js/main.js` is the animation controller. It builds the 3D type world, preloads film frames, measures section geometry, maps scroll position to a narrative timeline, draws two canvas films, updates DOM transforms, manages audio, and drives Lenis.
- There is one continuous `requestAnimationFrame` loop (`loop()` / `step()` at lines 1259-1299). It calls `lenis.raf(now)` and every visual updater on every animation frame. There is no second application RAF loop, so duplicate RAF scheduling is not the identified cause of lag.
- Section offsets and canvas sizes are cached by `measure()` and recalculated on load, font readiness, and debounced resize. This is sound. A few layout reads still occur during active animation, notably `offsetWidth` / `offsetHeight` in the services preview and total `scrollHeight` reads.
- Most visual movement uses `transform` and `opacity`, with selective `will-change`. The code already avoids a conventional high-frequency `scroll` handler.

## Current scroll implementation

- Lenis `1.1.13` is loaded from unpkg and is the only smooth-scroll library.
- Lenis is advanced inside the single application RAF loop.
- Manual navigation uses `lenis.scrollTo()` and cached section geometry.
- The existing `Auto Assist` is real, not decorative. It uses one linear `lenis.scrollTo(maxScroll)` call, stops on wheel, touch, or scroll-related keyboard input, and has a native-scroll fallback based on elapsed frame time.
- The implementation is only a boolean (`S.autoAssist`), not the requested `IDLE / STARTING / AUTO_PLAYING / PAUSED / COMPLETED` state machine.
- Stopping cancels Lenis by stopping and immediately restarting it. Starting again calculates a new journey from the current position, but the UI does not distinguish pause, resume, completion, or restart.
- Its duration is `remainingPixels / 340`. In the 1440 px browser audit the page had about 28,270 scrollable pixels, which implies roughly 83 seconds from the top, far above the requested 25-35 second cinematic target.
- Auto Assist starts automatically after the 24.46-second intro ends. This is surprising behavior for a visitor control and does not provide an explicit `STARTING` transition or readiness check.

## Existing media implementation

### Opening video

`assets/intro/intro_sequence.mp4`

- H.264 video with AAC audio
- 1280 x 720
- 24 fps
- 24.46 seconds
- 11.37 MiB (11,922,847 bytes)
- Rendered through `<video playsinline preload="auto">`
- Playback starts only after an explicit Enter action, so sound can be enabled safely. If playback rejects, the code retries muted.

The opening video is not marked `autoplay` or `muted` in markup. The current click-gated experience is valid, but it does not yet implement the requested muted-autoplay-first behavior with an explicit blocked-autoplay fallback.

### Spider-Man swinging film

`assets/fall/000.webp` through `assets/fall/464.webp`, plus `assets/fall/spiderman_audio.mp3`

- 465 WebP frames
- Actual sampled frame dimensions: 1920 x 760, not the 720 x 1280 dimensions stated in the README
- Compressed frame-sequence size: approximately 19.07 MiB (the folder is 19.65 MiB including audio)
- Separate MP3 duration: 28.259 seconds, 605,883 bytes
- Frame 232 visibly contains Spider-Man swinging above a city; the inspected opening and ending frames are valid sequence endpoints, with the final frame black.
- Scroll progress maps through `FRAME_KEYS` to frames 0-424. Frames 425-464 are loaded but are not reached by the current `frameAt()` timeline.
- Canvas output is capped at 1.35 device pixel ratio and uses cover drawing.

### Portal film

`assets/portal/000.webp` through `assets/portal/238.webp`, plus `assets/portal/portal_audio.mp3`

- 239 WebP frames
- Actual sampled frame dimensions: 1280 x 720, not the 1600 x 900 dimensions stated in the README
- Compressed frame-sequence size: approximately 8.10 MiB (the folder is 8.26 MiB including audio)
- Separate MP3 duration: 10.08 seconds, 161,865 bytes
- Scroll progress maps the visible portal section to frames 0-238.

## Frame loading behavior

`Seq.load()` uses a useful coarse-to-fine order and limited concurrency (eight fall requests, then four portal requests). That makes early scrubbing possible before every frame arrives. However, it ultimately creates and retains an `Image` object for every successfully loaded frame in `Seq.imgs`.

This means the page eventually retains references to all 704 frame images. Their compressed transfer size is modest, but their theoretical full RGBA decode footprint is approximately:

- Fall: 465 x 1920 x 760 x 4 bytes = about 2.53 GiB
- Portal: 239 x 1280 x 720 x 4 bytes = about 0.82 GiB
- Combined theoretical decoded footprint: about 3.35 GiB

Browsers may evict decoded surfaces, so this is not a claim that the tab always consumes 3.35 GiB. It does establish severe decode/cache pressure on constrained devices because JavaScript keeps every source image reachable and frames may be repeatedly decoded after eviction.

## Browser observations

The site was served locally and inspected in a real Chromium-based in-app browser.

- Loader reached 100% and enabled both entry buttons.
- `Enter without sound` removed the body lock and began the 24.46-second intro video.
- No browser console errors or warnings were captured during the inspected entry flow.
- The opening experience rendered at desktop and mobile sizes.
- Responsive width checks showed no page-level horizontal overflow:
  - 375 px viewport: client width 361, scroll width 361
  - 768 px viewport: client width 754, scroll width 754
  - 1440 px viewport: client width 1425, scroll width 1425
- The measured total page height changed substantially by breakpoint (approximately 26,378-29,170 px), which makes a fixed pixels-per-second auto-scroll duration inconsistent across devices.
- The live browser confirmed that the opening video and existing Auto Assist control are present. A full end-to-end Auto Assist journey was not completed in this audit because the local browser session ended before that long-running interaction could be measured. No FPS or long-task number is claimed.

## Current performance problems and root causes

### 1. Unbounded frame retention is the primary structural problem

All 704 WebP frames are progressively requested, decoded, and kept reachable for the life of the page. On desktop this creates avoidable memory and decode pressure; on mobile it can cause garbage collection, decode churn, dropped frames, or tab eviction. The loader UI is not tied to these sequences, so the heavy background work continues after the visitor enters.

### 2. Nonessential media begins loading too early

The 465-frame fall sequence starts immediately, followed by all 239 portal frames, while the intro MP4 also uses `preload="auto"`. The portal sequence is far below the fold but is fully loaded without proximity or interaction gating. Network transfer is only about 40 MiB across intro and sequence media, but hundreds of independent requests and decode operations compete with the intro and first interaction.

### 3. The master loop performs work continuously

The single RAF design is correct, but `step()` runs indefinitely, including while the loader is open, the tab is idle, and sections are off-screen. It calls all section updaters, the cursor, audio logic, spotlight rendering, and Lenis every frame. Several updaters early-return when off-screen, but the loop is never suspended for a hidden document and does not use a dirty/active-section scheduler.

### 4. High-frequency DOM writes remain substantial in cinematic sections

During the story and portal timelines, many inline styles are rewritten every frame across type-world elements, arches, canvases, tiles, HUD, cursor, and effects. The values are mostly transform/opacity, which is appropriate, but there is no general change guard. The page can therefore submit repeated style and compositing work even when the effective frame or state has barely changed.

### 5. Auto duration is coupled to pixel height rather than normalized story progress

The same visual story takes different time at different breakpoints because page height changes. The desktop sample would take about 83 seconds. This prevents predictable synchronization with the 28.259-second Spider-Man audio/sequence and conflicts with the requested 25-35 second experience.

### 6. The fall timeline loads unused tail frames

The current frame key map stops at frame 424, but the loader retains frames 425-464. This wastes 40 requests and their decode/cache cost unless those frames are intentionally restored to the story mapping.

### 7. Lifecycle and accessibility handling is incomplete

Reduced motion disables some CSS animation and changes smoothing, but Auto Assist can still produce a long automatic scroll. The experience does not pause on `document.visibilitychange`, and it has no explicit completed/resume semantics.

## Existing dependencies

- Vanilla HTML, CSS, and JavaScript; no build system or package manifest.
- Lenis 1.1.13 from `unpkg.com`.
- Browser Canvas 2D, HTML video/audio, Web Audio, CSS transforms, and native media APIs.
- External web fonts are declared in the document/CSS; no additional animation library is present.

## Recommended minimal implementation

Preserve the current content, assets, canvases, Lenis instance, and single RAF architecture. The smallest safe improvement is:

1. Introduce an explicit Auto Experience state machine: `IDLE`, `STARTING`, `AUTO_PLAYING`, `PAUSED`, and `COMPLETED`.
2. Use one normalized cinematic progress value as the source of truth. Map it to document scroll, fall frame, portal frame, text timelines, control progress, and completion state.
3. Give auto mode a fixed configurable duration near 30 seconds, independent of page pixel height. Convert normalized elapsed time into the correct scroll target each frame through the existing Lenis instance; do not add another scroll engine or interval.
4. Preserve the current position on stop. Resume from the current normalized progress with a recalculated remaining duration. Stop immediately on wheel, touch, navigation keys, or explicit control input.
5. Pause the state machine when the document becomes hidden. For reduced motion, default to manual navigation and offer a non-animated section-step alternative rather than continuous auto-scroll.
6. Replace `Seq.imgs` full retention with a bounded cache: load a small critical set, then maintain a rolling window around the current and near-future frame. Release far-away image references. Load the portal only when approaching its section or when auto mode forecasts it.
7. Keep coarse-to-fine fallback behavior, but explicitly decode only the bounded active window. If supported and proven beneficial, use `ImageBitmap` for active frames and close evicted bitmaps.
8. Make the RAF loop lifecycle-aware and section-aware. Continue to use one loop, but skip render work while hidden and avoid DOM writes when values have not materially changed.
9. Decide whether frames 425-464 are intentionally unused. Either map them into the fall narrative or stop loading them; do not alter or delete the originals.
10. Change the intro to muted, `playsinline` autoplay-first behavior with a clear Play Experience fallback if the browser blocks playback. Do not block entry on loading all frame media.

## Planned files after approval

The likely minimal source changes are:

- `index.html`: Auto Experience semantics/progress and autoplay fallback markup.
- `css/style.css`: restrained control states, responsive positioning, reduced-motion treatment.
- `js/main.js`: state machine, normalized timing, bounded frame cache, lifecycle controls, and measurement instrumentation.
- New documentation requested for implementation, performance, browser tests, and manual tests.

No media file needs to be renamed, compressed, replaced, or deleted.

## Verification plan after approval

- Capture baseline and post-change request counts, transferred bytes, decoded-frame cache size, long tasks, animation frame timing, and memory where Chromium exposes it.
- Run the ten requested browser journeys at 375, 768, 1024, 1440, and 1920 px.
- Verify manual stop, manual scroll, resume, completion, refresh, reduced motion, visibility changes, and touch interruption.
- Report measured results without promising universal 60 FPS.

## Decision required

Approve the minimal implementation above before application source is changed.
