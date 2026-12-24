#!/usr/bin/env python3
"""상위 `내 맛집 지도`(../index.html)를 바탕으로 `문썬 맛집지도`(../index.html)를 만든다.

    python3 moonsun/tools/sync_from_root.py

상위 앱이 바뀌면 이 스크립트를 다시 돌려 두 앱을 항상 같이 맞춘다.
바뀌는 것: 제목·브랜드·문구(문썬 데이터에 맞춤), localStorage 키 접두사(moonsun.),
헤더의 `내 맛집 지도` 전환 링크. 잠금 해제 키(`foodmap.key.v1`)는 같은 salt·비밀번호를
쓰므로 일부러 공용으로 둔다 (주석 참고).
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent          # moonsun/tools
MOONSUN = HERE.parent                            # moonsun/
ROOT = MOONSUN.parent                            # repo root (gh-my-food-map)
SRC = ROOT / "index.html"
DST = MOONSUN / "index.html"

REPLACEMENTS = [
    # --- 헤더 부제 옆 앱 버전 (상위 v26 → 문썬 v14) ---
    ("  var APP_VERSION = 'v26';", "  var APP_VERSION = 'v14';", 1),
    # --- 문서 머리 ---
    ("<title>내 맛집 지도</title>",
     "<title>문썬 맛집지도</title>", 1),
    ('<meta name="description" content="네이버 지도 공유 폴더 26개에서 모은 6,512곳 맛집 지도. 목록/지도 보기 전환, 검색·폴더·지역·업종 필터, 찜과 가본 곳 표시, 내 위치, 네이버/구글 지도 바로 열기.">',
     '<meta name="description" content="여의도 직장인 문썬의 밥상 블로그 지도(6,695개 글)에서 모은 5,398곳 맛집 지도. 목록/지도 보기 전환, 검색·분류·지역·동네 필터, 찜과 가본 곳 표시, 내 위치, 네이버/구글 지도 바로 열기.">', 1),
    ('<meta name="apple-mobile-web-app-title" content="맛집지도">',
     '<meta name="apple-mobile-web-app-title" content="문썬맛집지도">', 1),
    # --- 테마 저장 키 (첫 페인트 전) ---
    ("try { t = localStorage.getItem('foodmap.theme.v1') || localStorage.getItem('foodmap.theme'); } catch (e) {}",
     "try { t = localStorage.getItem('moonsun.theme.v1'); } catch (e) {}", 1),
    # --- 잠금 화면 ---
    ('<h1 id="lockTitle">🔒 내 맛집 지도</h1>',
     '<h1 id="lockTitle">🔒 문썬 맛집지도</h1>', 1),
    ('<p class="lock-sub">비밀번호를 입력하면 6,512곳 맛집 지도가 열려요</p>',
     '<p class="lock-sub">비밀번호를 입력하면 5,398곳 맛집 지도가 열려요</p>', 1),
    # --- 헤더 ---
    ('        <b>내 맛집 지도</b>',
     '        <b>문썬 맛집지도</b>', 1),
    ('      <a id="switchMap" class="icon-btn switch-link" href="./moonsun/" title="문썬 맛집지도로 전환" aria-label="문썬 맛집지도로 전환">문썬 지도 →</a>\n'
     '      <button id="installBtn" class="icon-btn" type="button" title="홈 화면에 추가">설치</button>',
     '      <a id="switchMap" class="icon-btn switch-link" href="../" title="내 맛집 지도로 전환" aria-label="내 맛집 지도로 전환">← 내 지도</a>\n'
     '      <button id="installBtn" class="icon-btn" type="button" title="홈 화면에 추가">설치</button>', 1),
    # --- 검색·필터 (문썬 데이터에는 업종이 없고 블로그 지도 분류·동네/역 태그가 있다) ---
    ('placeholder="이름·주소·동·업종·폴더·메모 검색"',
     'placeholder="이름·주소·동네·분류·메모 검색"', 1),
    ('      <label class="field"><span class="sr" hidden>폴더</span>\n'
     '        <select id="fFolder" aria-label="폴더"><option value="">폴더 전체</option></select></label>',
     '      <label class="field"><span class="sr" hidden>분류</span>\n'
     '        <select id="fFolder" aria-label="분류"><option value="">분류 전체</option></select></label>', 1),
    ('      <label class="field"><span class="sr" hidden>업종</span>\n'
     '        <select id="fCat" aria-label="업종"><option value="">업종 전체</option></select></label>',
     '      <label class="field"><span class="sr" hidden>동네·역</span>\n'
     '        <select id="fCat" aria-label="동네·역"><option value="">동네·역 전체</option></select></label>', 1),
    ('          <option value="saved">저장순</option>',
     '          <option value="saved">자주 간 순</option>', 1),
    # --- 안내 문구 ---
    ('          네이버 지도 공유 폴더 26개에서 모은 6,512곳입니다. ❤️ 찜과 ✅ 가본 곳 표시는 이 기기 브라우저에만 저장돼요.',
     '          여의도 직장인 문썬의 밥상 블로그 지도(6,695개 글)에서 모은 5,398곳입니다. ❤️ 찜과 ✅ 가본 곳 표시는 이 기기 브라우저에만 저장돼요.', 1),
    ('          <div><span>폴더</span><b id="sFolders">—</b></div>',
     '          <div><span>분류</span><b id="sFolders">—</b></div>', 1),
    # --- localStorage 키 분리 ---
    ("  var LSK = { fav: 'foodmap.fav.v1', vis: 'foodmap.vis.v1', theme: 'foodmap.theme.v1', tab: 'foodmap.tab.v1', sort: 'foodmap.sort.v1', dedupe: 'foodmap.dedupe.v1', view: 'foodmap.view.v1', tags: 'foodmap.tags.v1', loc: 'foodmap.last_loc.v1' };",
     "  /* 이 기기 저장값은 내 맛집 지도와 섞이지 않게 moonsun. 접두사를 쓴다.\n"
     "     (잠금 해제 키 foodmap.key.v1 과 마지막 위치 foodmap.last_loc.v1 은 같은 기기·같은 위치라 일부러 공용 — 아래 LSK_KEY 참고) */\n"
     "  var LSK = { fav: 'moonsun.fav.v1', vis: 'moonsun.vis.v1', theme: 'moonsun.theme.v1', tab: 'moonsun.tab.v1', sort: 'moonsun.sort.v1', dedupe: 'moonsun.dedupe.v1', view: 'moonsun.view.v1', tags: 'moonsun.tags.v1', loc: 'foodmap.last_loc.v1' };", 1),
    ("  var CUSTOM_KEY = 'foodmap.custom_places.v1';",
     "  var CUSTOM_KEY = 'moonsun.custom_places.v1';", 1),
    ("  var DELETED_KEY = 'foodmap.deleted_places.v1';",
     "  var DELETED_KEY = 'moonsun.deleted_places.v1';", 1),
    # --- 상세 패널 라벨 ---
    ("    rows += rowHtml('업종', esc(it.cat));",
     "    rows += rowHtml('동네·역', esc(it.cat));", 1),
    # --- 시스템 테마 변경 시 사용자 선택 확인 ---
    ("      try { saved = localStorage.getItem(LSK.theme) || localStorage.getItem('foodmap.theme'); } catch (err) {}",
     "      try { saved = localStorage.getItem(LSK.theme); } catch (err) {}", 1),
    # --- 상태 줄 ---
    ("    $('stat').textContent = nf(S.raw.length) + '곳 · 폴더 ' + folders.length + '개';",
     "    $('stat').textContent = nf(S.raw.length) + '곳 · 분류 ' + folders.length + '개';", 1),
    # --- 잠금 해제 키 설명 (값은 공용 유지) ---
    ("  var LSK_KEY = 'foodmap.key.v1';   // '이 기기에서 잠금 해제 유지'를 쓴 경우에만 저장하는 base64 원본 키",
     "  var LSK_KEY = 'foodmap.key.v1';   // 내 맛집 지도와 공용 — 같은 salt·비밀번호라 같은 키가 나오고, 한 번 풀면 둘 다 풀린다(🔒 을 누르면 둘 다 잠김)", 1),
    # --- 서비스 워커: 새 버전 활성화 시 한 번만 새로고침 + 상위 앱 SW 제어 방지 ---
    ("  /* ---------- 서비스 워커: 새 버전이 활성화(controllerchange)되면 한 번만 새로고침 ----------\n     · 첫 방문·첫 설치(제어하던 SW가 없던 때)에는 새로고침하지 않는다.\n     · 사용자가 입력·드래그·시트·모달·크게 보기·종료 배너 중이면 건너뛰고 다음에 열 때 새 파일을 받게 둔다.\n     · sessionStorage 플래그(시각)로 같은 세션에서 새로고침이 반복되지 않게 한다. */\n  var swPointerDown = false;\n  window.addEventListener('pointerdown', function () { swPointerDown = true; }, true);\n  window.addEventListener('pointerup', function () { swPointerDown = false; }, true);\n  window.addEventListener('pointercancel', function () { swPointerDown = false; }, true);\n  window.addEventListener('touchstart', function () { swPointerDown = true; }, { capture: true, passive: true });\n  window.addEventListener('touchend', function () { swPointerDown = false; }, { capture: true, passive: true });\n  window.addEventListener('touchcancel', function () { swPointerDown = false; }, { capture: true, passive: true });\n  window.addEventListener('blur', function () { swPointerDown = false; });\n  function swReloadBusy() {\n    if (document.hidden) return false;   /* 백그라운드일 때는 미리 새 화면으로 바꿔 둔다 */\n    if (swPointerDown || bigOn || exitBannerOpen() || S.cur) return true;\n    if (document.documentElement.getAttribute('data-locked') === '1' && $('pin').value) return true;\n    var am = $('addModal'); if (am && !am.hidden) return true;\n    var dp = $('dirPick'); if (dp && !dp.hidden) return true;\n    var shEl = $('sheet'); if (shEl && shEl.classList.contains('open')) return true;\n    var ae = document.activeElement;\n    if (ae && (ae.tagName === 'INPUT' || ae.tagName === 'TEXTAREA' || ae.tagName === 'SELECT' || ae.isContentEditable)) return true;\n    return false;\n  }\n  if ('serviceWorker' in navigator && location.protocol === 'https:') {\n    window.addEventListener('load', function () {\n      navigator.serviceWorker.register('./sw.js').catch(function () {});\n    });\n    if (navigator.serviceWorker.controller) {\n      var swReloading = false;\n      navigator.serviceWorker.addEventListener('controllerchange', function () {\n        if (swReloading || swReloadBusy()) return;\n        try {\n          var lastSwReload = Number(sessionStorage.getItem('foodmap.swReloadAt') || 0);\n          if (Date.now() - lastSwReload < 15000) return;   /* 새로고침 반복 방지 */\n          sessionStorage.setItem('foodmap.swReloadAt', String(Date.now()));\n        } catch (e) {}\n        swReloading = true;\n        location.reload();\n      });\n    }\n  }\n",
     "  /* ---------- 서비스 워커: 새 버전이 활성화(controllerchange)되면 한 번만 새로고침 ----------\n     · 첫 방문·첫 설치(제어하던 SW가 없던 때)에는 새로고침하지 않는다.\n     · 사용자가 입력·드래그·시트·모달·크게 보기·종료 배너 중이면 건너뛰고 다음에 열 때 새 파일을 받게 둔다.\n     · sessionStorage 플래그(시각)로 같은 세션에서 새로고침이 반복되지 않게 한다. */\n  var swPointerDown = false;\n  window.addEventListener('pointerdown', function () { swPointerDown = true; }, true);\n  window.addEventListener('pointerup', function () { swPointerDown = false; }, true);\n  window.addEventListener('pointercancel', function () { swPointerDown = false; }, true);\n  window.addEventListener('touchstart', function () { swPointerDown = true; }, { capture: true, passive: true });\n  window.addEventListener('touchend', function () { swPointerDown = false; }, { capture: true, passive: true });\n  window.addEventListener('touchcancel', function () { swPointerDown = false; }, { capture: true, passive: true });\n  window.addEventListener('blur', function () { swPointerDown = false; });\n  function swReloadBusy() {\n    if (document.hidden) return false;   /* 백그라운드일 때는 미리 새 화면으로 바꿔 둔다 */\n    if (swPointerDown || bigOn || exitBannerOpen() || S.cur) return true;\n    if (document.documentElement.getAttribute('data-locked') === '1' && $('pin').value) return true;\n    var am = $('addModal'); if (am && !am.hidden) return true;\n    var dp = $('dirPick'); if (dp && !dp.hidden) return true;\n    var shEl = $('sheet'); if (shEl && shEl.classList.contains('open')) return true;\n    var ae = document.activeElement;\n    if (ae && (ae.tagName === 'INPUT' || ae.tagName === 'TEXTAREA' || ae.tagName === 'SELECT' || ae.isContentEditable)) return true;\n    return false;\n  }\n  /* 상위 `내 맛집 지도` 서비스워커(/my-food-map-/ 전체 스코프)가 먼저 이 페이지를 잡고 있으면\n     places.enc.json 요청이 상위 앱 캐시(내 맛집 지도 데이터)로 돌아갈 수 있다.\n     이 앱 SW(./sw.js, 스코프 /my-food-map-/moonsun/)가 제어권을 가져온 뒤에만 데이터를 받는다. */\n  var SW_URL = new URL('./sw.js', location.href).href;\n  if ('serviceWorker' in navigator && location.protocol === 'https:') {\n    navigator.serviceWorker.register('./sw.js').catch(function () {});\n  }\n  function ownSwControls() {\n    return !!(navigator.serviceWorker && navigator.serviceWorker.controller &&\n      navigator.serviceWorker.controller.scriptURL === SW_URL);\n  }\n  if ('serviceWorker' in navigator && location.protocol === 'https:' && ownSwControls()) {\n    var swReloading = false;\n    navigator.serviceWorker.addEventListener('controllerchange', function () {\n      if (swReloading || !ownSwControls() || swReloadBusy()) return;\n      try {\n        var lastSwReload = Number(sessionStorage.getItem('moonsun.swReloadAt') || 0);\n        if (Date.now() - lastSwReload < 15000) return;   /* 새로고침 반복 방지 */\n        sessionStorage.setItem('moonsun.swReloadAt', String(Date.now()));\n      } catch (e) {}\n      swReloading = true;\n      location.reload();\n    });\n  }\n  function waitOwnSw() {\n    if (!('serviceWorker' in navigator) || ownSwControls() || !navigator.serviceWorker.controller) {\n      return Promise.resolve();   // 이 앱 SW가 이미 잡았거나, 끼어들 상위 SW가 없으면 바로 받는다\n    }\n    return new Promise(function (resolve) {\n      var done = false;\n      var fin = function () { if (!done) { done = true; resolve(); } };\n      navigator.serviceWorker.addEventListener('controllerchange', function () { if (ownSwControls()) fin(); });\n      var tick = setInterval(function () { if (ownSwControls()) { clearInterval(tick); fin(); } }, 250);\n      setTimeout(function () { clearInterval(tick); fin(); }, 15000);\n    });\n  }\n", 1),
    ("  var loadingEnv = fetch(ENC_URL, { cache: 'no-cache' })\n"
     "    .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })",
     "  var loadingEnv = waitOwnSw()\n"
     "    .then(function () { return fetch(ENC_URL, { cache: 'no-cache' }); })\n"
     "    .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })", 1),
    # --- 이 앱 데이터가 맞는지 확인 (혹시 상위 앱 데이터가 섞여 오면 잘못 풀지 않는다) ---
    ("  function boot(data) {\n    S.meta = data;",
     "  function boot(data) {\n"
     "    if (!data || data.source !== 'moonsun-blog-map') { var bad = new Error('문썬 데이터가 아닙니다'); bad.wrongData = true; throw bad; }\n"
     "    S.meta = data;", 1),
    ("      .then(function () { return true; })\n      .catch(function () { forgetKey(); return false; });",
     "      .then(function () { return true; })\n      .catch(function (e) { if (e && e.wrongData) throw e; forgetKey(); return false; });", 1),
    ("    }).catch(function () {\n      lockWait(false);\n      lockError('비밀번호가 맞지 않아요.');",
     "    }).catch(function (err) {\n      lockWait(false);\n      if (err && err.wrongData) { lockError('데이터를 불러오지 못했어요. 새로고침 후 다시 시도해 주세요.'); return; }\n      lockError('비밀번호가 맞지 않아요.');", 1),
]


def main() -> int:
    src = SRC.read_text(encoding="utf-8")
    out = src
    for old, new, n in REPLACEMENTS:
        got = out.count(old)
        if got != n:
            raise SystemExit("치환 실패(%d != %d): %r" % (got, n, old[:70]))
        out = out.replace(old, new)
    DST.write_text(out, encoding="utf-8")
    print("wrote", DST, "(%d bytes, %d replacements)" % (len(out.encode("utf-8")), len(REPLACEMENTS)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
