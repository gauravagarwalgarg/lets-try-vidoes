# Dual-Aspect Readcheck & Broadcast Audio QA Reference

## 1. Automated Layout & Readability QA (Both `16:9` and `9:16`)

Sample **6–8 evenly spaced beats** across the timeline (never just 1 frame) and enforce:
- **Viewport Safe Margins**: Text bounding boxes must stay `>= 14px` inside frame edges on `1920x1080` AND inside Shorts UI safe zones on `1080x1920` (top `140px`, bottom `380px`, right `140px` kept clear).
- **Text-on-Text Collision Guard**: Any two visible text elements (`alpha >= 0.55`) overlapping by `> 32%` of the smaller box area must fail QA and be reflowed.
- **Text-on-3D Obstacle Guard**: Project 3D hero bounding boxes to screen space; flag text overlapping key 3D geometry by `> 25%`.
- **Motion Variance Guard**: Compare consecutive sampled frames so frozen slideshows or blank black renders are caught automatically before final MP4 encoding.

## 2. Audio Mixing & Loudness Standard

- **Voice First**: Keep background music subtle under narration (`gain <= 0.25` idle, sidechain-ducked `-9 dB` whenever speech RMS exceeds `0.015` with ~220ms smooth release).
- **Frame-Accurate Foley**: Trigger subtle whooshes, clicks, and chimes at exact `scene-spec.json` event timestamps (`t`).
- **YouTube Broadcast Mastering (`-14 LUFS`)**:
  ```bash
  ffmpeg -y -i raw_mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -ac 2 master.wav
  ```
