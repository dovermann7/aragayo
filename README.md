# aragayo.com — Observatory Library

우주론·양자역학·위상수학·공간대수학과 문학·철학·역사를 연결하는 한/영 병행 개인 브랜드 사이트 프로젝트입니다.

## 주요 특징
- **라이트 모드 기본 (Observatory Library)** + 다크 모드 전환 지원
- **한/영 병행 (Bilingual KO/EN)**: `/ko/`, `/en/` 경로 및 번역 쌍(`pair`) 자동 전환
- **Obsidian + Git 자동 발행**: `vault/` 폴더를 Obsidian 보관함으로 열어 집필 → Git Push 시 자동 빌드·배포
- **수식 & 학술 독서 경험**: KaTeX 수식(`$...$`, `$$...$$`), Tufte 스타일 사이드노트(`[^1]`), `[[위키링크]]`, 자동 백링크, 호버 프리뷰
- **인터랙티브 지식 그래프 & 아틀라스 랩**: `/graph` 지식 연결망, `/atlas` 공간대수학 로터·위상수학 토러스 실험실 및 교차 연표

## 로컬 실행 방법

```powershell
# 1) 사이트 빌드 + 로컬 미리보기 서버 실행 (http://127.0.0.1:4321)
python build.py --serve

# 2) 빌드만 실행 (dist/ 생성)
python build.py
```

## Obsidian에서 집필하기
1. Obsidian에서 **다른 보관함 열기(Open folder as vault)** → 이 프로젝트의 `vault/` 폴더를 선택합니다.
2. 새 글은 아래 경로에 작성합니다 (`vault/_templates/` 템플릿 참고):
   - 한국어 에세이: `vault/essays/ko/`
   - 영문 에세이: `vault/essays/en/`
   - 한국어 지식 가든: `vault/garden/ko/`
   - 영문 지식 가든: `vault/garden/en/`
3. 한/영 번역 글은 frontmatter의 `pair:` 값을 동일하게 맞추면 상단 언어 버튼(`EN`/`한국어`)이 해당 번역 글로 바로 연결됩니다.
4. 집필이 끝나면 터미널에서 `.\publish.ps1 "새 글 발행"`을 실행해 Git으로 푸시합니다.

## 배포 및 추후 `aragayo.com` 도메인 연결
- **GitHub Pages**: 이 저장소를 GitHub에 푸시하고 `Settings → Pages → Source: GitHub Actions`를 선택하면 `.github/workflows/deploy.yml`이 자동 배포합니다.
- **Cloudflare Pages**: 저장소를 연결하고 Build command에 `python3 build.py`, Build output directory에 `dist`를 입력하면 무료로 배포됩니다.
- 추후 `aragayo.com` 도메인을 구매하시면 Cloudflare Pages 또는 GitHub Pages의 Custom Domain에 `aragayo.com`을 추가하기만 하면 됩니다.
