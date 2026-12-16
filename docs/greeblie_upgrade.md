# Cosmetic console upgrade

Owner request: 15 December 2026, 11:48 GMT.

All themes: add era-appropriate decorative switches and buttons with visible movement or illumination, intermittent asynchronous lamps, occasional gauge needle wobble and decorative counter changes (especially Fifth Doctor). Preserve existing functional controls. Fifteenth Doctor jukebox: original Radiophonic-inspired electronic bass, sweeping lead and echoes; preserve start/stop, no external recording.

Use lightweight transforms and opacity, bounded timers, reduced-motion support, keyboard-accessible greeblie-bank switches, no rapid flashing, suspend hidden themes and stop audio on theme exit. Existing pointer-only decorative keys keep their click effects outside sequential tab navigation. No graph redraws from decorations.

Acceptance: inspect every theme; verify cosmetic clicks do not change application state, counters and needles animate intermittently, hidden themes suspend, jukebox stops cleanly, and graph playback performance remains comparable. Add regression tests under tests/.

## Review follow-up (15 December 2026)

- Theme stepper arrows are functional controls, not decorative keys.
- Dropdowns retain concise title/year for unique entries; repeated entries show location, Doctor and stable scene position within the repeated title/year group. The actual option value remains the beat ID.
- Only explicitly marked two-digit LED counters animate. Live time/space gauges remain untouched.
- The jukebox uses a sawtooth bass pulse with a sweeping low-pass filter, a pitch-swept sine lead, and a single quiet delayed lead repeat. Theme exit immediately disconnects only the jukebox output, without stopping shared graph audio. Existing stop-on-tab-hide policy is retained.
- Focused regression scripts: `node tests/test_console_review_node.js` (actual data and isolated DOM/Web Audio mocks) and `python3 tests/test_console_review.py` (Playwright).
- The node test passes on the First Doctor dataset. Full browser visual, contrast, touch, real audio/CPU and multi-width layout testing still require working Chromium.

PR 55 has been integrated. PR 57 is intended for main; PR 60 remains stacked on PR 57. No merge without owner approval.
