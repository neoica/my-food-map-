/* 내 맛집 지도 — 오프라인 캐시 (앱 셸 + 암호화된 장소 데이터) */
const VERSION = 'foodmap-v7';
const SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icon.svg',
  './icon-192.png',
  './icon-512.png',
  './places.enc.json',
  // 지도 보기용 로컬 라이브러리 (Leaflet 1.9.4 + Leaflet.markercluster 1.5.3)
  './vendor/leaflet.js',
  './vendor/leaflet.css',
  './vendor/leaflet.markercluster.js',
  './vendor/MarkerCluster.css',
  './vendor/MarkerCluster.Default.css',
  './vendor/images/marker-icon.png',
  './vendor/images/marker-icon-2x.png',
  './vendor/images/marker-shadow.png',
  './vendor/images/layers.png',
  './vendor/images/layers-2x.png'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    Promise.race([
      caches.open(VERSION).then((c) => c.addAll(SHELL)).catch(() => {}),
      new Promise((r) => setTimeout(r, 20000))   // 느린 회선에서도 설치는 끝나게
    ]).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

function networkFirst(req, cacheKey) {
  return fetch(req)
    .then((res) => {
      if (res && res.ok) {
        const copy = res.clone();
        caches.open(VERSION).then((c) => c.put(cacheKey, copy));
      }
      return res;
    })
    .catch(() => caches.match(cacheKey, { ignoreSearch: true }));
}

/* 장소 데이터(2.9MB)는 캐시부터 보여 주고 뒤에서 새 파일로 갱신한다.
   느린 회선에서 매번 3MB를 기다리느라 잠금 화면이 멈춰 보이던 문제 방지. */
function cacheFirst(req, cacheKey) {
  return caches.match(cacheKey, { ignoreSearch: true }).then((hit) => {
    const net = fetch(req)
      .then((res) => {
        if (res && res.ok) {
          const copy = res.clone();
          caches.open(VERSION).then((c) => c.put(cacheKey, copy));
        }
        return res;
      })
      .catch(() => null);
    return hit || net;
  });
}

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  if (req.mode === 'navigate') {
    e.respondWith(networkFirst(req, './index.html'));
    return;
  }
  if (url.pathname.endsWith('/places.enc.json') || url.pathname.endsWith('places.enc.json')) {
    e.respondWith(cacheFirst(req, './places.enc.json'));
    return;
  }
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then((hit) => {
      const net = fetch(req).then((res) => {
        if (res && res.ok) {
          const copy = res.clone();
          caches.open(VERSION).then((c) => c.put(req, copy));
        }
        return res;
      }).catch(() => hit);
      return hit || net;
    })
  );
});
