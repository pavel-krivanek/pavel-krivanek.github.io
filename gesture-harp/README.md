# Gesture Harp 1.2.2

An independent mobile web instrument inspired by Arciem LLC's original Harp. It is not a port or an official release of the original app. No proprietary code, graphics or sound recordings from Harp are used.

## Run / install

- For a quick desktop trial, open `index.html` directly in a modern browser. All synthesis samples, styles and scripts are embedded; choose Sound to activate audio if necessary.
- To install as a PWA, publish the folder contents together to any static HTTPS web server, then open its `index.html` in Safari on iOS or Chrome on Android and use Add to Home Screen / Install app. Wait for the first page load before disconnecting. No build or external CDN is needed.
- For a local desktop test, from this folder run `python -m http.server 8080` and open `http://localhost:8080/`. Access from a phone via a plain HTTP LAN IP does not normally enable service workers; use HTTPS for PWA installation on a phone.
- For low latency, use built-in or wired speakers/headphones. Browser audio activation and device audio latency vary. The Sound button is a reliable explicit activation gesture.

## Playing

The 12 circular pads follow a circle-of-fifths arrangement. Touch a root to select its major chord. Drag into the visible outer ring without lifting to change quality. The overlay's inner circle exactly matches the touched root pad's position and diameter, and all gesture distances are measured from that pad's center. Move beyond the outer edge (with a 2 px hysteresis) to arm the alternate gesture without changing the displayed layer. Primary chords remain selectable by direction outside the wheel; releasing there retains the primary chord in Latch mode. Only returning to the outer ring reveals and selects an alternate; there is no need to return to the center. A direct jump to the center without an observed annular re-entry cancels the armed primary excursion. The alternate layer remains active until release, and you can move around the ring to select other alternate chords. A new root touch starts a primary gesture. Each root has sufficient surrounding room to display the full wheel plus a responsive 10–22 CSS pixel excursion margin within the harmonic-control panel. The string bed occupies approximately 28% of the playing surface in portrait and 30% in landscape. The direct Quality menu is an accessible alternative. In Latch mode the selected chord remains after release; in momentary mode releasing the last root finger restores the prior selection. Use the other hand to pluck or sweep across the strings. All notes belong to the selected harmony; previous notes can decay naturally or non-chord notes can be damped on chord changes (Settings). Damp stops all active notes, though the reverb tail may remain briefly.

### Classic radial (default)

Seven equally spaced sectors clockwise from the top. The seven primary positions are based on the historical screenshot; the alternate return mapping is an original implementation, not a historically verified reconstruction.

| Angle from up, clockwise | Outward | Return |
|---:|---|---|
| 0° | Major | sus4 |
| 51° | 7 | 9 |
| 103° | maj7 | add9 |
| 154° | aug | 6 |
| 206° | dim | dim7 |
| 257° | m7 | m7♭5 |
| 309° | minor | sus2 |

### Cardinal / diagonal alternative

| Direction | Outward | Return |
|---|---|---|
| ↑ | minor | sus2 |
| ↗ | maj7 | add9 |
| → | sus4 | major |
| ↘ | aug | 6 |
| ↓ | 7 | 9 |
| ↙ | m7 | m7♭5 |
| ← | dim | dim7 |
| ↖ | 6 | add9 |

Both layouts support the same 14 chord qualities on all 12 roots, totaling 168 chords. Swipe and return thresholds are derived from the actual visible circle radii. The live wheel and chord name indicate current selection.

### Instruments

Guitar is the default instrument for new installations and reset settings. Existing saved instrument preferences are retained. Harp, piano, steel strings and celesta use two to four octaves of repeating chord tones. Guitar has five playable string slots. By default, Physical guitar shapes uses standard six-string guitar tuning (E2 A2 D3 G3 B3 E4), with common open chord shapes where possible and compact generated fretboard shapes elsewhere. One string is omitted (unused or redundant where applicable) to keep five slots. Physical string identities and fret numbers appear beneath pitch labels; they can vary with chord. × denotes a muted string; crossing it is always silent, with no percussion or click. Automatic strums preserve the timing of the muted slot. The obsolete muted-string sound setting is ignored, including on upgrades. The table covers all 168 chord identities, with root bass and full chord-tone coverage. Some extended shapes are algorithmically selected rather than independently verified fingerings. The octave control transposes these shapes virtually. Disable Physical guitar shapes to restore five pitched virtual strings using the open/close voicing setting. All sounds are original procedurally generated multisamples (modal/additive string and struck-bar synthesis), not recordings of acoustic instruments. A Web Audio synthesis fallback plays while sample decoding completes. The app includes polyphonic playback, velocity-dependent attack and brightness, stereo placement, adjustable convolution reverb and a dynamics compressor.

Portrait automatically uses horizontal strings with vertical sweeps, matching the historical strum strip; landscape defaults to vertical strings. Override the orientation in Settings; mirror the layout for left-handed strumming. Other settings include note labels, enharmonic preference, octave, range, system/dark/light appearance, and natural decay/chord-change damping. The large bottom Strum button starts on touch-down and plays bass-to-treble at one of five speed settings beside Volume; manual sweeps remain under direct finger control. Preferences are stored locally. No microphone or network account is needed.

## Files

- `index.html`: entire playable instrument, including embedded original sample bank.
- `manifest.webmanifest`, `sw.js`, `icon-*.png`: install and offline assets.
- `generate_guitar_shapes.py`: reproducible standard-tuning five-slot chord shape generator.
- `generate_samples.py`: reproducible sample generation (Python, NumPy, SciPy, ffmpeg with libmp3lame).
- `test_browser.py`: automated Chromium verification (Python Playwright + Chromium; adjust executable path if needed). Run `python test_browser.py` for hosted checks, or `python test_browser.py --embedded` to test with injected HTML without HTTP navigation.

## Verification

Passed in headless Chromium with a mobile viewport: 2,520 previous virtual voicing configurations plus 504 physical guitar voicings (168 chord identities × 3 octave settings); primary selection outside the wheel, alternate only upon annular re-entry, silent muted slots in manual and automatic strumming, five speed settings and strum scheduling/cancellation; actual pointer and simulated two-finger touch gestures; concentric off-center touches, outer-edge exit and annular re-entry; cardinal swipe; latch/momentary behavior; fast sweep across multiple strings; sample decoding; damping; nine portrait/landscape viewport sizes and mirrored layout, circular pads and full wheel/excursion margins; no page JavaScript errors. The test environment prohibits HTTP and file navigation, so service-worker registration, offline reload, real-device installation, physical touch latency and iOS Safari audio behavior are not verified. The service worker and manifest are included for testing on a hosted copy.

## Research references

- Wolf McNally, Arciem LLC project listing: https://arciem.com/wolf/projects.php — identifies Harp as a multitouch instrument from 2008, with 168 chords.
- Archived app listing: https://harp.appstor.io/ — confirms 12 keys, 14 qualities, four-octave strumming, iPad support in version 1.1.
- Scott LaVine, NYSSMA 2012 conference slides, PDF page 57: https://www.nyssma.org/wp-content/uploads/2025/02/appslideshow_wc_2012.pdf#page=57 — historical App Store screenshot showing the circle of fifths, radial chord selector and vertical strumming strip.
- Pointer event implementation: https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events
- Web Audio activation: https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API/Best_practices
- Secure contexts / service workers: https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API

The supplied STCorp HARP link concerns satellite data, while the supplied Android listing is the unrelated Harp Real app. Neither is used as evidence about the original iOS instrument. Exact swipe-return behavior, native synthesis implementation and reason for disappearance could not be independently verified.
