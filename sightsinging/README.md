# Sight Singing Lab PWA — 1.9

An independent, offline-capable browser application inspired by the supplied Sight Reading Lab and Pitch & Drone PWAs. No build step, dependencies, CDN, account, recording or upload.

## Run / install

Extract the contents of the ZIP into a dedicated GitHub Pages directory (or your HTTPS web host). All assets are relative. Visit the served URL and install via the browser's Install app or iOS Safari's Share → Add to Home Screen. The offline shell is cached on first successful load. For local testing, run `python -m http.server 8000` in this folder and open `http://localhost:8000`. Microphone and service worker features require a secure context; opening the HTML directly will not provide full PWA functionality.

## Appearance

The app follows the operating system by default, including live appearance changes. Use the sun/moon button next to the clef button to switch to the opposite appearance. This manual choice is saved locally. To return to automatic appearance, select System (automatic) in Settings → Appearance. Theme changes do not reset practice or audio capture. In dark mode the staff, ordinary notes, clefs, barlines and accidentals use white ink; note-state colours retain their contrast. Versioned script URLs prevent an older cached renderer from mixing with the new HTML.

## Practice

- Default: C major, C3–G3, 12 quarter notes, starting and ending on tonic, stepwise movement preferred, maximum interval a third, no immediate repetitions, no chromatic accidentals. Use Settings for another register or range.
- Play tonic; Start singing; sustain each written pitch within ±35 cents for 0.75 seconds. No rhythm or tempo requirement. Wrong notes and silence reset the hold; optional dropout grace allows brief gaps without crediting their duration.
- Drone defaults to a sine tone one octave below tonic. **Use headphones**; otherwise speaker output can enter the microphone and be recognized as singing. Other reference playback automatically pauses pitch checking and briefly waits for its tail.
- Sing tonic captures one second of stable pitch. It shifts sounding frequencies by the captured interval relative to the written tonic (including a fractional semitone or octave). It intentionally does not respell the notation. It resets the exercise. Use standard pitch in Settings to restore A4 = 440 Hz. Scale degrees are equal-tempered.
- Tonic and semitone guides are transparent horizontal strips behind notation. Optional note names and pitch feedback can be hidden. The current note is shown in red; passed notes turn green, and skipped notes amber. Tonic and semitone guides remain behind the notation, while clef/key-signature spacing is widened so they do not collide with the first notes.
- Settings include major, natural/harmonic minor, Dorian and Mixolydian; written tonic/octave, automatic/bass/treble clef, degree range, melody length, leap limit, chromatic accidental probability, start/end tonic, repeated notes, tolerance, hold, input RMS, confidence, grace, octave equivalence, and helpers. Unusual combinations requiring double accidentals in a key signature are rejected. Sounding range is limited to 55–1500 Hz. Some combinations cannot produce a melody (e.g. odd-length constraints with only two notes); the settings dialog reports this.
- Repeated notes require a pitch release/change before the next hold; no simple continuous note can count twice. Skip note records a skip rather than a correct answer. At completion microphone access is released. Backgrounding also releases mic and stops playback.
- For microphone-free practice, sing the current note, then tap **Play & next** to hear the reference and advance automatically when playback finishes. Self-checked notes are counted separately from microphone-verified notes and retain the normal note colour. **Previous note** returns one step, including after the exercise finishes, and removes that note’s result. Ordinary Play note remains unchanged. Cancelled or interrupted playback does not advance.
- Keyboard: N new melody, R restart, Space start/stop microphone, T tonic, D drone, P current note, Right arrow play & next, Left arrow previous note, S skip. Settings saved locally; generated melodies and results are not persisted. Version 1.1 uses a new local-storage key so the new default third-octave setup is applied cleanly.

## Interval practice (1.6)

