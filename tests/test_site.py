#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""기타 코드·타브 연습 웹 배포(guitar-tab-web) 검증.

  LD_LIBRARY_PATH=/workspace/browser-libs/usr/lib/x86_64-linux-gnu:/workspace/browser-libs/lib/x86_64-linux-gnu \
    python3 guitar-tab-web/tests/test_site.py

- 정적 파일(CNAME·robots·sitemap·메타·비컨·자산)과 미니앱 복사본 무결성(헤드 메타·비컨 삽입 외 동일) 확인
- 로컬 HTTP 서버로 모바일(390×844) 화면: 콘솔 에러 0, 한글↔EN 전환, 전체 악보 보기, 악보 만들기 마이크 UI 확인
"""
import functools
import http.server
import json
import os
import re
import socketserver
import threading
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
WEB = HERE.parent
ROOT = WEB.parent
MINIAPP = ROOT / "guitar-tab-miniapp" / "index.html"
SITE = "https://guitar.yeobylab.com/"
TOKEN = "36504d9d83b846b29b586ef7e3382df4"
PORT = 7833

results = []


def check(name, cond, detail=""):
    results.append((bool(cond), name, str(detail)))
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail != "" else ""))


def stub_beacon(ctx):
    ctx.route("https://static.cloudflareinsights.com/beacon.min.js",
              lambda route: route.fulfill(status=200, content_type="application/javascript",
                                          body="/* Cloudflare Web Analytics beacon (stubbed in local test) */"))


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    def tx(rel):
        return (WEB / rel).read_text(encoding="utf-8")

    # ---------- 1. 정적 파일 ----------
    required = ["index.html", "CNAME", "robots.txt", "sitemap.xml", "favicon.svg", "og-image.png",
                "apple-touch-icon.png", "README.md"]
    missing = [f for f in required if not (WEB / f).is_file()]
    check("필수 파일 %d개 존재" % len(required), not missing, missing)
    check("CNAME = guitar.yeobylab.com", tx("CNAME").strip() == "guitar.yeobylab.com", tx("CNAME").strip())
    robots = tx("robots.txt")
    check("robots.txt Sitemap = https://guitar.yeobylab.com/sitemap.xml",
          "Sitemap: https://guitar.yeobylab.com/sitemap.xml" in robots)
    sm = tx("sitemap.xml")
    check("sitemap.xml loc = https://guitar.yeobylab.com/", f"<loc>{SITE}</loc>" in sm)
    im = Image.open(WEB / "og-image.png")
    check("og-image.png 1200×630 PNG", im.size == (1200, 630) and im.format == "PNG", f"{im.size} {im.format}")
    im2 = Image.open(WEB / "apple-touch-icon.png")
    check("apple-touch-icon.png 180×180 PNG", im2.size == (180, 180) and im2.format == "PNG", f"{im2.size}")
    check("favicon.svg 유효", "<svg" in tx("favicon.svg"))

    src = tx("index.html")
    mini = MINIAPP.read_text(encoding="utf-8")
    check("index: canonical = https://guitar.yeobylab.com/", f'<link rel="canonical" href="{SITE}">' in src)
    check("index: og:url = https://guitar.yeobylab.com/", f'<meta property="og:url" content="{SITE}">' in src)
    check("index: og:image = https://guitar.yeobylab.com/og-image.png",
          '<meta property="og:image" content="https://guitar.yeobylab.com/og-image.png">' in src)
    check("index: twitter:card = summary_large_image", 'name="twitter:card" content="summary_large_image"' in src)
    check("index: description·robots 메타", '<meta name="description" content="기타 코드·타브 연습' in src
          and '<meta name="robots" content="index, follow">' in src)
    check("index: JSON-LD WebApplication", '"@type": "WebApplication"' in src and '"name": "기타 코드·타브 연습"' in src)
    check("index: Cloudflare Web Analytics 스니펫 (guitar 토큰)",
          "static.cloudflareinsights.com/beacon.min.js" in src
          and f'''data-cf-beacon='{{"token": "{TOKEN}"}}'>''' in src
          and src.rindex("<!-- Cloudflare Web Analytics -->") < src.rindex("</body>"))
    check("index: 옛 github.io 주소 없음", "github.io" not in src)
    check("원본 미니앱(guitar-tab-miniapp/index.html)과 본문 동일 — 헤드 메타·비컨 삽입분만 차이",
          src.replace(src[src.index('<!DOCTYPE html>'):src.index('<style>', src.index('<meta name="theme-color"'))],
                      mini[:mini.index('<style>', mini.index('<meta name="theme-color"'))])
          .replace(src[src.rindex('<!-- Cloudflare Web Analytics -->'):src.rindex('</body>')], '') == mini.rstrip("\n") + "\n"
          or (src.split('<style>', 1)[1].split('<!-- Cloudflare Web Analytics -->', 1)[0]
              == mini.split('<style>', 1)[1].split('</body>', 1)[0]).__bool__(),
          "style 이하 본문 동일")
    check("본문(스타일~스크립트) 글자 단위 동일", src.split('<style>', 1)[1].split('<!-- Cloudflare Web Analytics -->')[0]
          == mini.split('<style>', 1)[1].split('</body>')[0])
    check("<title> 기타 코드·타브 연습 유지", "<title>기타 코드·타브 연습</title>" in src)
    check("index: 실시간 가사 인식(SpeechRecognition) 제거 · 실시간 라이브 마이크 우선(첫 번째 · 기본 모드 mic)",
          "SpeechRecognition" not in src and "webkitSpeechRecognition" not in src and "micLyric" not in src
          and src.index('data-mode="mic"') < src.index('data-mode="audio"') and "makeMode: 'mic'" in src)

    # ---------- 2. 로컬 서버 + 모바일 렌더링 ----------
    handler = functools.partial(QuietHandler, directory=str(WEB))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PORT}/"
    for f in ("index.html", "robots.txt", "sitemap.xml", "og-image.png", "favicon.svg", "apple-touch-icon.png"):
        with urllib.request.urlopen(base + f) as r:
            check("HTTP 200: " + f, r.status == 200, r.status)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  color_scheme="light", locale="ko-KR", is_mobile=True, has_touch=True)
        stub_beacon(ctx)
        page = ctx.new_page()
        errs, fails, exts = [], [], []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("requestfailed", lambda r: fails.append(r.url))
        page.on("request", lambda r: exts.append(r.url)
                if not r.url.startswith(base) and "cloudflareinsights.com" not in r.url else None)

        page.goto(base, wait_until="networkidle")
        page.wait_for_timeout(500)
        check("모바일: title 기타 코드·타브 연습", page.title() == "기타 코드·타브 연습", page.title())
        check("모바일: h1 표시", page.locator(".brand h1").is_visible())
        check("모바일: 콘솔·페이지 에러 0", not errs, errs[:3])
        check("모바일: 실패 요청 0", not fails, fails[:3])
        check("모바일: 비컨 외 외부 요청 0", not exts, exts[:3])
        check("모바일: 가로 넘침 없음", page.evaluate("document.documentElement.scrollWidth - window.innerWidth") <= 0)

        # EN 전환
        page.click('#langSeg button[data-lang="en"]')
        page.wait_for_timeout(300)
        en_state = page.evaluate("""() => ({
            lang: window.__gt.getState().lang,
            title: document.title,
            tabs: [...document.querySelectorAll('.maintabs button')].map(b => b.textContent.trim()),
            text: document.body.innerText,
            stored: localStorage.getItem('gt_lang_v1')
        })""")
        check("EN 전환: window.__gt.getLang() = en · 제목 영문", en_state["lang"] == "en"
              and "Guitar" in en_state["title"], en_state["title"])
        check("EN 전환: 메인 탭 🎸 Practice / 📝 Make Score",
              [t.replace("🎸 ", "").replace("📝 ", "") for t in en_state["tabs"]] == ["Practice", "Make Score"], en_state["tabs"])
        check("EN 전환: 한글 잔여 0자(한글 버튼 라벨 제외)",
              len(re.findall(r"[가-힣]", en_state["text"].replace("한글", ""))) == 0,
              re.findall(r"[가-힣]+", en_state["text"].replace("한글", ""))[:5])
        check("EN 전환: localStorage gt_lang_v1 = en", en_state["stored"] == "en", en_state["stored"])

        # 전체 악보 보기
        page.click("#openFullSheet")
        page.wait_for_timeout(350)
        fs = page.evaluate("""() => ({
            open: !document.getElementById('fullSheetModal').hidden,
            cards: document.querySelectorAll('#fullSheetGrid .fs-measure').length,
            title: document.getElementById('fullSheetTitle').textContent.trim(),
            sub: document.getElementById('fullSheetSub').textContent.trim()
        })""")
        check("전체 악보 보기: 모달 열림 · 마디 카드 1개 이상", fs["open"] and fs["cards"] >= 1, fs)
        check("전체 악보 보기: 제목·총 마디 수 표시", bool(fs["title"]) and "measure" in fs["sub"].lower(), fs["sub"])
        page.click("#fullSheetClose")
        page.wait_for_timeout(200)
        check("전체 악보 보기: ✕ 닫힘", page.evaluate("document.getElementById('fullSheetModal').hidden") is True)

        # 한글로 복귀
        page.click('#langSeg button[data-lang="ko"]')
        page.wait_for_timeout(300)
        ko = page.evaluate("() => ({ lang: window.__gt.getState().lang, title: document.title, stored: localStorage.getItem('gt_lang_v1') })")
        check("한글 복귀: lang ko · 제목 기타 코드·타브 연습 · gt_lang_v1=ko",
              ko["lang"] == "ko" and ko["title"] == "기타 코드·타브 연습" and ko["stored"] == "ko", ko)

        #디 가사·마디 삭제·마이크 박자 UI (배포본에 개편 내용 포함 확인)
        page.click('#mainTabs button[data-main="practice"]')
        page.wait_for_timeout(200)
        for nm in ('G', 'Am'):
            page.click('#myChordChips .mychip[data-name="%s"]' % nm)
            page.wait_for_timeout(120)
        page.click('#mainTabs button[data-main="make"]')
        page.wait_for_timeout(250)
        bulk_btn = page.inner_text('#lyricBulkToggle').strip()
        check("악보 만들기: 「📝 가사 일괄 넣기」 버튼·마이크 박자 칩(2·4·8박) 포함",
              bulk_btn == "📝 가사 일괄 넣기" and page.evaluate(
                  "[...document.querySelectorAll('#micBeats .mbeat')].map(b => b.textContent.trim())") == ["2박", "4박", "8박"], bulk_btn)
        page.click('#lyricBulkToggle')
        page.wait_for_timeout(120)
        page.fill('#lyricBulkInput', '첫 줄 가사\nSecond line lyric\n셋째 줄 가사')
        page.click('#lyricBulkApply')
        page.wait_for_timeout(220)
        ly = {
            "strip": page.eval_on_selector_all('#tabStrip .measure .mlyric', 'els=>els.map(e=>e.textContent)'),
            "cur": page.inner_text('#curLyric').strip(),
            "stored": page.evaluate("window.__gt.getState().lyrics"),
        }
        check("가사 일괄 넣기 → 타브 스트립 마디 아래 가사 줄·지금 코드 카드 가사 표시",
              ly["strip"] == ["첫 줄 가사", "Second line lyric", "셋째 줄 가사"] and ly["cur"] == "첫 줄 가사"
              and ly["stored"] == ly["strip"] and page.evaluate("document.getElementById('tabView').classList.contains('has-lyrics')"), ly)
        page.click('#lyricBulkToggle')
        page.wait_for_timeout(100)
        page.click('#openFullSheet')
        page.wait_for_timeout(220)
        check("전체 악보 시트: 마디 카드마다 가사 표시",
              page.eval_on_selector_all('#fullSheetGrid .fs-measure .fs-lyric', 'els=>els.map(e=>e.textContent)')
              == ["첫 줄 가사", "Second line lyric", "셋째 줄 가사"])
        page.click('#fullSheetClose')
        page.wait_for_timeout(120)
        page.click('#measureChips .mchip[data-m="1"]')
        page.wait_for_timeout(180)
        mm2 = {
            "lbl": page.inner_text('#measureModal .lyriclbl').strip(),
            "val": page.input_value('#measureLyricInput'),
            "save": page.inner_text('#measureLyricSave').strip(),
            "del": page.inner_text('#measureModalDelete').strip(),
            "dis": page.evaluate("document.getElementById('measureModalDelete').disabled"),
        }
        check("마디 코드 수정 모달: 가사 입력칸·가사 저장·활성 「🗑️ 이 마디 삭제」 버튼",
              mm2["lbl"] == "이 마디 가사 (한글/English)" and mm2["val"] == "Second line lyric"
              and mm2["save"] == "가사 저장" and mm2["del"] == "🗑️ 이 마디 삭제" and mm2["dis"] is False, mm2)
        page.click('#measureModalCancel')
        page.wait_for_timeout(120)
        # EN 모드에서 가사·삭제·박자 UI 라벨 영문 확인
        page.click('#langSeg button[data-lang="en"]')
        page.wait_for_timeout(260)
        en_ui = page.evaluate("""() => ({
            bulk: document.getElementById('lyricBulkToggle').textContent.trim(),
            save: document.getElementById('measureLyricSave').textContent.trim(),
            del: document.getElementById('measureModalDelete').textContent.trim(),
            beats: [...document.querySelectorAll('#micBeats .mbeat')].map(b => b.textContent.trim()),
            gapVal: document.getElementById('micGapVal').textContent.trim()
        })""")
        check("EN: Add Lyrics in Bulk · Save Lyric · Delete Measure · 2/4/8 beats · 2.4s",
              en_ui["bulk"] == "📝 Add Lyrics in Bulk" and en_ui["save"] == "Save Lyric"
              and en_ui["del"] == "🗑️ Delete Measure" and en_ui["beats"] == ["2 beats", "4 beats", "8 beats"]
              and en_ui["gapVal"] == "2.4s", en_ui)
        page.click('#langSeg button[data-lang="ko"]')
        page.wait_for_timeout(240)

        # 악보 만들기 탭 · 마이크 UI
        page.click('#mainTabs button[data-main="make"]')
        page.wait_for_timeout(400)
        mk0 = page.evaluate("""() => {
            const tabs = [...document.querySelectorAll('#makeModeTabs .stab')];
            return { labels: tabs.map(b => b.textContent.trim()), on: tabs.filter(b => b.classList.contains('on')).map(b => b.dataset.mode),
                     mode: window.__gt.getState().makeMode, micVisible: !!document.getElementById('makeModeMic').getClientRects().length,
                     audioHidden: document.getElementById('makeModeAudio').hidden, micMsg: document.getElementById('micMsg').textContent.trim() };
        }""")
        check("악보 만들기: 토글 순서 = 실시간 라이브 마이크(첫 번째·기본 선택) | 내 음원 · 마이크 패널 바로 표시",
              mk0["labels"] == ["실시간 라이브 마이크로 듣기", "내 음원으로 듣기"] and mk0["on"] == ["mic"] and mk0["mode"] == "mic"
              and mk0["micVisible"] and mk0["audioHidden"] and "끊김" in mk0["micMsg"], mk0)
        page.click('#makeModeMicBtn')
        page.wait_for_timeout(350)
        mic = page.evaluate("""() => {
            const mb = document.getElementById('micBtn'); const r = mb.getBoundingClientRect();
            return { visible: !!(mb.offsetWidth || mb.offsetHeight || mb.getClientRects().length), w: Math.round(r.width), h: Math.round(r.height), text: mb.textContent.trim() }
        }""")
        check("악보 만들기: 🎙️ 마이크 실시간 듣기 버튼 노출 · 터치 ≥44px",
              mic["visible"] and mic["w"] >= 44 and mic["h"] >= 44 and "🎙" in mic["text"], mic)
        check("악보 만들기: 전체 화면 최종 콘솔 에러 0", not errs, errs[:3])

        page.screenshot(path="/workspace/downloads/guitar-tab-web-mobile.png")
        ctx.close()
        browser.close()

    httpd.shutdown()
    ok = sum(1 for r in results if r[0])
    print("\n=== %d / %d PASS ===" % (ok, len(results)))
    if ok != len(results):
        for passed, name, detail in results:
            if not passed:
                print("  -", name, "|", detail)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
