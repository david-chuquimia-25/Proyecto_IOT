const CACHE_NAME = 'iot-dashboard-v1';
const STATIC_ASSETS = [
    '/static/css/iot-dashboard.css',
    '/static/js/charts.js',
    '/static/js/iot-dashboard.js',
    'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css',
    'https://cdn.jsdelivr.net/npm/chart.js'
];

// Solo cachear assets estáticos básicos
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            return cache.addAll(STATIC_ASSETS);
        })
    );
});

// Limpiar caches antiguos
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames.map((cacheName) => {
                    if (cacheName !== CACHE_NAME) {
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
});

// No cachear datos dinámicos, solo servir desde cache si está disponible
// Para datos de API, siempre ir a la red
self.addEventListener('fetch', (event) => {
    const url = new URL(event.request.url);

    // No cachear APIs ni datos de Supabase
    if (url.pathname.startsWith('/api/') || 
        url.hostname.includes('supabase')) {
        event.respondWith(fetch(event.request));
        return;
    }

    // Para assets estáticos, intentar cache primero
    event.respondWith(
        caches.match(event.request).then((response) => {
            if (response) {
                return response;
            }
            return fetch(event.request);
        })
    );
});