- Use the **two-note icon in the header** to switch to a separate, continuous exercise. Returning to Sight singing preserves the existing melody and progress unless shared pitch settings have changed. Switching modes stops active microphone and audio playback.
- Expand **Choose intervals** to select each ascending and descending interval independently, from minor second to octave (tritone spelled as augmented fourth). The default selection is major second, both thirds, perfect fourth and fifth, in both directions. The default one-octave range begins at the written tonic (C3–C4 initially), and can be extended to 19 or 24 semitones. Near the detector limits it shifts to fit the supported range.
- Play first tone, sing the requested second tone, and hold it within the configured tolerance. The detector only checks the answer after reference playback completes; it requires the correct octave in interval mode. A correct answer selects the next random exercise. No immediate repeat is generated if an alternative exists. Tap Play first tone again for the new question.
- Without a microphone, sing the answer and tap **Play & next** to hear it and advance. **Play answer** reveals and plays only the second tone; **Play both** plays the two tones consecutively. Previous interval returns to the preceding question and removes its result. Skip interval / New interval skip the current question; Reset session clears interval results. Self-checked answers remain distinct from microphone-verified answers.
- The second note's staff position is hidden by default. Enable Show target on staff for notation practice. Solfège can be enabled in Settings → Visual and audio assistance for both modes: fixed Do (C = Do) or movable Do (melody tonic / interval reference = Do). Alterations are indicated by sharp/flat suffixes, including in minor scales. Labels are independent of note-name labels; if enabled, solfège also shows the target syllable when the note is hidden.
- Interval selections, range, target display and solfège are saved locally. The melody layout and existing controls are retained apart from the compact mode selector.

## Auto intervals (1.9)

Cycle the header mode icon from Sight singing to Intervals to Auto intervals. Select exactly one directed interval directly on the screen. The four durations (first tone, singing silence, answer tone, rest silence) are independently adjustable from 0.5 to 30 seconds in half-second steps; all default to two seconds. Choose a separate range (default one octave plus a fifth, so octave practice can have different starting notes). The selection, range and durations are saved independently of manual interval practice. Stop before changing them. Press Start once and listen, sing, check and rest; random starting notes follow automatically without interaction. No microphone is used. The existing note labels and solfège remain available. A screen wake lock is requested where supported; backgrounding or leaving the mode still stops playback, as do settings, help and clef changes. Audio-clock scheduling and immediate cancellation are retained.

## Android / Chrome microphone compatibility (1.2)

- Automatic capture selects a compatible audio input profile on Android (echo cancellation and gain control enabled, noise suppression disabled), and uses PCM callbacks through a silent output, as in the original drone tuner. Elsewhere it retains the existing raw analyser path. A deprecated but broadly supported ScriptProcessorNode is deliberately used for this compatibility path, with a connected analyser fallback if unavailable.
- If automatic mode is not suitable for your device, select Raw input (disables processing but retains the Android PCM path), or Raw input (analyser fallback) (disables processing and uses the connected analyser path). Start singing again after applying the setting. Use headphones with the drone even in compatible mode.
- Feedback fields reserve their vertical space. Brief detection dropouts no longer immediately clear the pitch meter, but do not count as correct singing. Duplicate audio-clock ticks or unchanged PCM blocks are not reprocessed; sustained interruptions clear the hold. Microphone status reports Audio waiting when audio stops arriving.
- Tap the clef symbol in the header to switch the same melody between bass and treble and transpose it one octave lower/higher. The scale, custom tuning offset, chromatic alterations and other settings are retained; progress is reset. The tonic and drone follow the new register. Settings persist across this upgrade.

## Files

`index.html` UI; `app.js` notation, audio and training controller; `core.js` pitch detector, scale/generation and hold logic; `clefs.js` embedded vector clef outlines from supplied app; manifest, icons and service worker. For updates increment the cache version in service-worker.js. See THIRD_PARTY_NOTICES.md.

## Limitations

The detector is monophonic and optimized for stable singing/humming, not chords, noisy environments or recordings with accompaniment. Microphone performance depends on voice, hardware and browser. Extremely low/high written pitches may require many ledger lines; use another clef or register. The user confirmed version 1.1 works in iOS Safari. Version 1.2 has not been tested on a physical Android or iOS device.

## Verification

Run `node tests/core.test.js` (Node.js 18+). The included test suite verifies 990 generated melodies, impossible constraints, note spelling, scale signatures, custom tonic transposition, 52 synthetic pure/harmonic signals at 44.1/48 kHz, silence/noise rejection, hold/reset/grace timing, and rolling PCM input buffering. JavaScript syntax checks also passed. Browser-level navigation and microphone smoke testing were blocked by the development environment's managed Chromium policy; installation, offline reload and actual microphone behavior still need on-device verification.

Version 1.6 verification: `node tests/intervals.test.js` checks directed interval generation, spelling, range, tuning and solfège. Existing core, navigation and theme tests pass. Headless Chromium with the application HTML and scripts inlined verified mobile-size tab switching, target display, solfège, navigation and actual Web Audio completion of Play & next. Direct page navigation is blocked by managed browser policy; installed PWA/offline and physical microphone verification remain outstanding.

Version 1.7: compact header toggle replaces the mode tabs; interval selection opens in a dedicated dialog. Interval playback is above pitch feedback on all screen sizes; sight-singing panel order is unchanged.
