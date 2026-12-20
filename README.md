# 기타 코드·타브 연습 (guitar.yeobylab.com)

여비랩(YeobyLab)의 무료 기타 연습 웹 앱입니다. `https://guitar.yeobylab.com/`로 배포됩니다.

- **연습하기**: 72개 코드 운지도(12근음 × 6종)와 기본 코드 칩으로 코드 진행을 이어 붙여 재생, 타브 스타일 4종, 카포 0~7, BPM·메트로놈·속도 조절, 전체 악보 보기
- **악보 만들기**: 듣기 방식 토글은 **실시간 라이브 마이크로 듣기(첫 번째 · 기본 선택)** | 내 음원으로 듣기(두 번째) 순서. 내 음원(mp3·wav·m4a) 분석으로 마디별 코드 추출, 실시간 라이브 마이크로 코드 인식(기본 4박 2.4초 마디 창·신뢰도 가중 다수결 대표 코드 확정·조기 커밋 없음, 마이크 패널에서 2·4·8박 선택과 마디 간격 −/+ 미세 조절 0.8~8.0초, **실시간 가사 인식(SpeechRecognition)은 성능·끊김 문제로 제거해 코드 인식 전용**), 마디 코드 수정·🗑️ 마디 삭제, 마디별 가사(한글/English) 직접 입력·가사 일괄 넣기, 흘러가는 타브·전체 악보·지금 코드 카드에 가사 표시, 내 악보 저장(가사 포함)
- **언어**: 상단 `한글 | EN` 전환
- 소스: `/workspace/guitar-tab-miniapp/index.html` (미니앱)을 웹 배포용으로 복사해 SEO·OG 메타 태그와 Cloudflare Web Analytics 스니펫을 추가한 단일 `index.html`
- 배포: GitHub Pages (`yeoby1224/guitar-tab`, `CNAME` = `guitar.yeobylab.com`, Cloudflare DNS only CNAME → `yeoby1224.github.io`)
- 자산 재생성: `scripts/make_assets.py` (og-image.png · apple-touch-icon.png)
