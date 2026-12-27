# Athena Eww project guide

## Module integration

- `.config/eww/eww.yuck` includes `bar/bar.yuck`, which loads
  `bar/src/audio.yuck`. Its `deflisten` consumes JSON from the executable
  `bar/scripts/audio_mic.sh` to render the speaker and microphone icons.
  WirePlumber owns the default devices and mute state read by `wpctl`.
  The PipeWire PulseAudio server supplies device and default-change events
  through `pactl subscribe`. Volume queries also emit client events, so the
  listener must ignore them to avoid repeatedly querying itself.

## Visual integration

- Follow the bar layout in `.config/eww/bar/bar.yuck` and the imports in
  `.config/eww/eww.scss`. The audio widget uses `bar/styles/audio.scss`
  and the shared theme tokens in `theme/tokens.scss`. Keep both mute states
  identifiable by their icons as well as color.

## Debugging and verification

- Follow `README.md` for desktop prerequisites and installation, then
  use `eww reload` in the desktop session to activate widget edits.
- From the repository root, run `python -m unittest discover -s tests -v`
  and `bash -n .config/eww/bar/scripts/audio_mic.sh` for audio changes.
  Tests use Python's standard library, Bash, and GNU grep with simulated
  audio commands, so they can run without a desktop session.
- For high idle WirePlumber CPU, run `.config/eww/bar/scripts/audio_mic.sh`
  in the desktop session and issue a single `wpctl get-volume @DEFAULT_AUDIO_SINK@`
  from another terminal. The listener should print its initial state and
  wait for a device or default change. Verify the running widget with
  `eww get volume_mic_state`. See the
  [Eww configuration docs](https://elkowar.github.io/eww/configuration.html)
  and the [`pactl` manual](https://man.archlinux.org/man/pactl.1.en#subscribe).
