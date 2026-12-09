# Vega WebView wrapper (template)

Minimal Vega OS app that shows one web page fullscreen and keeps the screen awake. See [../FIRE-TV.md](../FIRE-TV.md) for developer mode, install, and update steps.

Before you build:

1. Set `PAGE_URL` in `src/config.ts` to your own HTTPS page.
2. Replace `com.example.marketterminal` in `manifest.toml` and `app.json` with your own reverse-DNS id, and set your title.
3. Replace `assets/image/app_icon.png` with your own icon (check Amazon's current icon size rules).
4. Check the dependency versions in `package.json` against the current Vega SDK sample apps; they move with each SDK release.

`assets/silence.mp3` is 10 seconds of generated silence (`ffmpeg -f lavfi -i anullsrc=r=22050:cl=mono -t 10 -b:a 32k silence.mp3`).

This template has not been built against every SDK version. Treat it as a starting point, and compare it with Amazon's own WebView sample when the SDK changes.
