# Auto Experience Manual Test Guide

1. Run `python server.py` from the repository root.
2. Open `http://localhost:8000` in Chrome.
3. Enter without sound and confirm the intro plays.
4. Select **Auto Experience**. Confirm the button changes to **Stop experience** and progress rises steadily.
5. Stop halfway. Confirm the page remains at exactly the same visual frame.
6. Scroll manually in both directions. Confirm the Spider-Man film and type remain aligned with the current position.
7. Select **Resume experience** and confirm it continues from that point.
8. Switch to another browser tab while playing. Return and confirm the state is paused with **Paused while away**.
9. Resume and allow the experience to reach Contact. Confirm the control reads **Replay experience**.
10. Enable the operating system/browser reduced-motion preference and reload. Confirm the control says **Manual experience** and cannot start continuous auto-scroll.
11. Repeat at 375, 768, 1024, 1440, and 1920 px widths. Watch for overflow, clipped controls, stale frames, and large frame jumps.
12. On a physical mid-range phone, test touch interruption and record a Chrome Performance trace. Check for long tasks, repeated image decode spikes, and memory growth.

Do not evaluate smoothness from a cached desktop run alone. Test once with a cold cache and once with a warm cache.
