/* 내 맛집 지도 — 오프라인 캐시 (앱 셸)
   places.enc.json(2.9MB)은 install 에서 미리 받지 않고 fetch 의 cacheFirst 가 받아 캐시한다 —
   새 버전 설치가 수십 ms 만에 끝나 skipWaiting → controllerchange → 새로고침이 바로 된다. */
const VERSION = 'foodmap-v28-r1'; /* v26·v27 캐시를 받은 폰도 즉시 v28 화면으로 교체되도록 새 캐시 이름 사용 */
const SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icon.svg',
  './icon-192.png',
  './icon-512.png'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    Promise.race([
      caches.open(VERSION).then((c) => c.addAll(SHELL)).catch(() => {}),
      new Promise((r) => setTimeout(r, 5000))   // 느린 회선에서도 설치는 끝나게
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
  /* HTML은 브라우저 HTTP 캐시(깃허브 Pages 10분)를 건너뛰고 새로 받아,
     배포하자마자 새 화면이 뜨게 한다. 실패할 때만 캐시본을 쓴다. */
  return fetch(req, { cache: 'reload' })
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
  /* 다른 출처(네이버 지도 스크립트·타일·폰트 등)는 손대지 않고 네트워크로 그대로 보낸다 */
  if (url.origin !== self.location.origin) return;
  /* 문썬 맛집지도(/my-food-map-/moonsun/)는 자기 서비스워커(moonsun-v*)가 맡도록 루트 SW는 가로채지 않는다 */
  if (url.pathname.indexOf('/moonsun/') !== -1) return;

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
