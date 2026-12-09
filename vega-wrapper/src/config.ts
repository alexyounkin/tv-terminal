// Put your own HTTPS page here. The app shows it fullscreen and nothing else.
export const PAGE_URL = 'https://your-terminal.example.com/tv';

// When the page fails to load, try again this often.
export const RETRY_MS = 30_000;

// Reload the page this often, so a long-running TV picks up new deploys and frees memory.
export const RELOAD_EVERY_MS = 6 * 60 * 60 * 1000;
