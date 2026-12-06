// Service Worker for sirleegameprediction PWA
// Version: 1.2.0
const CACHE_NAME = 'sirlee-prediction-v1.3.0';

// Assets to cache immediately on service worker installation
const PRECACHE_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './css/custom.css',
  './js/app.js',
  './js/data.js',
  './js/api.js',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png',
  './icons/favicon-32x32.png',
  './icons/og-image.jpg'
];

// Install event: Pre-cache static assets
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => {
        console.log('[ServiceWorker] Pre-caching offline assets');
        return cache.addAll(PRECACHE_ASSETS);
      })
      .then(() => self.skipWaiting())
      .catch((error) => {
        console.warn('[ServiceWorker] Pre-cache failed, continuing anyway:', error);
      })
  );
});

// Activate event: Clean up old cache versions
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_NAME) {
            console.log('[ServiceWorker] Removing old cache version:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    }).then(() => self.clients.claim())
  );
});

// Fetch event: Strategy
// 1. Static local assets: Cache first, fallback to network
// 2. Data / API / External: Network first, fallback to cache
self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  if (!url.protocol.startsWith('http')) return;

  const hasCredentials = event.request.headers.has('authorization') ||
    event.request.headers.has('cookie');
  const isApiPath = url.pathname === '/api' || url.pathname.startsWith('/api/');
  const isNoStore = event.request.cache === 'no-store' ||
    event.request.headers.get('cache-control')?.includes('no-store');

  // Never cache API, authenticated or explicitly private/no-store requests.
  if (isApiPath || hasCredentials || isNoStore) {
    event.respondWith(fetch(event.request));
    return;
  }

  if (url.origin === self.location.origin) {
    event.respondWith(
      caches.match(event.request).then((cachedResponse) => {
        const networkRequest = fetch(event.request).then((response) => {
          if (response && response.status === 200 && response.type === 'basic') {
            const destination = event.request.destination;
            const isStaticAsset = ['style', 'script', 'image', 'font'].includes(destination);
            const isAppShell = event.request.mode === 'navigate' ||
              url.pathname.endsWith('.html') || url.pathname === '/';
            if (isStaticAsset || isAppShell) {
              caches.open(CACHE_NAME).then((cache) => cache.put(event.request, response.clone()));
            }
          }
          return response;
        });
        if (cachedResponse) {
          event.waitUntil(networkRequest.catch(() => undefined));
          return cachedResponse;
        }
        return networkRequest.catch(() => {
          if (event.request.mode === 'navigate' ||
              event.request.headers.get('accept')?.includes('text/html')) {
            return caches.match('./index.html');
          }
          return Response.error();
        });
      })
    );
    return;
  }

  // Third-party API/data responses are network-only; only static CDN assets may be cached.
  if (!['style', 'script', 'image', 'font'].includes(event.request.destination)) return;
  event.respondWith(
    caches.match(event.request).then((cachedResponse) => {
      const networkRequest = fetch(event.request).then((response) => {
        if (response && response.status === 200) {
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, response.clone()));
        }
        return response;
      });
      if (cachedResponse) {
        event.waitUntil(networkRequest.catch(() => undefined));
        return cachedResponse;
      }
      return networkRequest;
    })
  );
});
