/**
 * Service Worker - ОТКЛЮЧЕН
 * Этот файл пустой для отключения кэширования
 */

// Отменяем все Service Worker
self.addEventListener('install', (event) => {
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    // Удаляем все кэши
    event.waitUntil(
        caches.keys().then(cacheNames => {
            return Promise.all(
                cacheNames.map(cacheName => caches.delete(cacheName))
            );
        }).then(() => self.clients.claim())
    );
});

// Пропускаем все запросы без кэширования
self.addEventListener('fetch', (event) => {
    event.respondWith(fetch(event.request));
});

console.log('🚫 Service Worker отключен');
