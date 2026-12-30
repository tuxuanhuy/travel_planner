const CACHE_NAME = 'world-route-planner-offline-v3';
const APP_FILES = [
  './',
  './index.html',
  './main.html',
  './data/README.md',
  './data/metadata.json',
  './vendor/leaflet/leaflet.css',
  './vendor/leaflet/leaflet.js',
  './vendor/leaflet/LICENSE',
  './vendor/leaflet/images/layers.png',
  './vendor/leaflet/images/layers-2x.png',
  './vendor/leaflet/images/marker-icon.png',
  './vendor/leaflet/images/marker-icon-2x.png',
  './vendor/leaflet/images/marker-shadow.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(APP_FILES))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(names => Promise.all(
        names.filter(name => name !== CACHE_NAME).map(name => caches.delete(name))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== self.location.origin) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    const cached = await cache.match(request);
    if (request.mode === 'navigate') {
      try {
        const response = await fetch(request);
        if (response.ok) await cache.put(request, response.clone());
        return response;
      } catch (error) {
        if (cached) return cached;
        const appFallback = await cache.match(new URL('./main.html', self.registration.scope));
        if (appFallback) return appFallback;
        throw error;
      }
    }
    if (cached) return cached;

    const response = await fetch(request);
    if (response.ok) {
      event.waitUntil(
        cache.put(request, response.clone()).catch(error => {
          console.error('Failed to cache offline resource:', request.url, error);
        })
      );
    }
    return response;
  })());
});
