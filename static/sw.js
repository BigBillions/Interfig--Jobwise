self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.mode === 'navigate')
    e.respondWith(fetch(e.request).catch(() => new Response('<h1>You are offline</h1><p>Reconnect to use Jobwise.</p>', {headers: {'Content-Type': 'text/html'}})));
});
