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
    ('      <button id="installBtn" class="icon-btn" type="button" title="홈 화면에 추가">설치</button>',
     '      <a id="switchMap" class="icon-btn switch-link" href="../" title="내 맛집 지도로 전환" aria-label="내 맛집 지도로 전환">← 내 지도</a>\n'
     '      <button id="installBtn" class="icon-btn" type="button" title="홈 화면에 추가">설치</button>', 1),
    ('  #installBtn{display:none;width:auto;padding:0 12px;font-size:12.5px;font-weight:700;color:var(--accent-deep);border-color:var(--naver-line);background:var(--naver)}',
     '  #installBtn{display:none;width:auto;padding:0 12px;font-size:12.5px;font-weight:700;color:var(--accent-deep);border-color:var(--naver-line);background:var(--naver)}\n'
     '  .icon-btn.switch-link{width:auto;padding:0 10px;font-size:12px;font-weight:700;text-decoration:none;white-space:nowrap;color:var(--accent-deep);border-color:var(--naver-line);background:var(--naver)}', 1),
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
    ("  var LSK = { fav: 'foodmap.fav.v1', vis: 'foodmap.vis.v1', theme: 'foodmap.theme.v1', tab: 'foodmap.tab.v1', sort: 'foodmap.sort.v1', dedupe: 'foodmap.dedupe.v1', view: 'foodmap.view.v1' };",
     "  /* 이 기기 저장값은 내 맛집 지도와 섞이지 않게 moonsun. 접두사를 쓴다.\n"
     "     (잠금 해제 키 foodmap.key.v1 은 같은 salt·비밀번호라 일부러 공용 — 아래 LSK_KEY 참고) */\n"
     "  var LSK = { fav: 'moonsun.fav.v1', vis: 'moonsun.vis.v1', theme: 'moonsun.theme.v1', tab: 'moonsun.tab.v1', sort: 'moonsun.sort.v1', dedupe: 'moonsun.dedupe.v1', view: 'moonsun.view.v1' };", 1),
    ("  var CUSTOM_KEY = 'foodmap.custom_places.v1';",
     "  var CUSTOM_KEY = 'moonsun.custom_places.v1';", 1),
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
    # --- 상위(내 맛집 지도) 서비스워커가 /my-food-map-/ 전체를 잡고 있어서 이 페이지의 places.enc.json 을
    #     상위 앱 캐시로 돌려주는 문제 방지: 이 앱 SW가 제어권을 가져온 뒤에만 데이터를 받는다 ---
    ("  if ('serviceWorker' in navigator && location.protocol === 'https:') {\n"
     "    window.addEventListener('load', function () {\n"
     "      navigator.serviceWorker.register('./sw.js').catch(function () {});\n"
     "    });\n"
     "  }\n",
     "  /* 상위 `내 맛집 지도` 서비스워커(/my-food-map-/ 전체 스코프)가 먼저 이 페이지를 잡고 있으면\n"
     "     places.enc.json 요청이 상위 앱 캐시(내 맛집 지도 데이터)로 돌아갈 수 있다.\n"
     "     이 앱 SW(./sw.js, 스코프 /my-food-map-/moonsun/)가 제어권을 가져온 뒤에만 데이터를 받는다. */\n"
     "  var SW_URL = new URL('./sw.js', location.href).href;\n"
     "  if ('serviceWorker' in navigator && location.protocol === 'https:') {\n"
     "    navigator.serviceWorker.register('./sw.js').catch(function () {});\n"
     "  }\n"
     "  function ownSwControls() {\n"
     "    return !!(navigator.serviceWorker && navigator.serviceWorker.controller &&\n"
     "      navigator.serviceWorker.controller.scriptURL === SW_URL);\n"
     "  }\n"
     "  function waitOwnSw() {\n"
     "    if (!('serviceWorker' in navigator) || ownSwControls() || !navigator.serviceWorker.controller) {\n"
     "      return Promise.resolve();   // 이 앱 SW가 이미 잡았거나, 끼어들 상위 SW가 없으면 바로 받는다\n"
     "    }\n"
     "    return new Promise(function (resolve) {\n"
     "      var done = false;\n"
     "      var fin = function () { if (!done) { done = true; resolve(); } };\n"
     "      navigator.serviceWorker.addEventListener('controllerchange', function () { if (ownSwControls()) fin(); });\n"
     "      var tick = setInterval(function () { if (ownSwControls()) { clearInterval(tick); fin(); } }, 250);\n"
     "      setTimeout(function () { clearInterval(tick); fin(); }, 15000);\n"
     "    });\n"
     "  }\n", 1),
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
