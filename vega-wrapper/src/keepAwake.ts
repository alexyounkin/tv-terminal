// Vega OS has no "keep screen on" API. A playing audio session keeps the
// screensaver away, so this loops a silent clip while the app is in front.
import {useEffect} from 'react';
import {AppState} from 'react-native';
import {AudioPlayer} from '@amazon-devices/react-native-w3cmedia';

const CLIP = '/pkg/assets/silence.mp3';

export function useKeepAwake(): void {
  useEffect(() => {
    let player: AudioPlayer | undefined;
    let stopped = false;

    const follow = (state: string) => {
      if (!player) return;
      if (state === 'active') player.play().catch(() => undefined);
      else player.pause();
    };

    // Start a few seconds after launch, once the WebView is up.
    const timer = setTimeout(async () => {
      const p = new AudioPlayer();
      try {
        await p.initialize();
      } catch (e) {
        console.warn('keep-awake: audio init failed', e);
        return;
      }
      if (stopped) {
        await p.deinitialize();
        return;
      }
      p.loop = true;
      p.src = CLIP;
      player = p;
      follow(AppState.currentState);
    }, 5000);

    const sub = AppState.addEventListener('change', follow);
    return () => {
      stopped = true;
      clearTimeout(timer);
      sub.remove();
      player?.pause();
      player?.deinitialize().catch(() => undefined);
    };
  }, []);
}
