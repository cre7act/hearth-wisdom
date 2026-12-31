# Hearth Wisdom

*Wisdom for living in a money-driven world.*

Hearth Wisdom 블로그의 워드프레스 테마와 샘플 글입니다. Twenty Twenty-Five의 차일드 테마입니다.

## 내 PC에서 보기 (로컬 미리보기)

필요한 것은 **Node.js 20.18 이상**(nodejs.org → LTS)과 **Git**뿐입니다. PHP, MySQL, XAMPP는 필요 없습니다.

```bash
git clone https://github.com/cre7act/hearth-wisdom.git
cd hearth-wisdom
npm install
npm run dev
```

브라우저에서 **http://127.0.0.1:9400** 을 엽니다. 테마가 켜진 상태로, 영문 글 3편(일러스트 포함)이 들어간 워드프레스가 뜹니다. 처음 실행할 때는 워드프레스를 내려받느라 1분쯤 걸립니다.

- `admin`(비밀번호 `password`)으로 로그인된 상태라 `/wp-admin`도 바로 열립니다.
- `theme/hearth-wisdom/` 안의 파일(CSS, 템플릿, 패턴)을 고치고 **브라우저를 새로고침**하면 바로 반영됩니다.
- 끄기는 `Ctrl + C`. `npm run dev`는 매번 깨끗한 사이트로 시작하므로, 로컬에서 쓴 글은 남지 않습니다.

## 디자인 바로 보기 (고정 링크)

- **main**: https://cre7act.github.io/hearth-wisdom/ — 글 목록 → 글 화면. 폰·PC 어디서나, 로그인 없이.
- **PR**: https://cre7act.github.io/hearth-wisdom/pr-<번호>/ — PR을 열면 이 링크가 댓글로 달립니다. 푸시하면 1~2분 뒤 갱신.
- `articles/`의 완성 페이지를 그대로 올립니다 (`tools/build_site.py` → `.github/workflows/pages.yml` → `gh-pages` 브랜치).
- 처음 한 번: **Settings → Pages → Source: Deploy from a branch → `gh-pages` / (root) → Save**.

## 폰에서 보기 (PR 미리보기 · 워드프레스)

PR을 열면 설명란에 **Preview** 버튼이 자동으로 생깁니다. 누르면 그 브랜치의 테마와 샘플 글이 들어간 워드프레스가 브라우저에서 바로 열립니다. 설치할 것은 없습니다.

`main`의 최신 상태는 아래 링크로 언제든 볼 수 있습니다.
`https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/cre7act/hearth-wisdom/main/playground/blueprint.json`

## 작업 흐름

```
브랜치 → PR → [Preview] 폰 확인 / npm run dev PC 확인 → Soon이 병합 → deploy가 theme/만 호스팅에 업로드
```

- 깃으로 오가는 건 **테마**뿐입니다. 실제 글은 호스팅 워드프레스의 데이터베이스에 있습니다. 글은 Claude가 초안을 쓰고, Soon이 파일럿 리모컨에서 승인한 뒤 발행합니다.
- `main` 병합은 Soon만 합니다.

### 발행 승인 표 (`articles/status.json`)

- 리모컨에서 Soon이 Go · 컨펌한 글을 옮겨 적은 표입니다. 디자인 미리보기 목록에 글마다 **발행 승인 · 확인 대기 · 확인 요청 전** 표시가 붙습니다.
- 승인할 때 독자가 읽는 부분(본문 글자 · 그림 · 그림 설명)의 지문을 함께 저장합니다. 승인 뒤 본문이나 그림이 바뀌면 **다시 확인 필요**로 바뀌고 `check_articles.py`가 오류로 알려 줍니다. 공유 설명(`<head>`) · 스타일만 바뀐 것은 승인을 유지합니다.
- 기록: `python3 tools/approval.py articles --stamp 01-talents-en.html Go 2026-12-23 "seedtime-publish-1 d5"` · 보기: `python3 tools/approval.py articles`
- 호스팅에 올릴 때는 **발행 승인** 표시가 있는 글만 올립니다.

## 폴더 구성

```
theme/hearth-wisdom/     테마 (호스팅에 올라가는 유일한 폴더)
  theme.json             토큰: 컬러·폰트·폭 (본문 800px / 넓은 요소 900px)
  style.css              다크모드 + 레이아웃 v2 + 글자 크기 v3 + 글 컴포넌트 (hw- 접두사)
  templates/single.html  어두운 상단 띠 → 대표 이미지 → 시리즈 카드 → 리드(요약) → 본문
  patterns/              글 컴포넌트 (성경 인용, 개념 박스, 세 갈래 카드, 스펙트럼, 교훈 …)
articles/                완성된 아티클 페이지 (디자인 미리보기 · 샘플 글의 원본) + img/
content/                 articles/에서 만든 샘플 글 (블록 마크업, 이미지, posts.json)
playground/
  import.php             content/를 새 워드프레스에 넣는 스크립트 (로컬·PR 미리보기 공용)
  local.json             npm run dev 설정
  blueprint.json         main 미리보기 링크 설정
tools/                   생성 스크립트 (Python)
  blocks.py              컴포넌트별 블록 마크업
  build.py               패턴 다시 만들기:    python3 tools/build.py theme/hearth-wisdom
  convert.py             아티클 → 샘플 글:    python3 tools/convert.py articles content
  build_site.py          디자인 미리보기:      python3 tools/build_site.py articles _site
  make_blueprint.py      미리보기 설정:        python3 tools/make_blueprint.py cre7act/hearth-wisdom main > playground/blueprint.json
.github/workflows/
  pages.yml              디자인 미리보기 고정 링크 (main · PR별)
  preview.yml            PR마다 Preview 버튼 (워드프레스)
  deploy.yml             병합 후 호스팅에 테마 업로드 (호스팅 생기기 전까지 꺼둠)
```

컴포넌트는 `tools/blocks.py`에서 고치고 `build.py`와 `convert.py`를 다시 돌립니다. 그래야 패턴과 글이 어긋나지 않습니다.

## 호스팅이 생기면 (한 번만)

1. 호스팅에 워드프레스를 설치하고, Twenty Twenty-Five가 있는지 확인합니다(워드프레스 6.7 이상 기본 포함).
2. 저장소 **Settings → Secrets and variables → Actions**에 등록합니다.
   - **Secrets**: `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD`, `FTP_THEME_DIR` (예: `/public_html/wp-content/themes/hearth-wisdom/`, 끝에 `/` 필수)
   - **Variables**: `DEPLOY_ENABLED` = `true`, `FTP_PROTOCOL` = `ftps` (안 되면 `ftp`)
3. **Actions → Deploy theme to hosting → Run workflow**로 첫 업로드 후, 워드프레스에서 테마를 활성화합니다.

## 라이선스
테마 코드: GPL v2 or later · 폰트: SIL Open Font License (`theme/hearth-wisdom/assets/fonts/LICENSE-*.txt`)
