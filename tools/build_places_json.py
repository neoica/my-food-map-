#!/usr/bin/env python3
"""user-places.json -> places.json (이 앱이 읽는 압축본)

사용법:
    python3 tools/build_places_json.py [원본.json] [출력.json] [--presets 프리셋.json]
기본값: user-places.json  places.json

--presets 를 주면 그 파일의 "presets"(집·회사 좌표)를 결과에 함께 넣는다.
이 파일은 저장소 밖(작업 공간)에 두고, 결과 places.json 을 암호화해 배포한다.
"""
import json
import sys


def main() -> int:
    args = list(sys.argv[1:])
    presets_path = None
    if "--presets" in args:
        i = args.index("--presets")
        try:
            presets_path = args[i + 1]
        except IndexError:
            raise SystemExit("--presets 뒤에 프리셋 JSON 경로가 필요합니다")
        del args[i:i + 2]
    src = args[0] if len(args) > 0 else "user-places.json"
    out_path = args[1] if len(args) > 1 else "places.json"

    data = json.load(open(src, encoding="utf-8"))
    places = data["places"]

    folder_counts = {f["folderName"]: 0 for f in data["folders"]}
    sidos, cats, out, closed = [], {}, [], 0

    for p in places:
        folder = p["folderName"]
        folder_counts[folder] = folder_counts.get(folder, 0) + 1

        sid = (p.get("sid") or "").strip()
        pid = ("p" + sid) if sid else ("b" + str(p.get("bookmarkId")))

        memo = p.get("memo") or ""
        tag = "[%s]" % folder
        if memo == tag:
            memo = ""
        elif memo.startswith(tag + " "):
            memo = memo[len(tag) + 1:].strip()

        sido = (p.get("sido") or "").strip()
        if sido and sido not in sidos:
            sidos.append(sido)
        cat = (p.get("category") or "기타").strip() or "기타"
        cats[cat] = cats.get(cat, 0) + 1

        rec = {
            "id": pid,
            "name": p.get("name") or "(이름 없음)",
            "addr": p.get("address") or "",
            "jibun": p.get("jibunAddress") or "",
            "sido": sido,
            "gu": (p.get("district") or "").strip(),
            "dong": (p.get("dong") or "").strip(),
            "cat": cat,
            "folder": folder,
            "lat": round(float(p["lat"]), 6),
            "lon": round(float(p["lon"]), 6),
            "url": p.get("linkUrl") or "",
        }
        if memo:
            rec["memo"] = memo
        # 콜키지·가족 외식 필드(일일 수집이 채우는 값)는 있을 때만 그대로 넘긴다.
        # 이게 빠지면 암호화 데이터에 값이 실리지 않아 앱의 자동 인식이 동작하지 않는다.
        for k in ("corkage", "corkageFee"):
            v = p.get(k)
            if isinstance(v, str) and v.strip():
                rec[k] = v.strip()
        for k in ("kids", "parking", "room"):
            v = p.get(k)
            if isinstance(v, bool):
                rec[k] = v
        if p.get("available") is False:
            rec["closed"] = True
            closed += 1
        also = [x for x in (p.get("alsoInFolders") or []) if x and x != folder]
        if also:
            rec["also"] = also
        out.append(rec)

    presets = None
    if presets_path:
        presets = json.load(open(presets_path, encoding="utf-8")).get("presets")
        if not presets:
            raise SystemExit("프리셋 파일에 presets 가 없습니다: %s" % presets_path)

    body = ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in out)
    folder_list = [{"name": f["folderName"], "count": folder_counts.get(f["folderName"], 0)} for f in data["folders"]]
    cat_list = [{"name": k, "count": v} for k, v in sorted(cats.items(), key=lambda kv: (-kv[1], kv[0]))]

    doc = (
        "{\n"
        '"v":1,\n'
        '"generatedAt":%s,\n'
        '"source":"naver-map-shared-folders",\n'
        '%s'
        '"total":%d,\n'
        '"unique":%d,\n'
        '"closed":%d,\n'
        '"folders":%s,\n'
        '"sidos":%s,\n'
        '"categories":%s,\n'
        '"places":[\n%s\n]\n}\n'
        % (
            json.dumps(data.get("generatedAt") or ""),
            ('"presets":%s,\n' % json.dumps(presets, ensure_ascii=False, separators=(",", ":"))) if presets else "",
            len(out),
            len({r["id"] for r in out}),
            closed,
            json.dumps(folder_list, ensure_ascii=False, separators=(",", ":")),
            json.dumps(sidos, ensure_ascii=False, separators=(",", ":")),
            json.dumps(cat_list, ensure_ascii=False, separators=(",", ":")),
            body,
        )
    )
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(doc)

    check = json.load(open(out_path, encoding="utf-8"))
    assert len(check["places"]) == len(places), "record count mismatch"
    assert sum(f["count"] for f in check["folders"]) == len(places), "folder count mismatch"
    print("wrote %s — %d곳 / 고유 %d / 폴더 %d / %d bytes%s"
          % (out_path, len(check["places"]), check["unique"], len(check["folders"]), len(doc),
             (" / 프리셋 %s" % ",".join(sorted((check.get("presets") or {}).keys()))) if check.get("presets") else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
