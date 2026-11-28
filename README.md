# Pickle Lab · Web Arcade

브라우저에서 바로 실행되는 인터랙티브 웹 실험 모음. 빌드 도구·외부 CDN·설치 없이 각 앱이 단일 HTML 파일로 동작합니다.

**라이브:** https://lov2hj.github.io/pickle-lab/

| # | 앱 | 경로 | 스택 |
|---|----|------|------|
| 01 | ChronoQuant 3D — 살아있는 퀀트 체결 머신 | [`chronoquant/`](chronoquant/) | WebGL2 · WebSocket · Web Audio |
| 02 | Resonance Sand — 소리 공명 모래판 | [`resonance-sand/`](resonance-sand/) | Web Audio · Canvas 2D |
| 03 | CITY RACING — 선셋 서킷 | [`city-racing/`](city-racing/) | Canvas 2D · 터치 조작 |
| 04 | CRIMSON BLADE — 진홍의 검 | [`crimson-blade/`](crimson-blade/) | Canvas 2D · 액션 RPG · 터치 조작 |
| 05 | Aether Flux — GPU 유체 빛 & 펜타토닉 사운드 캔버스 | [`aether-flux/`](aether-flux/) | WebGL2 유체(WebGL1 폴백) · Web Audio |
| 06 | Neon Bastion — 네온 타워 디펜스 | [`neon-bastion/`](neon-bastion/) | Canvas 2D · 타워 디펜스 · 20웨이브 |
| 07 | 달콤 케이크 가게 — 어린이 파스텔 게임 | [`pastel-cake-shop/`](pastel-cake-shop/) | Canvas 2D · Web Audio · 모바일 |

## 구성

```
index.html                 런처 (다크 네이비 글래스모피즘, 외부 의존성 0)
chronoquant/index.html     ChronoQuant 3D
resonance-sand/index.html  Resonance Sand
city-racing/index.html     City Racing · Sunset Circuit
crimson-blade/index.html   Crimson Blade · 진홍의 검 (액션 RPG)
aether-flux/index.html     Aether Flux · GPU 유체 빛 & 펜타토닉 사운드
neon-bastion/index.html   Neon Bastion · 네온 타워 디펜스
pastel-cake-shop/index.html  달콤 파스텔 케이크 가게 · Pastel Cake Shop
.nojekyll                  GitHub Pages Jekyll 처리 비활성화
```

## 공통 기능

- **인앱 `?` 설명서** — 일곱 앱 모두 상단바 `?` 버튼으로 사용법 모달을 엽니다. (City Racing·Crimson Blade·Neon Bastion 은 게임 중 열면 자동 일시정지)
- **iOS Safari 사운드** — 첫 터치의 동기 흐름 안에서 `AudioContext` 생성 → `resume()` → 1샘플 무음 버퍼 재생으로 잠금을 풉니다. 아이폰 측면 무음 스위치가 켜져 있으면 Web Audio 는 들리지 않습니다.
- **하이브리드 UI** — 390×844(세로) · 844×390(가로) · 태블릿 · 데스크톱에서 버튼 44px 터치 타깃, safe-area 여백, 겹침 없는 배치를 유지합니다.

## 배포

`main` 브랜치 루트를 GitHub Pages(`legacy` 빌드, `/`)로 서빙합니다. 파일을 고치고 `git push` 하면 1분 이내 반영됩니다.

```bash
git add . && git commit -m "update" && git push
```

## 소스 빌드

```bash
python3 ../chronoquant/build.py          # → downloads/ChronoQuant_3D.html
python3 ../resonance_sand/build.py       # → downloads/Resonance_Sand.html
```

빌드 결과를 `chronoquant/index.html`, `resonance-sand/index.html` 로 복사하면 배포본과 같아집니다.
City Racing·Crimson Blade 는 단일 파일을 직접 수정합니다.

## 검증 도구

| 스크립트 | 내용 |
|---|---|
| `ui_probe.py` | 6개 페이지 × 4개 뷰포트 레이아웃 프로브(겹침·화면밖·터치 타깃·오버플로) |
| `play_probe.py` | 게임 플레이 중 HUD/터치 컨트롤 프로브 |
| `verify_labs.py` | 최종 7개 페이지 검사(설명서 열기/닫기, AudioContext running, 레이아웃) |

---

Built with Pickle.
