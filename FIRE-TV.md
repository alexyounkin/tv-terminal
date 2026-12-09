# Putting it on a Fire TV

Three ways, from least to most work. Try Silk first. Move to the native Vega app when you want the screen to stay on all day without touching the remote.

Check which OS your device runs: Settings > My Fire TV > About. Newer sticks (for example the Fire TV Stick 4K Select) run **Vega OS**. Most older Fire TV devices run **Fire OS** (Android-based).

## Option 1: Silk browser (no code)

1. Install Silk Browser from the Appstore if it is not on the device.
2. Open your page URL. Use a short URL; typing with the remote is slow. Save it as a bookmark.
3. Use Silk's menu to go full screen (the option is in the browser menu; its name and place change between versions).
4. Screensaver and sleep: Silk does not keep the screen awake. On Vega OS the screensaver starts after about 5 minutes and low power mode after about 15, and apps cannot override this. You can lengthen the delays in **Settings > Display & Sounds > Ambient Experience > Ambient Preferences > Advanced Settings** (Fire OS: **Settings > Display & Sounds > Screensaver**). Menu names move between OS versions; search the settings for "screensaver" or "ambient".
5. Left/Right on the remote reach the page as arrow keys in most Silk versions, so view switching works.

Limits: the screensaver may still win, Silk can drop the page after long idle periods, and a sign-in cookie may not survive a restart.

## Option 2: Native Vega OS app (recommended for always-on)

A small React Native app that shows one page fullscreen in a WebView. The template is in [vega-wrapper/](vega-wrapper/). It does four things:

- Fullscreen WebView with JavaScript, DOM storage, and cookies on, and system key events passed to the page (`allowSystemKeyEvents`).
- **Keep-awake**: Vega OS has no keep-screen-on API; the screensaver is held off only while media plays. The template loops a silent audio clip while the app is in front (`src/keepAwake.ts`, `assets/silence.mp3`).
- A "Reconnecting…" screen when the main page fails, with a retry every 30 s. Only a main-page failure counts; a failed image or script must not blank the screen.
- A reload when the network comes back, and a full reload every 6 hours.

### Developer mode

1. Create an Amazon Developer account.
2. Install the Vega SDK and the `vega` CLI on your computer (see Amazon's "Install the Vega SDK" docs). Run `vega update` for the latest version.
3. Put the Fire TV on the same network as your computer.
4. Follow Amazon's "Enable Developer Mode" doc: you get a code from **Settings > My Fire TV > About** on the device, approve it in a browser with your developer account, and finish in the terminal. The device reboots.
5. Developer mode stays on until you turn it off or reset the device. Sideloaded apps do not expire. Amazon limits how many devices one developer account can enable; check the current number in the docs.

### Build and install

```bash
cd vega-wrapper
npm install
# set PAGE_URL in src/config.ts, and your own ids in manifest.toml and app.json
npm run build:release
vega device list
vega device install-app --help   # check the flags for your CLI version, then install the built package
```

Exact command names and flags change between Vega CLI versions. Use `vega --help` and Amazon's Vega docs as the source of truth.

### Updating without losing storage

- **Raise `build-number` in `manifest.toml` and use `install-app` for every update.** That upgrades the app in place and keeps its cookies and local storage, so a paired TV stays signed in.
- Re-running the app from the dev tooling (`run-app`) with the same build-number can reinstall it clean and wipe its storage. Then you must pair the TV again.

### D-pad keys

The remote's Left and Right reach the page as `keydown` with `key` `ArrowLeft`/`ArrowRight` and `keyCode` 37/39. Some builds set only `keyCode`, so check both:

```js
document.addEventListener("keydown", (e) => {
  if (e.key === "ArrowRight" || e.keyCode === 39) next();
  if (e.key === "ArrowLeft" || e.keyCode === 37) prev();
});
```

Back and Home are handled by the system. Do not try to capture them.

### Private distribution

For your own devices, developer mode is enough. To give the app to a few other people without a public listing, look at the Appstore's Live App Testing.

## Option 3: Older Fire OS (Android)

Fire OS is Android, so the usual Android route works:

- Build a minimal Android app with one fullscreen `WebView` (JavaScript and DOM storage on, cookies persisted), and set `FLAG_KEEP_SCREEN_ON` on the window to hold off the screensaver.
- Declare it as a TV app (leanback launcher intent and a banner) so it shows on the home screen.
- Turn on **Settings > My Fire TV > Developer Options > ADB debugging** (and "Apps from unknown sources" or the per-app install permission), then `adb connect <tv-ip>:5555` and `adb install app.apk`.
- D-pad keys reach the page as arrow keys, as above.

## TV pairing pattern (private pages)

The backend implements this as `AUTH_MODE=pair` (and a simpler `AUTH_MODE=token`); see [backend/README.md](backend/README.md). Its device cookie is signed instead of stored, so it survives restarts and scale-to-zero.

A TV remote is a bad keyboard, so do not type a password on the TV. Pair it from your phone instead:

```mermaid
sequenceDiagram
    participant TV as TV page
    participant S as Your server
    participant P as Phone (signed in)
    TV->>S: Request a pairing code
    S-->>TV: Short code (e.g. 6 letters), expires in 10 min
    TV->>TV: Show code and a short URL
    P->>S: Open the URL, sign in, enter the code, approve
    TV->>S: Poll: is my code approved? (every 2–3 s)
    S-->>TV: Approved: set a long-lived device cookie
    TV->>S: Normal requests with the cookie
```

Rules:

- The code is short, random, single-use, and expires in a few minutes. Rate-limit code entry.
- The cookie is `HttpOnly`, `Secure`, `SameSite=Lax`, scoped to the TV path and its data endpoints only, and long-lived (for example 1 year). It grants read-only access to the screen's data, nothing else.
- Store a hash of the device token on the server, with a name ("living room") so you can list devices and revoke one.
- The native Vega app keeps cookies across updates when you install with a higher build-number (see above), so you pair once.
