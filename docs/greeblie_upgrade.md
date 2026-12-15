# Cosmetic console upgrade

Owner request: 15 December 2026, 11:48 GMT.

All themes: add era-appropriate decorative switches and buttons with visible movement or illumination, intermittent asynchronous lamps, occasional gauge needle wobble and decorative counter changes (especially Fifth Doctor). Preserve existing functional controls. Fifteenth Doctor jukebox: original Radiophonic-inspired electronic bass, sweeping lead and echoes; preserve start/stop, no external recording.

Use lightweight transforms and opacity, bounded timers, reduced-motion support, keyboard-accessible switches, no rapid flashing, suspend hidden themes and stop audio on theme exit. No graph redraws from decorations.

Acceptance: inspect every theme; verify cosmetic clicks do not change application state, counters and needles animate intermittently, hidden themes suspend, jukebox stops cleanly, and graph playback performance remains comparable. Add regression tests under tests/.

This branch is based on PR 55 to preserve interface changes. Retarget/rebase after that PR is integrated. Implementation and tests pending; no merge without owner approval.
