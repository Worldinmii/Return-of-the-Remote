// Lets phones install the page as an app. It caches nothing: every answer
// comes fresh from the Sprite, so you never see an old location.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
