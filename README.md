# Pickle Lab · Web Arcade

브라우저에서 바로 실행되는 인터랙티브 웹 실험 모음. 빌드 도구·외부 CDN·설치 없이 각 앱이 단일 HTML 파일로 동작합니다.

**라이브:** https://lov2hj.github.io/pickle-lab/

| # | 앱 | 경로 | 스택 |
|---|----|------|------|
| 01 | ChronoQuant 3D — 살아있는 퀀트 체결 머신 | [`chronoquant/`](chronoquant/) | WebGL2 · WebSocket · Web Audio |
| 02 | Resonance Sand — 소리 공명 모래판 | [`resonance-sand/`](resonance-sand/) | Web Audio · Canvas 2D |
| 03 | CITY RACING — 선셋 서킷 | [`city-racing/`](city-racing/) | Canvas 2D · 터치 조작 |

## 구성

```
index.html                 런처 (다크 네이비 글래스모피즘, 외부 의존성 0)
chronoquant/index.html     ChronoQuant 3D
resonance-sand/index.html  Resonance Sand
city-racing/index.html     City Racing · Sunset Circuit
.nojekyll                  GitHub Pages Jekyll 처리 비활성화
```

## 배포

`main` 브랜치 루트를 GitHub Pages(`legacy` 빌드, `/`)로 서빙합니다. 파일을 고치고 `git push` 하면 1분 이내 반영됩니다.

```bash
git add . && git commit -m "update" && git push
```

## 참고

- 아이폰 Safari·PC 브라우저 모두 지원하며, 각 앱은 `viewport-fit=cover`와 safe-area 여백을 사용합니다.
- ChronoQuant의 실시간 봇 연동은 같은 네트워크의 WebSocket 브리지가 필요합니다. 브리지가 없으면 데모 데이터로 동작합니다.
- 모든 앱은 클릭·터치·키보드 입력에 반응하며, 소리가 나는 앱은 첫 터치 이후 오디오가 켜집니다(브라우저 자동재생 정책).

---

Built with Pickle.
