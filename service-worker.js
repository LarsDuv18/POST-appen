const CACHE_NAME = "post-pwa-v1";
const APP_PATH = "/POST-appen/";

const FILES_TO_CACHE = [
  APP_PATH,
  APP_PATH + "manifest.webmanifest",
  APP_PATH + "icons/post-192.png",
  APP_PATH + "icons/post-512.png"
];

// Installera service worker
self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(FILES_TO_CACHE))
      .then(() => self.skipWaiting())
  );
});

// Aktivera service worker
self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys
          .filter(key =>
            key.startsWith("post-pwa-") &&
            key !== CACHE_NAME
          )
          .map(key => caches.delete(key))
      )
    ).then(() => self.clients.claim())
  );
});

// Hantera navigering
self.addEventListener("fetch", event => {
  const request = event.request;

  if (
    request.method !== "GET" ||
    new URL(request.url).origin !== self.location.origin
  ) {
    return;
