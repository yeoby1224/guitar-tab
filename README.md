# 기타 코드·타브 연습 (guitar.yeobylab.com)

여비랩(YeobyLab)의 무료 기타 연습 웹 앱입니다. `https://guitar.yeobylab.com/`로 배포됩니다.

- **연습하기**: 72개 코드 운지도(12근음 × 6종)와 기본 코드 칩으로 코드 진행을 이어 붙여 재생, 타브 스타일 4종, 카포 0~7, BPM·메트로놈·속도 조절, 전체 악보 보기
- **악보 만들기**: 내 음원(mp3·wav·m4a) 분석으로 마디별 코드 추출, 실시간 라이브 마이크로 코드 인식, 마디 코드 수정, 내 악보 저장
- **언어**: 상단 `한글 | EN` 전환
- 소스: `/workspace/guitar-tab-miniapp/index.html` (미니앱)을 웹 배포용으로 복사해 SEO·OG 메타 태그와 Cloudflare Web Analytics 스니펫을 추가한 단일 `index.html`
- 배포: GitHub Pages (`yeoby1224/guitar-tab`, `CNAME` = `guitar.yeobylab.com`, Cloudflare DNS only CNAME → `yeoby1224.github.io`)
- 자산 재생성: `scripts/make_assets.py` (og-image.png · apple-touch-icon.png)
