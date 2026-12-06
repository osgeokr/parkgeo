# ParkGeo

Source of [parkgeo.org](https://parkgeo.org), an independent, non-commercial publication on technology
for protected area management. The site is built with Hugo and published in English.

- `content/posts/`: articles
- `analysis/`: data and code behind the articles
- `layouts/`, `static/`, `i18n/`, `hugo.toml`: the site

Text may be quoted with attribution and a link to the original article.
Corrections and questions: contact@parkgeo.org

---

## 작업 메모 (편집자용)

영어로만 발행합니다. 같은 주제의 한국어 글은 개인 블로그(foss4g.tistory.com)에, 스페인어 글은 ParkLab DR(parklabdr.org)에 따로 정리합니다.

### 폴더 구성

- `hugo.toml`: 사이트 설정 (분류, 뉴스 사이트맵)
- `content/posts/`: 기사. 한 기사당 `이름.md` 한 파일
- `content/about.md`, `content/editorial-policy.md`: 소개, 편집 원칙
- `layouts/`: 화면 서식 (첫 화면, 기사, 목록, 뉴스 사이트맵, 본문 그림)
- `i18n/en.toml`: 메뉴와 화면 문구
- `static/css/style.css`: 디자인
- `static/images/연도/월/`: 기사 그림
- `archetypes/posts.md`: 새 기사 기본 서식
- `analysis/주제/`: 기사에 쓴 자료, 그림 스크립트, 노트북 (사이트 빌드에는 쓰이지 않음)

### 미리 보기

Hugo 0.158 이상 설치 후 이 폴더에서 실행합니다.

```
hugo server
```

브라우저에서 http://localhost:1313 을 엽니다.

### 새 기사 쓰기

```
hugo new posts/my-article.md
```

1. 생성된 파일의 title, summary, categories를 채우고 본문을 작성
2. 그림은 `static/images/연도/월/`에 넣고 `image:`에 경로를 적음
3. 차트처럼 잘리면 안 되는 그림은 `imageFit: "contain"`을 함께 적음
4. 본문 그림은 `![대체 텍스트](/images/.../name.png "그림 설명")` 형식
5. `draft: true` 줄을 지우면 발행 대상이 됨

분류 값은 `geospatial`, `opensource`, `fieldtech`, `policy` 가운데 고릅니다.

### 배포 (Cloudflare Pages)

- 빌드 명령: `hugo --gc --minify`
- 출력 폴더: `public`
- 환경 변수: `HUGO_VERSION` 을 0.158 이상으로 지정
