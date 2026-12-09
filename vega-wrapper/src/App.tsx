// Fullscreen WebView wrapper: one page, kept awake, with a retry screen when offline.
import * as React from 'react';
import {useEffect, useRef, useState} from 'react';
import {StyleSheet, Text, View} from 'react-native';
import {WebView} from '@amazon-devices/webview';
import {PAGE_URL, RELOAD_EVERY_MS, RETRY_MS} from './config';
import {useKeepAwake} from './keepAwake';

// Reload by itself when the network comes back.
const ON_ONLINE = "window.addEventListener('online', () => location.reload()); true;";

export const App = () => {
  useKeepAwake();
  const [generation, setGeneration] = useState(0);
  const [offline, setOffline] = useState(false);
  const web = useRef<any>(null);

  // While the error screen is up, try again every RETRY_MS.
  useEffect(() => {
    if (!offline) return;
    const id = setInterval(() => setGeneration((g) => g + 1), RETRY_MS);
    return () => clearInterval(id);
  }, [offline]);

  // Periodic full reload.
  useEffect(() => {
    const id = setInterval(
      () => web.current?.injectJavaScript('location.reload(); true;'),
      RELOAD_EVERY_MS,
    );
    return () => clearInterval(id);
  }, []);

  return (
    <View style={styles.root}>
      <WebView
        key={generation}
        ref={web}
        style={styles.root}
        source={{uri: PAGE_URL}}
        javaScriptEnabled
        domStorageEnabled
        thirdPartyCookiesEnabled
        allowSystemKeyEvents
        hasTVPreferredFocus
        injectedJavaScriptBeforeContentLoaded={ON_ONLINE}
        onLoad={() => setOffline(false)}
        onError={(e: any) => {
          // Only a failed main page counts. A broken image or script must not blank the screen.
          const failed = String(e?.nativeEvent?.url ?? '');
          if (!failed || failed.split('#')[0] === PAGE_URL.split('#')[0]) setOffline(true);
        }}
        onHttpError={(e: any) => {
          if (e?.nativeEvent?.isMainFrame && e.nativeEvent.statusCode >= 500) setOffline(true);
        }}
      />
      {offline && (
        <View style={styles.cover}>
          <Text style={styles.text}>Reconnecting…</Text>
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  root: {flex: 1, backgroundColor: '#000'},
  cover: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: '#000',
    alignItems: 'center',
    justifyContent: 'center',
  },
  text: {color: '#ff9f1c', fontSize: 40},
});
