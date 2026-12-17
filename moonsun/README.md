# 🍚 문썬 맛집지도

여의도 직장인 **문썬의 밥상**(`sielle83`) 네이버 블로그 **지도위에 글 6,695건**에서 모은 **5,398곳** 맛집을 한 화면에서 찾는 정적 웹앱입니다.
`내 맛집 지도`(저장소 루트)와 같은 기능·디자인을 쓰되 데이터와 저장값만 따로 둡니다.

**바로 열기 → https://neoica.github.io/my-food-map-/moonsun/**

## 내 맛집 지도와 다른 점

- **데이터** — 네이버 지도 공유 폴더 대신 문썬 블로그 지도 6,695개 글에서 뽑은 5,398곳(좌표 5,105곳, 94.6%).
  원본은 워크스페이스 `places/moonsun-map.json`, 평문 변환은 `work/food-map-plaintext-backup/moonsun-places.json`(커밋 안 함).
- **분류·동네** — 문썬 데이터에는 음식 업종이 없어서, `분류` 필터에는 블로그 지도 분류(강남/서초 밥상 등 14개),
  `동네·역` 필터에는 글의 동네·역 태그(여의도, 신사역, 가로수길 등)를 넣었습니다.
- **기본 순서** — `자주 간 순`(블로그 후기 글 수 많은 순). 원본 places 순서 그대로입니다.
- **localStorage** — 이 앱의 기기 저장값은 모두 `moonsun.` 접두사(`moonsun.fav.v1`, `moonsun.vis.v1`, `moonsun.theme.v1`, `moonsun.tab.v1`, `moonsun.sort.v1`, `moonsun.dedupe.v1`, `moonsun.view.v1`, `moonsun.tags.v1`, `moonsun.custom_places.v1`)로 `내 맛집 지도`와 섞이지 않습니다. 단, 마지막 내 위치 `foodmap.last_loc.v1`은 같은 기기·같은 위치라 두 지도가 같이 씁니다.
- **잠금 해제 키는 공용** — `places.enc.json`은 `내 맛집 지도`와 같은 salt·같은 비밀번호(`FOOD_MAP_PIN`)·같은 PBKDF2 20만 회로 암호화합니다. 그래서 파생 키가 같고, `localStorage`의 `foodmap.key.v1`("이 기기에서 잠금 해제 유지")을 두 앱이 함께 씁니다. 한 번 풀면 두 앱 모두 비밀번호를 다시 묻지 않고, 🔒 버튼을 누르면 그 기기에서 두 앱 모두 잠깁니다.
- **서비스 워커** — `sw.js` 스코프는 `/my-food-map-/moonsun/`, 캐시 이름은 `moonsun-v10`입니다. 같은 출처의 캐시 저장소를 공유하므로 activate 에서 `moonsun-` 캐시만 정리합니다(`foodmap-v*` 캐시는 건드리지 않음). 루트 서비스워커도 `/moonsun/` 경로는 가로채지 않고 통과시킵니다.
- **헤더 전환 링크** — `← 내 지도` 로 `내 맛집 지도`(../)로 돌아갈 수 있습니다.

## 갱신 방법

`내 맛집 지도`(상위 `index.html`)를 고치면 아래 스크립트로 이 앱의 `index.html`을 다시 만들어 **항상 같이** 맞춥니다.
(제목·브랜드·문구·localStorage 접두사·전환 링크 치환을 스크립트가 합니다.)

```bash
python3 moonsun/tools/sync_from_root.py
```

데이터를 다시 암호화할 때는 상위 `places.enc.json`의 salt 를 재사용합니다.

```bash
python3 /workspace/work/build_moonsun_places.py
python3 /workspace/work/enc_places.py --salt-from places.enc.json env:FOOD_MAP_PIN \
  /workspace/work/food-map-plaintext-backup/moonsun-places.json moonsun/places.enc.json
```

결과 줄에 `[salt] 기존 salt 재사용 … · 같은 비밀번호 확인 → 기기 저장 잠금 해제 키 그대로 유효` 가 나오는지 확인하세요.

## 파일

| 파일 | 설명 |
|---|---|
| `index.html` | 앱 전체 (HTML + CSS + JS) — 상위 앱과 같은 기능, 문썬 브랜드·문구 |
| `places.enc.json` | 5,398곳 + 🏠 집/🏢 회사 프리셋을 암호화한 파일 |
| `manifest.webmanifest`, `icon*.png`, `icon.svg` | 홈 화면 추가용 매니페스트·아이콘 |
| `sw.js` | 오프라인 캐시 (`moonsun-v10`) — 앱 셸만 install 시 캐시, `places.enc.json`은 fetch 때 cacheFirst로 캐시 |
| `tools/sync_from_root.py` | 상위 `index.html` → 이 앱 `index.html` 동기화 스크립트 |
