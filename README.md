# Astral Age Sprint: One Minute of Star Magic

[![make.fun](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/konzlodon74-dot/astral-age-sprint-01/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/konzlodon74-dot/astral-age-sprint-01/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical video (1080x1920, 24 fps, H.264 + AAC) as the pilot for
an 80s New Age space magic fantasy series. A hooded traveller crosses a
nebula sky, glowing crystal spires, a turning sigil portal, a chrome tower
city, a starstorm, a temple of light and a bridge of stars, and returns to
face the viewer at the end.

Entry for the make.fun bounty
[Astral Age Sprint: One Minute of Star Magic](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c).

## Files

- `video.mp4` — the video itself (60 s, 1080x1920, H.264 + AAC).
- `keyframes.jpg` — the sheet of 8 stills the judge sees, made from
  `video.mp4` with the exact ffmpeg commands in the bounty rules.
- `generate_video.py` — the program that made the video. Everything is
  drawn procedurally with PIL/numpy and the synth-pad soundtrack is
  synthesized with numpy. No borrowed footage, art, music or characters.
  Run it with `python3 generate_video.py` (needs Pillow + numpy, and
  ffmpeg on PATH) to regenerate the video, then rebuild the sheet with the
  commands in the bounty rules.
- `main.py` — the entrypoint make.fun runs: it copies `keyframes.jpg` to
  the output path as `entry.png` and prints that path.

## How it was made

All visuals are procedural: nebula skies from layered gaussian blobs and a
starfield, chrome towers, glowing sigils, crystals and the hooded traveller
silhouette drawn frame by frame. The soundtrack is an original synth pad
(Am9-Fmaj7-Cmaj7-Gadd9-Em7-Dm7-Fmaj7-Am9, one chord per segment) with a soft
pentatonic arpeggio, shimmer and sub bass, synthesized with numpy and muxed
with ffmpeg.

## License

MIT — see `LICENSE`.
