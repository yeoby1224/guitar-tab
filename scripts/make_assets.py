#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""기타 코드·타브 연습 웹 배포 공유 에셋 생성 — og-image.png(1200×630) · apple-touch-icon.png(180×180).
    LD_LIBRARY_PATH=/workspace/browser-libs/usr/lib/x86_64-linux-gnu:/workspace/browser-libs/lib/x86_64-linux-gnu python3 scripts/make_assets.py
"""
import os
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
WEB = HERE.parent
OUT_OG = WEB / "og-image.png"
OUT_ICON = WEB / "apple-touch-icon.png"
FAVICON = WEB / "favicon.svg"

OG_HTML = r"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{width:1200px;height:630px;overflow:hidden}
  body{background:linear-gradient(160deg,#e6bf86,#cf9a5c);color:#2a190f;position:relative;
    font-family:"Noto Sans CJK KR","Noto Sans KR",sans-serif;letter-spacing:-.02em}
  .grain{position:absolute;inset:0;
    background:repeating-linear-gradient(90deg,rgba(120,70,25,.07) 0 2px,transparent 2px 11px,rgba(255,255,255,.06) 11px 13px,transparent 13px 30px)}
  .band{position:absolute;left:0;right:0;top:0;height:18px;background:#261711}
  .band i{position:absolute;left:0;top:13px;width:100%;height:5px;background:#e2ab4d}
  .wrap{position:relative;display:flex;height:630px;padding:66px 0 46px 58px}
  .left{width:660px;display:flex;flex-direction:column}
  .kick{font-weight:800;font-size:16px;letter-spacing:.22em;color:#6b4726}
  .kick b{color:#8a3f14}
  h1{margin-top:16px;font-size:86px;line-height:1.02;letter-spacing:-.05em;font-weight:900;color:#261711}
  h1 em{font-style:normal;color:#f4e7cf;-webkit-text-stroke:2px #261711;text-shadow:3px 3px 0 #261711}
  .sub{margin-top:16px;font-size:24px;line-height:1.35;font-weight:700;color:#4b3120}
  .chips{margin-top:22px;display:flex;flex-wrap:wrap;gap:10px;max-width:620px}
  .chip{display:inline-flex;align-items:center;gap:8px;background:#261711;color:#f4e7cf;border:1px solid #e2ab4d;
    border-radius:999px;padding:8px 15px;font-size:17px;font-weight:800}
  .chip i{width:9px;height:9px;border-radius:50%;background:#e2ab4d;display:block}
  .url{margin-top:auto;display:flex;align-items:center;gap:10px;font-size:21px;font-weight:800;color:#4b3120}
  .url span{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:20px}
  .url b{display:inline-block;width:28px;height:3px;background:#261711;border-radius:2px}
  .right{flex:1;position:relative;min-width:0}
  .card{position:absolute;left:22px;top:88px;width:420px;background:#261711;border:2px solid #e2ab4d;
    border-radius:22px;padding:24px 24px 20px;box-shadow:0 24px 40px -22px rgba(38,23,17,.85);transform:rotate(2.2deg)}
  .card-top{display:flex;justify-content:space-between;align-items:center;color:#f4e7cf;font-size:17px;font-weight:800}
  .card-top b{color:#e2ab4d}
  .chord{position:relative;margin:14px auto 4px;width:210px;height:190px}
  .fboard{position:absolute;inset:0;border-left:4px solid #f4e7cf;border-right:4px solid #f4e7cf}
  .fret{position:absolute;left:0;right:0;height:4px;background:#f4e7cf;opacity:.92}
  .str{position:absolute;top:0;bottom:0;width:2.4px;background:#d3bd99}
  .dot{position:absolute;width:30px;height:30px;border-radius:50%;background:#e2ab4d;border:2px solid #f8d488;
    display:grid;place-items:center;color:#2a1507;font-weight:900;font-size:16px}
  .tab{margin-top:14px;display:grid;gap:5px}
  .tab-row{display:flex;align-items:center;gap:8px;color:#f4e7cf;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:14px;font-weight:700}
  .tab-row span{display:inline-grid;place-items:center;min-width:30px;height:22px;border-radius:5px;background:#33201a;color:#f8d488}
  .tab-row s{flex:1;height:1.5px;background:#d3bd99;opacity:.55;text-decoration:none}
</style></head><body>
<div class="grain"></div><div class="band"><i></i></div>
<div class="wrap">
  <div class="left">
    <div class="kick">YEBOYLAB <b>·</b> 여비랩</div>
    <h1>기타 코드·<br><em>타브 연습</em></h1>
    <p class="sub">Guitar Chord &amp; Tab Practice</p>
    <div class="chips">
      <span class="chip"><i></i>72개 코드 운지도</span>
      <span class="chip"><i></i>흘러가는 타브 악보</span>
      <span class="chip"><i></i>내 음원 코드 분석</span>
      <span class="chip"><i></i>실시간 마이크 듣기</span>
    </div>
    <div class="url"><b></b><span>guitar.yeobylab.com</span></div>
  </div>
  <div class="right">
    <div class="card">
      <div class="card-top"><span>코드 진행 <b>C → G → Am → F</b></span><span>90 BPM</span></div>
      <div class="chord">
        <div class="fboard"></div>
        <div class="fret" style="top:0"></div>
        <div class="fret" style="top:47px"></div>
        <div class="fret" style="top:94px"></div>
        <div class="fret" style="top:141px"></div>
        <div class="fret" style="top:188px"></div>
        <div class="str" style="left:0px"></div>
        <div class="str" style="left:40px"></div>
        <div class="str" style="left:80px"></div>
        <div class="str" style="left:120px"></div>
        <div class="str" style="left:160px"></div>
        <div class="str" style="left:200px"></div>
        <div class="dot" style="left:113px;top:122px">2</div>
        <div class="dot" style="left:73px;top:168px">3</div>
        <div class="dot" style="left:153px;top:60px">1</div>
      </div>
      <div class="tab">
        <div class="tab-row"><span>e</span><s></s></div>
        <div class="tab-row"><span>B</span><span>1</span><s></s></div>
        <div class="tab-row"><span>G</span><s></s></div>
        <div class="tab-row"><span>D</span><span>2</span><s></s></div>
        <div class="tab-row"><span>A</span><span>3</span><s></s></div>
        <div class="tab-row"><span>E</span><s></s></div>
      </div>
    </div>
  </div>
</div>
</body></html>"""

ICON_HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:180px;height:180px;overflow:hidden;background:#261711}
body{display:grid;place-items:center}
svg{width:152px;height:152px;display:block}
</style></head><body>__FAVICON__</body></html>"""


def main() -> None:
    fav = FAVICON.read_text(encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.set_content(OG_HTML, wait_until="load")
        page.wait_for_timeout(150)
        page.screenshot(path=str(OUT_OG), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        page.close()
        icon = browser.new_page(viewport={"width": 180, "height": 180}, device_scale_factor=1)
        icon.set_content(ICON_HTML.replace("__FAVICON__", fav), wait_until="load")
        icon.wait_for_timeout(100)
        icon.screenshot(path=str(OUT_ICON), clip={"x": 0, "y": 0, "width": 180, "height": 180})
        icon.close()
        browser.close()
    from PIL import Image
    for path in (OUT_OG, OUT_ICON):
        im = Image.open(path)
        print(f"{path}: {im.size[0]}x{im.size[1]} {im.format} {os.path.getsize(path)//1024}KB")


if __name__ == "__main__":
    main()
