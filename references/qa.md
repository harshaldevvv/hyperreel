# Check the contact sheet before the full render

- [ ] Every word readable on a phone screen; contrast is high
- [ ] Nothing cut off at the edges; 9:16 keeps text out of the top 12% and bottom 20% (app UI covers them)
- [ ] The product is sharp, lit, and not hidden behind text
- [ ] No two neighbouring scenes look the same
- [ ] Device screens show the user's real UI
- [ ] Every claim is true
- [ ] CTA is clear and on screen long enough to read twice

After the render: `ffprobe` shows the expected duration and an audio stream; `ffmpeg -i out.mp4 -af volumedetect -f null -` shows mean volume between -25 and -12 dB.
