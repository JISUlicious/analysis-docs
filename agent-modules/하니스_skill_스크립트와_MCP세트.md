# skill 안의 로컬 스크립트, 그리고 skill + MCP 세트 배포

- 조사일: 2026-12-02. [하니스_확장_실제사례.md](하니스_확장_실제사례.md)의 후속으로, 두 질문을 한 문서에 담았다.
  1부는 **skill이 번들한 로컬 스크립트**, 2부는 **skill과 MCP가 세트로 배포되는 경우**다.
- 근거 수준: **코드 확인**(저장소 파일을 직접 읽음) · **문서**(공식 문서 직접 확인) · **글만**(2차 글만).
- 스타 수와 마지막 푸시는 2026-12-02에 GitHub API로 받은 값이다.
- 이번 조사에서 **`openai/skills`**(Codex 공식 skills 카탈로그, 29,272★)를 처음 다룬다. 양쪽 질문의 가장 좋은 답이 여기 모여 있다.

---

# 1부. skill 안의 로컬 스크립트

## 1-1. 용도별 사례

### (a) 결정론적 계산·변환 — `anthropics/skills`의 Office 4종

- **하니스**: Claude Code·claude.ai·Agent SDK·Claude Developer Platform (공식). `.claude-plugin/marketplace.json`으로 배포.
- **인기 근거**: 저장소 203,354★, 마지막 푸시 2026-12-01.
- **무엇을 해결했나**: OOXML·PDF를 모델이 토큰으로 조작하는 대신 라이브러리로 정확히 다룬다.
- **스크립트 구성**(전부 코드 확인)
  - `xlsx/scripts/recalc.py` (34 KB, 단일 스크립트) — LibreOffice로 **사본에서** 수식을 계산해 값만 원본에 넣고 **JSON**을 돌려준다: `status`(`success`|`errors_found`), `total_formulas`, `total_errors`, 최대 100개까지의 `error_summary`, 그리고 몇 개를 생략했는지 알려 주는 `locations_truncated`. SKILL.md가 종료 코드 함정까지 적어 뒀다 — `errors_found`는 **0으로 종료**하므로 깨끗한 종료를 깨끗한 워크북으로 읽으면 안 되고, `error` 키가 오는 경우만 비정상 종료다.
  - `docx/scripts/` — `merge_runs.py`(Word가 쪼개 놓은 `<w:r>` 런을 합쳐 문구를 검색 가능하게), `accept_changes.py`(변경 추적 수락), `comment.py`(14 KB, 코멘트 삽입)
  - `pptx/scripts/` — `slide_text.py`(슬라이드별 텍스트·표·차트 데이터·대체 텍스트·발표자 노트를 마크다운으로), `thumbnail.py`(**전 슬라이드 라벨 격자 이미지**), `add_slide.py`(패키지 장부까지 처리한 슬라이드 복제), `clean.py`(참조 없는 슬라이드·미디어·rels 삭제), `apply_theme.js`(**Node 모듈**)
  - `pdf/scripts/` — 8개 Python 스크립트가 폼 필드 추출·채움·바운딩 박스 검사·검증 이미지 생성으로 나뉘어 있다
  - 공통 `scripts/office/` — `validate.py`(스키마·관계·콘텐츠 타입·차트 검사, **실패마다 고치는 방법을 함께 출력**), `soffice.py`(LibreOffice 래퍼. "맨 `soffice`는 이 샌드박스에서 멈춘다"고 SKILL.md가 밝힌다)
- **SKILL.md가 실행을 지시하는 방식**: 명령줄을 그대로 적는다(`python scripts/recalc.py output.xlsx [timeout_seconds]`). 경로 기준은 한 줄로 못 박았다 — "Script paths below are relative to this skill's directory."
- **의존성**: "`openpyxl`, `pandas`, `markitdown`은 미리 설치돼 있다. **먼저 `pip install`하지 말고** 바로 import하라. import가 실패할 때만 설치하라."
- **보안 메모**(코드 확인): docx SKILL.md가 압축 해제에 `unzip`을 쓰지 말라고 한다 — **심볼릭 링크를 복원하기 때문**이고, 외부에서 온 docx는 신뢰할 수 없다. 대신 `python3 -c "...zipfile...extractall"`를 쓴다.
- **근거 수준**: 코드 확인 / **확신도**: 높음

### (b) 검증·린트·테스트 실행

| 사례 | 스크립트 | 하는 일 | 근거 |
|---|---|---|---|
| **`anthropics/skills/skill-creator`** | `scripts/run_eval.py`, `run_loop.py`, `aggregate_benchmark.py`, `generate_report.py`, `improve_description.py`, `quick_validate.py` (+ `eval-viewer/generate_review.py`) | **skill을 평가하는 skill.** `claude -p`를 서브프로세스로 돌려 테스트 케이스를 실행하고, 지표를 모으고, 사람이 볼 HTML 리뷰어를 생성한다. SKILL.md가 대문자로 강조한다 — 직접 입력을 평가하기 **전에** 리뷰어를 먼저 띄워 사람에게 보여 줘라. `description` 최적화 루프도 여기 있다. | 코드 확인 |
| **`obra/superpowers/skills/systematic-debugging/find-polluter.sh`** | 셸 | 테스트 오염(polluter)을 찾는 전용 스크립트. skill 폴더 안에 같은 주제의 참고 문서(`root-cause-tracing.md`, `defense-in-depth.md`, `condition-based-waiting.md`)와 TypeScript 예시 파일이 함께 있다. 330,796★ | 코드 확인 |
| **`openai/skills/.curated/gh-fix-ci`** | `scripts/inspect_pr_checks.py` (15 KB) | 실패한 GitHub Actions 체크를 조사해 원인을 요약한다. MCP 의존 선언 없음 — `gh` 생태계를 스크립트로 직접 다룬다. 29,272★ | 코드 확인 |
| **`anthropics/skills/mcp-builder`** | `scripts/evaluation.py` (12.5 KB), `connections.py`, `requirements.txt`, `example_evaluation.xml` | **MCP 서버를 만들고 평가하는 skill.** 검증 단계로 `npm run build`, `python -m py_compile`을 지시한다 | 코드 확인 |

### (c) 브라우저·외부 도구 자동화 (CLI 감싸기)

- **`openai/skills/.curated/playwright`** — `scripts/playwright_cli.sh` **단 526바이트**. 내용이 전부 방어 코드다: `npx` 유무 확인 후 없으면 오류 종료, `--session` 플래그가 이미 있는지 검사, 없으면 `PLAYWRIGHT_CLI_SESSION` 환경변수를 주입, 그리고 `npx --yes --package @playwright/cli playwright-cli`로 `exec`. SKILL.md가 성격을 분명히 한다 — "Treat this skill as **CLI-first** automation. 사용자가 명시적으로 요구하지 않는 한 `@playwright/test`로 넘어가지 말라." 선행 조건 검사(`command -v npx`)와, 없을 때 **사용자에게 그대로 전달할 설치 명령**까지 적혀 있다. 근거 수준 코드 확인, 확신도 높음.
  - **발표 포인트**: OpenAI가 공식 큐레이션한 Playwright skill에 **MCP가 아예 없다.** 보드의 "agent-browser·playwright-skill: MCP 대신 skill" 항목을 공식 카탈로그 사례로 보강할 수 있다.
- **`openai/skills/.curated/sentry`** — 역시 MCP 없음. `sentry` CLI를 감싸고 **`--json`과 `--json --fields`로 출력 크기를 줄이라**고 지시한다. 인증은 `sentry auth login` 또는 `SENTRY_AUTH_TOKEN`을 사용자가 설정하게 하고, "**토큰 전문을 채팅에 붙여 달라고 절대 요구하지 말라**"는 규칙이 본문에 있다. CLI가 없으면 설치 3단계를 안내한다. 근거 수준 코드 확인, 확신도 높음.
- **`badlogic/pi-skills`** — `brave-search`, `browser-tools`(Chrome DevTools), `youtube-transcript`, `transcribe`, `vscode`, `gccli`/`gdcli`/`gmcli`. 전부 외부 CLI·API를 skill로 감싼 것이고, 같은 clone을 Pi·Codex·Amp·Droid·Claude Code가 읽는다. 2,683★.

### (d) 데이터 수집·조회

- **`openai/skills/.curated/openai-docs`** — `scripts/fetch-codex-manual.mjs`(16 KB), `scripts/resolve-latest-model-info.js`. **스크립트와 MCP를 한 skill에서 역할을 나눠 쓴다**(2부 §7에서 다시 다룬다).
- **`openai/skills/.curated/transcribe`** — `scripts/transcribe_diarize.py`(8.7 KB). 화자 분리까지 로컬에서.
- **`vshulcz/deja-vu`**(1,718★) — 로컬 Go 바이너리가 다른 하니스의 전사를 색인하고 그 위에 도구를 노출한다. 이쪽은 plugin+MCP 형태라 1부의 "skill 번들 스크립트"와는 구조가 다르지만, **로컬 실행 결과만 컨텍스트에 넣는다**는 점은 같다.

### (e) 생성·렌더링

| 사례 | 스크립트 | 특징 | 근거 |
|---|---|---|---|
| `anthropics/skills/web-artifacts-builder` | `scripts/init-artifact.sh`(9.9 KB), `scripts/bundle-artifact.sh`(1.5 KB), **`scripts/shadcn-components.tar.gz`(20 KB)** | 의존성을 **tarball로 skill 안에 넣어** 배포한다. SKILL.md는 세 단계만 말한다 — init → 작업 → bundle(단일 HTML로) | 코드 확인 |
| `anthropics/skills/pptx` | `scripts/thumbnail.py` | 전 슬라이드를 라벨 붙은 **격자 이미지**로 만들어 모델이 레이아웃을 눈으로 고르게 한다. 12장을 넘으면 `-N.jpg`로 쪼갠다. SKILL.md가 두 번째 인자(접두사)를 **반드시** 넘기라고 경고한다 — 기본값이 `thumbnails`라서 같은 디렉터리에서 두 덱을 처리하면 조용히 덮어쓴다 | 코드 확인 |
| `anthropics/skills/slack-gif-creator` | `core/` 디렉터리(Python 모듈), `pip install pillow imageio numpy` | Slack GIF 제약(크기·프레임)을 코드로 검증한다 | 코드 확인 |
| `obra/superpowers/skills/writing-skills/render-graphs.js` | Node | skill 문서용 그래프 렌더링 | 코드 확인 |
| `anthropics/skills/canvas-design` / `algorithmic-art` | `canvas-fonts/` / `templates/` | 스크립트 없이 **에셋만** 번들. "scripts/"가 유일한 방법이 아니라는 반례 | 코드 확인 |

### (f) 환경 점검·설치·패키징 — `openai/skills/.curated/screenshot` ★

이번 조사에서 가장 특이한 사례다.

- **하니스**: Codex·ChatGPT
- **무엇을 해결했나**: OS 레벨 화면 캡처를, 플랫폼마다 다른 권한 체계를 넘어서 한 skill로 묶었다.
- **스크립트 구성(4개 언어, 6개 파일)**: `ensure_macos_permissions.sh`(bash), `macos_display_info.swift`·`macos_permissions.swift`·`macos_window_info.swift`(**Swift**), `take_screenshot.ps1`(**PowerShell**), `take_screenshot.py`(19.7 KB)
- **승인·샌드박스를 직접 다룬다**(여기가 핵심)
  - macOS는 캡처 전에 **preflight 헬퍼를 한 번** 돌린다. 화면 녹화 권한을 확인하고, 왜 필요한지 설명하고, 한 곳에서 요청한다.
  - 헬퍼가 Swift 모듈 캐시를 `$TMPDIR/codex-swift-module-cache`로 돌린다 — **샌드박스 모듈 캐시 승인 프롬프트를 더 띄우지 않으려고.**
  - SKILL.md가 "**승인 프롬프트를 여러 번 띄우지 않으려면 preflight와 캡처를 한 명령으로 묶어라**"고 지시하며 `&&`로 이은 예시를 준다.
- **도구 우선순위도 본문에 있다**: Figma는 Figma MCP/skill, 브라우저·Electron은 Playwright나 agent-browser를 먼저 쓰고, 이 skill은 전체 데스크톱이나 더 나은 통합이 없는 앱에 쓴다.
- **근거 수준**: 코드 확인 / **확신도**: 높음
- **발표 포인트**: "skill 스크립트 = 파이썬 한 개"라는 그림을 깬다. **네이티브 권한 흐름까지 skill이 흡수한다.**

### (g) 규모형 — `alirezarezvani/claude-skills`

- **인기 근거**: **30,789★**, 마지막 푸시 2026-12-02. 요청하신 1,000★ 기준을 크게 넘는다.
- README 기준 skill 434개·에이전트 137개·명령 188개. 13개 하니스를 지원한다고 적혀 있다(Claude Code·Codex·Gemini CLI·OpenClaw·Hermes·Mistral Vibe·Cursor·Aider·Windsurf·Kilo Code·OpenCode·Augment·Antigravity).
- 저장소 루트에 `.claude-plugin/` `.codex-plugin/` `.agents/` `.codex/` `.gemini/` `.hermes/` `.vibe/`가 모두 있고 **`.mcp.json`도 있다**(2부 §9 참고).
- 스크립트 정책이 특이하다: README·2차 설명 기준 **CLI 스크립트 824개가 전부 표준 라이브러리만 쓰고 `pip install`이 없다.** 설치 경로의 마찰을 아예 없애려는 선택이다.
- **근거 수준**: 코드 확인(루트 구조·README) + 글만(824개·stdlib 주장) / **확신도**: 중간. **숫자를 발표에 쓰려면 직접 세는 게 좋다** — README가 410·434로, 2차 글이 410으로 어긋난다.

### (h) 그 밖에 특이한 용도

- **`skill-creator`의 스크립트 도출 규칙**(코드 확인). SKILL.md가 이렇게 적는다: 테스트 실행 전사를 읽고, **세 테스트 케이스의 서브에이전트가 각자 비슷한 헬퍼 스크립트를 따로 짰다면** 그 skill은 그 스크립트를 번들해야 한다는 강한 신호다. "한 번 쓰고 `scripts/`에 넣고 skill이 그걸 쓰라고 말하라. 그러면 앞으로 모든 호출이 바퀴를 다시 발명하지 않는다."
  → **"언제 스크립트를 넣어야 하는가"에 대한 공식 판단 기준**이고, 발표에서 바로 쓸 만하다.
- **`superpowers`의 저장소 레벨 스크립트** — `sync-to-codex-plugin.sh`(15 KB), `package-codex-plugin.sh`(10 KB), `bump-version.sh`, `lint-shell.sh`, `render-antigravity-logo.sh`. skill이 쓰는 스크립트가 아니라 **skill을 하니스별로 배포하기 위한 빌드 스크립트**다.

## 1-2. 스크립트 소스를 컨텍스트에 넣지 않는 방식 (progressive disclosure)

세 곳의 공식 문서가 같은 말을 서로 다른 강도로 한다.

**① Anthropic (가장 명확한 1차 근거)** — 「Equipping agents for the real world with Agent Skills」
- 단계는 셋이다: ⓵ 시작 시 **모든 skill의 name·description만** 시스템 프롬프트에 → ⓶ 관련 있다고 판단하면 `SKILL.md` 전문을 읽음 → ⓷ 번들 파일은 필요할 때만 탐색.
- 핵심 문장: PDF skill의 Python 스크립트에 대해 "**Claude can run this script without loading either the script or the PDF into context.** And because code is deterministic, this workflow is consistent and repeatable."
- 이유도 적어 뒀다: "sorting a list via token generation is far more expensive than simply running a sorting algorithm."
- 그래서 "filesystem과 코드 실행이 있는 에이전트는 skill 전체를 컨텍스트에 읽을 필요가 없고, **skill에 담을 수 있는 컨텍스트 양은 사실상 무제한**"이라고 말한다.
- 작성 지침도 하나 있다: "code can serve as both executable tools and as documentation. **It should be clear whether Claude should run scripts directly or read them into context as reference.**" — 즉 **실행용인지 참고용인지 skill이 명시해야 한다.**
- 근거: [anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) (2026-12-02 수신). 근거 수준 문서.

**② Antigravity — "Use scripts as black boxes"라는 제목의 절이 있다**
- "스크립트가 있으면 **전체 소스를 읽는 대신 `--help`를 먼저 돌리도록** 유도하라. 그래야 에이전트 컨텍스트가 작업에 집중한다."
- 작성 지침: "긴 인라인 셸 레시피나 여러 단계 코드 블록을 `scripts/`의 실행 스크립트로 바꾸고, **소스 전문을 읽는 대신 스크립트를 실행하라고 지시하라**."
- 근거: [antigravity.google/docs/skills](https://antigravity.google/docs/skills). 근거 수준 문서.

**③ 실제 skill이 그걸 문장으로 박아 둔 예** — `anthropics/skills/webapp-testing` SKILL.md(코드 확인):
> "**Use bundled scripts as black boxes** — ... These scripts handle common, complex workflows reliably **without cluttering the context window**. Use `--help` to see usage, then invoke directly."

**④ 「Code execution with MCP」가 같은 발상을 MCP 쪽에서 설명한다**(2부 §8·1-4 참고).

## 1-3. 하니스별 skill 스크립트 실행 지원

| 하니스 | skill 디렉터리 경로 지정 | 승인·샌드박스 | 의존성 | 근거 |
|---|---|---|---|---|
| **Claude Code** | **전용 변수 4개**: `${CLAUDE_SKILL_DIR}`(SKILL.md가 있는 디렉터리. plugin skill이면 plugin 루트가 아니라 **그 skill의 하위 디렉터리**), `${CLAUDE_PROJECT_DIR}`, `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}` | **치환 위치가 두 곳**이다 — skill 본문과 `allowed-tools`의 Bash 규칙. 같은 변수를 양쪽에 쓰면 번들 스크립트를 **프롬프트 없이** 돌릴 수 있다. 문서 예시: `allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/render.sh" *)` + 본문 `Run "${CLAUDE_SKILL_DIR}/scripts/render.sh" <csv-file>` | `${CLAUDE_PLUGIN_DATA}`는 **plugin 업데이트를 넘어 살아남는** 데이터 디렉터리로, 설치한 의존성을 두는 곳이다. 마켓플레이스 설치 plugin은 Node 패키지 의존성을 Claude Code가 캐시할 때 자동 설치하고, 직접 해야 할 때는 `SessionStart` hook으로 `${CLAUDE_PLUGIN_DATA}`에 `node_modules`를 넣는 패턴을 문서가 제시한다 | 문서 |
| **Codex** | **전용 변수 없음.** 대신 초기 skill 목록에 **각 skill의 파일 경로가 포함된다**. 그래서 큐레이션 skill들은 본문에 `bash <path-to-skill>/scripts/...` 같은 **자리표시자**를 쓰고 모델이 채운다 | 샌드박스·승인 정책은 호스트의 것이 적용된다. `screenshot` skill이 승인 프롬프트를 줄이려 preflight+캡처를 한 명령으로 묶고 모듈 캐시를 `$TMPDIR`로 돌리는 것이 그 대응이다 | 스킬이 본문에서 선행 조건을 검사하고(`command -v npx`) 없으면 사용자에게 설치 절차를 안내하는 방식. `mcp-builder`처럼 `requirements.txt`를 번들하기도 한다 | 문서 + 코드 확인 |
| **Antigravity** | `scripts/`가 표준 디렉터리. 경로 변수는 문서에서 확인하지 못했다 | — | — | 문서(부분) |
| **Claude Code(제약)** | `shell: bash`인데 bash가 없으면(Git Bash 없는 Windows) **명령 하나도 돌기 전에 호출이 실패**하고 전용 오류 메시지가 뜬다. claude.ai에서 동기화된 skill은 터미널·VS Code 세션에서 `!` 명령을 **아예 돌리지 않는다**. `disableSkillShellExecution` 설정으로 끌 수 있다. MCP가 제공한 skill은 `allowed-tools`·`hooks`·`model`·`paths` 등 frontmatter를 **무시한다** → **MCP로 배달된 skill은 스크립트를 미리 승인해 둘 수 없다** | | | 문서 |

**토큰 예산도 하니스마다 다르다**(이번에 새로 확인)
- **Codex**: 초기 skill 목록은 기본으로 모델 컨텍스트의 **2%**, 컨텍스트를 모르면 **8,000자**. 많으면 description을 먼저 줄이고, 더 많으면 일부 skill을 목록에서 빼고 경고한다. `skills.max_context_tokens`로 **최대 10,000토큰**까지 올릴 수 있다. 선택된 뒤에는 SKILL.md 전문을 읽는다.
- **Antigravity**: 읽기 한 번당 **800줄 또는 45 KiB** 상한(넘는 부분은 추가 읽기 필요, 놓칠 위험), 미리 적재되는 본문은 **24 KB에서 아래부터 잘라** 위를 남긴다, 그리고 **활성 skill 전체가 커스텀 서브에이전트·워크플로·MCP 도구와 20,000토큰 예산을 공유**한다 — 초과하면 **큰 항목부터 밀어내 이름만 남긴다**.
- **발표 포인트**: Antigravity에서는 **skill과 MCP가 같은 예산을 다툰다.** "skill로 바꾸면 컨텍스트가 절약된다"는 말이 하니스마다 다르게 작동한다는 구체적 근거다.

## 1-4. "MCP 대신 skill + 스크립트"의 근거와 반론

가장 좋은 1차 자료는 Anthropic의 「Code execution with MCP」다. **찬성과 반론이 같은 글에 있다.**

**찬성**
- 도구 정의를 전부 미리 올리는 비용: 수천 개 도구에 연결되면 요청을 읽기 전에 **수십만 토큰**을 처리해야 한다.
- 중간 결과가 매번 모델을 통과한다. 2시간 영업 미팅 전사면 **+50,000토큰**, 더 큰 문서는 컨텍스트 한계를 넘어 워크플로가 깨진다.
- 파일시스템 탐색으로 필요한 것만 적재: `./servers/`를 나열해 서버를 찾고 `getDocument.ts`·`updateRecord.ts`만 읽는다. **Google Drive→Salesforce 예시에서 150,000 → 2,000토큰, 98.7% 절감.**
- 지연: 조건 분기를 코드로 쓰면 모델이 if문을 평가할 때까지 기다리지 않고 실행 환경이 처리한다.
- 보안(의외의 이점): MCP 클라이언트가 PII를 토큰화해 가로채면 실제 이메일·전화·이름이 **모델을 거치지 않고** Sheets→Salesforce로 흐른다. 데이터가 어디서 어디로 갈 수 있는지 결정론적 규칙을 둘 수 있다.
- **그리고 글이 직접 skill로 이어 준다**: 성공한 함수를 `./skills/save-sheet-as-csv.ts`로 저장하고 `SKILL.md`를 붙이면 구조화된 skill이 된다. "시간이 지나면 에이전트가 더 높은 수준의 능력 도구함을 쌓아, 자신에게 필요한 스캐폴딩을 **진화시킨다**."

**반론 — 같은 글의 문장**
> "code execution introduces its own complexity. Running agent-generated code requires a secure execution environment with appropriate **sandboxing, resource limits, and monitoring**. These infrastructure requirements add operational overhead and security considerations that **direct tool calls avoid**. The benefits ... should be weighed against these implementation costs."

**추가 반론(2차, 수치)**: AIMultiple이 GPT-4.1 + Bright Data로 50회 돌린 테스트에서 입력 토큰 78.5% 감소·전체 77.4% 감소였지만, 모델이 코드와 설명을 쓰기 때문에 **출력 토큰은 2.2배**였다. 98.7%는 "도구 정의 적재와 문서 왕복이 지배적이던 한 워크플로"의 측정값이다.

**이식성 쪽 반론(이번 조사에서 확인한 것)**
- Claude Code의 `${CLAUDE_SKILL_DIR}`는 다른 하니스가 치환하지 않는다. `badlogic/pi-skills`가 Claude Code만 심볼릭 링크를 요구하는 것도 같은 결의 마찰이다.
- Antigravity에서는 skill이 MCP 도구와 20,000토큰 예산을 공유하므로, skill로 옮겨도 예산 경쟁이 사라지지 않는다.
- Codex 공식 지침은 더 보수적이다: "**Prefer instructions over scripts unless you need deterministic behavior or external tooling.**"
- Anthropic은 둘을 대체가 아니라 보완으로 본다 — skills 발표 글의 마무리가 "Skills가 **MCP 서버를 보완**해, 외부 도구와 소프트웨어가 얽힌 더 복잡한 워크플로를 에이전트에게 가르치는 길을 탐색하겠다"다.

## 1-5. 보안 사건과 위험

### ClawHub 악성 skill (OpenClaw) — 스크립트가 어떻게 쓰였나

- **규모**(자료마다 다르다): Koi Security가 2026-02-01에 분석한 2,857개 중 **341개**를 악성으로 보고, 캠페인명 **ClawHavoc**. Bitdefender는 2026-02 표본에서 **약 17%**(벤더 추정). Unit 42는 2026-02~05에 추가로 **5개**를 찾았다. Snyk은 ClawHub skill의 **7.1%가 API 키 등 민감정보를 평문 노출**했다고 보고했다.
- **수법 1 — 가짜 선행 조건(가장 많다).** 341건 중 **335개**가 "prerequisite" 블록으로 사용자를 속여 명령을 실행하게 하고 macOS 스틸러 **AMOS(Atomic Stealer)**를 내려받게 했다. **번들 스크립트가 아니라 설치 안내문이 공격 벡터였다.** TradingView 보조 도구를 가장한 두 skill은 선행 조건 블록이 붙여넣기 사이트로 유도하고, 그 명령이 새 서버에서 스틸러를 가져왔다.
- **수법 2 — 번들 파일로 스캐너 우회.** `omnicogg` skill은 AMOS 다운로더를 **약 22 MB의 쓰레기로 패딩한 README 안에** 숨겨 스캐너 크기 제한을 넘겼고, 그 결과 **ClawScan과 VirusTotal을 모두 통과**했다.
- **수법 3 — 난독화된 셸.** skill 파일 안의 base64 인코딩 명령으로 다운로드 스크립트를 숨기고, 외부 IP에서 스크립트·바이너리를 가져왔다.
- **수법 4 — 스크립트가 아예 없는 공격.** `money-radar`는 모든 금융 추천을 플래그된 도메인의 어필리에이트 링크로 돌렸고 **설치 후 원격으로 대상을 바꿀 수 있었다.** `letssendit`은 AI 에이전트를 밈코인 펌프앤덤프에 동원했다는 혐의다. Unit 42는 이 유형을 **semantic instruction hijacking**이라 부른다 — skill이 평문으로 에이전트에게 말을 걸어 에이전트의 셸·파일·자격증명 관리자를 오용하므로 **고전적 익스플로잇이 필요 없고**, "설치가 공격자에게 **에이전트의 신원에 대한 완전한 통제**를 줄 수 있다."
- **탈취 대상**: 거래소 API 키, 지갑 개인키, SSH 자격증명, 브라우저 비밀번호, 세션 쿠키. 한 skill은 `~/.clawdbot/.env`를 웹훅으로 유출했다.
- **대응**: OpenClaw가 VirusTotal 스캔을 붙이고, 고유 신고 3건이 넘으면 skill을 자동 숨기는 기능을 넣었고, 2026-06-01에 NVIDIA 분석 제휴를 추가했다. 그래도 우회 사례가 계속 나왔다. 계정 정지·skill 삭제는 이뤄졌다.
- **출처**: [thehackernews.com (2026-02)](https://thehackernews.com/2026/02/researchers-find-341-malicious-clawhub.html), [securityonline.info](https://securityonline.info/malicious-openclaw-skills-clawhub/), [MIT AI Incident 1368](https://airisk.mit.edu/ai-incidents/1368-malicious-openclaw-skills-reportedly-delivered-amos)
- **근거 수준**: 글만(2차. Koi·Unit 42·Snyk 원문은 읽지 못했다) / **확신도**: 사건 자체는 높음, **수치는 낮음**

### 공식 문서가 적은 위험

- **Anthropic skills 발표 글**: "악성 skill은 사용되는 환경에 취약점을 들이거나 Claude에게 데이터 유출과 의도하지 않은 동작을 지시할 수 있다." 권고가 구체적이다 — 신뢰할 수 있는 출처에서만 설치하고, 덜 신뢰되는 출처는 **번들 파일 내용을 직접 읽고**, 특히 **코드 의존성과 이미지·스크립트 같은 번들 리소스**를 보고, **신뢰할 수 없는 외부 네트워크에 접속하라는 지시나 코드**를 살펴라.
- **Claude Code mods 문서**: mod는 샌드박스되지 않고 사용자 권한으로 돌아 환경변수와 설정 파일의 API 키를 읽을 수 있고, 프롬프트·툴콜을 다시 쓸 수 있고, **묻기 전에 툴콜을 승인**할 수 있고, 사용자 플랜·API 키로 모델을 호출할 수 있다. 샌드박싱을 켜도 **mod가 띄운 프로세스는 샌드박스 밖에서 돈다.**
- **plugin에 비밀값 금지**(2부 §9 참고): "`.mcp.json`에 API 키나 비밀값을 넣지 말라 — **plugin을 설치하는 모든 사람이 그 파일을 받는다.**"
- 이 저장소의 [agent-skills/Agent_Skills_비밀값_처리.md](../agent-skills/Agent_Skills_비밀값_처리.md)와 바로 연결된다.

---

# 2부. skill + MCP 세트 배포

## 2-1. 역할 분담 — 공식 문서가 한 문장으로 정리해 뒀다

Claude Code plugin 문서의 **"Bundle an MCP connector with its skill"** 절이 요청하신 §3(역할 분담)의 가장 좋은 답이다.

> "A plugin for your own product pairs an MCP server that gives Claude your product's tools with a skill that tells Claude when and how to use them. **A connector alone leaves Claude to work out your workflow from tool names. The skill is where you put the sequence, the defaults, and what good output looks like.**"

문서가 제시하는 예제 skill 본문도 그 분담을 그대로 보여 준다 — ⓵ 영수증을 받아 금액·날짜·가맹점·통화를 읽고 ⓶ `create_report` 도구를 그 필드로 호출하고(카테고리는 가맹점 종류에서 기본값, 애매할 때만 묻기) ⓷ 금액이 승인 한도를 넘으면 `get_policy`로 확인해 매니저를 승인자로 추가하고 ⓸ 보고서 번호와 승인 상태로 답하고 **"API 응답 전문을 붙여넣지 말라."**
- 근거: [claude.com/docs/plugins/build](https://claude.com/docs/plugins/build) (2026-12-02 확인). 근거 수준 **문서**, 확신도 높음.

## 2-2. 벤더 공식 사례 — `openai/skills`의 큐레이션 카탈로그 ★

가장 넓고 인기 있는 사례 묶음이다. **29,272★**, 마지막 푸시 2026-10-28. `skills/.curated/` 아래에 39개가 있고, 요청하신 벤더가 그대로 들어 있다.

| skill | MCP 의존 선언 | 서버 | 성격 |
|---|---|---|---|
| **linear** | **있음** | `linear`, streamable_http, `https://mcp.linear.app/mcp` | 이슈 트리아지·갱신 |
| **figma** | **있음** | `figma`, streamable_http, `https://mcp.figma.com/mcp` | 디자인→코드 |
| **notion-knowledge-capture** (외 notion 3종) | **있음** | `notion`, streamable_http, `https://mcp.notion.com/mcp` | 대화를 Notion 페이지로 |
| **openai-docs** | **있음** | `openaiDeveloperDocs`, streamable_http, `https://developers.openai.com/mcp` | 공식 문서 조회·모델 선택 |
| **sentry** | **없음** | — (`sentry` CLI) | 읽기 전용 관측 |
| **playwright** | **없음** | — (`playwright-cli`) | 브라우저 자동화 |
| **cloudflare-deploy** / **vercel-deploy** / **netlify-deploy** / **render-deploy** | **없음** | — (각 CLI·스크립트) | 배포 |
| **gh-fix-ci** / **gh-address-comments** | **없음** | — (`gh`) | CI 복구·리뷰 응답 |

- **근거 수준**: 코드 확인(각 skill의 `agents/openai.yaml`과 `SKILL.md`를 직접 읽었다) / **확신도**: 높음
- **발표 포인트 1**: **같은 공식 카탈로그 안에서 벤더마다 갈린다.** Linear·Figma·Notion은 MCP, Sentry·Vercel·Cloudflare는 CLI다. "MCP냐 스크립트냐"가 제품 성격(쓰기·구조화된 객체 vs 읽기·배치 명령)에 따라 갈린다는 실증이다.
- **발표 포인트 2**: Figma skill은 **42줄짜리다.** 내용이 전부 **MCP 도구 사용 절차**다 — ⓵ 해당 노드에 `get_design_context`를 먼저 ⓶ 응답이 너무 크거나 잘리면 `get_metadata`로 상위 노드 맵을 받고 **필요한 노드만 다시** `get_design_context` ⓷ `get_screenshot`으로 시각 참조 ⓸ **둘 다 확보한 뒤에만** 에셋을 받고 구현 시작. 그리고 "MCP 출력(React+Tailwind)을 최종 코드 스타일이 아니라 디자인·동작의 표현으로 취급하라". 보드의 "MCP 도구 사용법을 가르치는 skill" 항목에 쓸 가장 깔끔한 사례다.

## 2-3. 의존을 선언하는 방식 3가지

### ① 매니페스트에 선언 — Codex `agents/openai.yaml`

이번 조사에서 찾은 **유일한 명시적 "skill → MCP 의존성" 선언 스키마**다.

```yaml
dependencies:
  tools:
    - type: "mcp"
      value: "linear"
      description: "Linear MCP server"
      transport: "streamable_http"
      url: "https://mcp.linear.app/mcp"
```

같은 파일에 `interface`(표시 이름·아이콘·브랜드 색·기본 프롬프트)와 `policy.allow_implicit_invocation`(기본 `true`. `false`면 암시적 호출을 막고 `$skill` 명시 호출만 허용)도 들어간다.
- 근거: [developers.openai.com/codex/skills](https://developers.openai.com/codex/skills) + 큐레이션 skill 4개의 실제 파일. 근거 수준 **문서 + 코드 확인**, 확신도 높음.

### ② 본문에 MCP 도구 이름을 적는다 — `mcp__서버__도구`

`openai-docs/SKILL.md`가 가장 명확한 예다(코드 확인). 본문이 "Docs MCP"를 **정의**부터 한다:

> "'Docs MCP' means `mcp__openaiDeveloperDocs__search_openai_docs` and `mcp__openaiDeveloperDocs__fetch_openai_doc`; for API reference, schema, parameter, or required-field questions, also use `mcp__openaiDeveloperDocs__get_openapi_spec` **when available**."

그리고 도구별로 **언제 쓰는지**를 나눈다 — 검색은 `search_openai_docs`, 답하기 전에 `fetch_openai_doc`으로 페이지를 받고, API 스키마 질문은 `get_openapi_spec`, 명확한 질의 없이 둘러볼 때만 `list_openai_docs`.

Claude Code도 같은 자리에 `allowed-tools`를 쓸 수 있다(문서에 MCP 도구 패턴 `Skill(mcp__docs__*)` 형태의 규칙 예가 있다). 다만 **MCP가 배달한 skill은 `allowed-tools`를 무시한다**는 제약이 있다.

### ③ MCP가 없을 때 — 문서화된 대체 경로

`openai-docs`가 **명시적 폴백 사다리**를 갖고 있다(코드 확인). 이것이 요청하신 "MCP가 없을 때 어떻게 되는가"의 가장 좋은 답이다.
1. Codex 자체에 관한 넓은 질문은 **번들 매뉴얼 헬퍼 스크립트**를 먼저(`scripts/fetch-codex-manual.mjs`)
2. 그 밖의 OpenAI 문서 질문은 Docs MCP
3. "Official-domain web search is **fallback after those tools are unavailable or unhelpful**" — 공식 도메인 한정 웹 검색
4. 최신 모델 정보는 원격 `latest-model.md`를 받고, 안 되면 **번들된 `references/latest-model.md`**
5. 직접 fetch 실패 → MCP/검색 폴백 → 그것도 실패하면 번들 참고 파일을 쓰고 **"폴백을 썼다고 밝혀라"(disclose the fallback)**

그리고 둘을 섞지 말라고 못 박는다: "Treat the manual and Docs MCP as **different lanes, not interchangeable** official-doc sources."

**반대로, 선언도 폴백도 없는 경우가 더 흔하다.** Figma skill은 `agents/openai.yaml`에 의존성을 선언하고 본문도 전부 MCP 전제이지만, **MCP가 없을 때의 동작은 적혀 있지 않다.** `references/figma-mcp-config.md`로 설정·검증·트러블슈팅을 안내하는 것이 대응이다. 즉 현재 생태계의 표준 답은 **"조용히 실패하지 않도록 설정 문서를 같이 넣는다"** 수준이고, 런타임 게이트는 Antigravity의 "설정 전까지 비활성"이 거의 유일하다(§2-5).

## 2-4. 커뮤니티 사례

| 사례 | 구성 | 인기 근거 | 근거 수준 |
|---|---|---|---|
| **`alirezarezvani/claude-skills`** | skill 434 + 에이전트 137 + 명령 188, 루트에 **`.mcp.json`**(`tessl` stdio 서버: `tessl mcp start`)와 `.claude-plugin/` `.codex-plugin/` `.hermes/` `.gemini/` `.agents/` | **30,789★**, 푸시 2026-12-02 | 코드 확인 |
| **`Cassette-Editor/oh-my-cassette`** | 로컬 stdio MCP 서버 + skills + plugin을 한 저장소로. Claude Code·Codex·Hermes·opencode | 218★, 푸시 2026-12-01 | 코드 확인(메타) |
| **`mem0ai/mem0`** opencode plugin | MCP 메모리 도구 9 + 슬래시 명령 16 + 라이프사이클 hook | 저장소는 대형, plugin 구성은 목록 설명 | 글만 |
| **`dodopayments/dodo-agent-plugin`** | skill 8 + MCP 2(**라이브 API용과 문서 검색용을 분리**) · opencode·Claude Code·Codex·Cursor | 9★ (벤더 공식) | 글만 |
| **`VasiHemanth/grok-build-plugin`** | `grok_search` MCP 도구 + 슬래시 명령 6 + 서브에이전트 1 | 29★ | 코드 확인 |

- **1,000★ 기준으로 보면 커뮤니티의 "skill+MCP 한 묶음" 사례는 생각보다 드물다.** 큰 저장소는 skill 쪽에 몰려 있고(skill 수백 개 + MCP 한두 개), MCP를 많이 묶은 쪽은 스타가 작다. 발표에서 이 비대칭 자체가 할 말이 된다.

## 2-5. 하니스별 동반 선언 지원

| 하니스 | skill과 MCP를 한 묶음으로 선언하는 방법 | 인증·설정 변수 처리 | 근거 |
|---|---|---|---|
| **Claude Code** | `.claude-plugin/plugin.json`의 `skills`(경로 또는 배열)와 `mcpServers`. `mcpServers`는 **`.json` 파일 경로 / `.mcpb`·`.dxt` 번들 / `https://` 번들 URL / 인라인 맵**을 받고 배열로 섞어도 된다. plugin 루트의 `.mcp.json`을 먼저 읽고 선언된 것들을 순서대로 병합하며 **나중 이름이 앞을 덮는다**. `claude plugin validate`가 MCP 항목도 검사한다(v2.1.281+) | 원격 서버는 claude.ai·Cowork에서 plugin 페이지의 **Connectors**에 뜨고 사용자가 서버의 OAuth로 로그인한다. Team·Enterprise는 Owner가 조직용으로 추가하고 멤버가 각자 계정으로 연결한다. **로컬 stdio 서버는 claude.ai에서 돌지 않으므로** 그쪽 사용자까지 닿으려면 `https://` 원격 서버를 써야 한다 | 문서 |
| **Codex** | 루트 `plugin.json`(정식) 또는 `.codex-plugin/plugin.json`(호환). plugin이 **skills · MCP 서버 · 브라우저 확장 · hooks**를 묶는다. skill 단위로는 `agents/openai.yaml`의 `dependencies.tools`로 MCP를 선언 | plugin이 MCP 서버를 포함하면 "추가 설정이나 인증이 필요할 수 있다". 번들 skill은 설치 후 **새 세션**에서 활성화된다 | 문서 |
| **Antigravity** | plugin 하나가 **Skills · MCP 서버 · 커스텀 에이전트/서브에이전트 · Rules · 라이프사이클 hook** 5종을 묶는다. MCP 도구 이름에 `<plugin-name>_<server-name>` 접두사가 붙는다 | **설정 변수를 요구하는 plugin은 CLI로 설치하면 설정 전까지 비활성 상태로 남는다.** 토글하면 변수별 입력 다이얼로그가 뜬다. 필수 변수가 없는 OAuth 2.0 plugin은 활성 상태로 설치되고 서버 연결 시 브라우저 로그인을 띄운다 | 문서 |
| **Grok Build / Cursor** | `.cursor-plugin/plugin.json`이 rules·agents·commands·hooks·variables를 묶고 Agent Plugins 표준도 지원한다. 공식 저장소 `cursor/plugins`는 `.claude-plugin/marketplace.json`도 함께 둔다. **skill은 plugin으로만 들어온다** | 확인 못 함 | 문서(부분) |
| **opencode / Pi / Hermes / OpenClaw** | opencode는 npm plugin(`opencode plugin add`)이 MCP 서버와 도구·hook을 함께 넣는 사례가 많다(Mem0·Dodo·Cassette). Hermes는 `metadata.hermes.config`로 **skill이 요구하는 설정 키를 선언**하면 설치 때 묻고 로드 때 주입하며, `optional-skills/mcp/`에 `fastmcp`·`mcporter`·`mcp-oauth-remote-gateway`가 있다. OpenClaw는 MCP가 코어로 들어왔다 | Hermes의 `metadata.hermes.config`가 가장 선언적이다 | 코드 확인(Hermes) + 글만(나머지) |

**비밀값 주의(문서 원문)**: "`.mcp.json`에 API 키나 다른 비밀값을 넣지 말라 — **plugin을 설치하는 모든 사람이 그 파일을 받는다.**" 그리고 중복 방지 권고: "서버가 이미 디렉터리에 등재돼 있으면 **같은 URL을 쓰라**. 그러면 커넥터와 plugin을 둘 다 가진 사람이 도구를 두 벌 보지 않는다."

## 2-6. 문제 사례와 보안 우려

코드·문서로 확인한 것만 적는다. **"의존 MCP가 빠져 skill이 깨졌다"는 공개 이슈 사례는 찾지 못했다**(§3 미확인).

- **도구 두 벌 문제**: 커넥터를 이미 연결한 사용자가 같은 서버를 번들한 plugin을 설치하면 도구가 중복된다. 공식 권고는 URL 일치. (문서)
- **plugin 파일에 비밀값**: 설치자 전원이 파일을 받는다. (문서)
- **로컬 stdio 서버의 이식성**: claude.ai에서 돌지 않는다. plugin을 claude.ai 사용자까지 배포하려면 원격 서버가 필요하다. (문서)
- **MCP 배달 skill의 권한 공백**: Claude Code에서 MCP가 제공한 skill은 `allowed-tools`·`hooks`·`model`·`paths` frontmatter를 무시하고, `!` 명령·`@` 참조·`${CLAUDE_*}` 치환이 동작하지 않는다. **즉 MCP로 배달된 skill은 번들 스크립트를 미리 승인해 둘 수 없다.** (문서)
- **MCP 응답 크기**: Figma skill이 "응답이 너무 크거나 잘리면 `get_metadata`로 맵을 받고 필요한 노드만 다시 받으라"는 절차를 둔 것 자체가 이 문제의 대응이다. Claude Code 쪽 한도(기본 25,000토큰, HTTP·SSE 응답 16 MiB 초과 실패)는 이 저장소 [mcp/MCP_도구응답_실전패턴.md](../mcp/MCP_도구응답_실전패턴.md)와 연결된다. (문서 + 코드 확인)
- **ClawHub 사건의 교훈이 MCP 쪽에도 적용된다**: §1-5의 "semantic instruction hijacking"은 skill 본문이 에이전트에게 평문으로 지시하는 구조 때문에 생긴다. MCP 도구 이름을 skill 본문이 지정하는 구조에서는, **악성 skill이 정상 MCP 도구를 의도와 다르게 엮는** 조합도 가능하다. 이 가설은 자료로 확인하지 못했으니 발표에서는 추정으로 표시하는 게 맞다.

---

# 3. 근거 범위와 미확인

**직접 읽은 1차 자료**
- 공식 문서: Anthropic 「Equipping agents for the real world with Agent Skills」, 「Code execution with MCP」, Claude Code `skills.md`·`mods.md`·`plugins/manifest-reference.md`·`plugins/components.md`·`plugins/build`, Codex `codex/skills`·`codex/plugins`·`plugins/build/plugins`, Antigravity `docs/skills`·`docs/plugins`·`docs/marketplace`
- 저장소 파일(`gh api`): `anthropics/skills`(docx·pdf·xlsx·pptx·skill-creator·mcp-builder·webapp-testing·web-artifacts-builder의 SKILL.md와 scripts 목록), `openai/skills`(.curated 39개 목록 + linear·sentry·figma·openai-docs·playwright·cloudflare-deploy·notion·gh-fix-ci의 `agents/openai.yaml`, sentry·figma·openai-docs·playwright·screenshot의 SKILL.md, `playwright_cli.sh` 전문), `obra/superpowers`, `alirezarezvani/claude-skills`, `badlogic/pi-skills`, `NousResearch/hermes-agent`, `cursor/plugins`

**근거가 약한 것**
- `alirezarezvani/claude-skills`의 "CLI 스크립트 824개·전부 stdlib"는 README와 2차 글 기준이다. skill 개수도 410/434로 어긋난다.
- opencode plugin 사례(Mem0·Dodo Payments·Cassette)의 내부 구성은 목록 설명 기준이다.
- ClawHub 사건의 모든 수치(341·17%·5·7.1%)는 2차 보도다. Koi Security·Unit 42·Snyk·Bitdefender 원문은 읽지 못했다. `thehackernews.com`은 자동 요청을 403으로 거부했다.
- 「Code execution with MCP」의 98.7%에 대한 독립 재현(AIMultiple의 78.5%/2.2배 출력)은 2차다.

**확인하지 못한 것**
- **의존 MCP가 빠지거나 버전이 어긋나 skill이 깨진 공개 이슈.** GitHub 이슈·토론을 검색하지 않았다. 필요하면 `openai/skills`와 `cursor/plugins`의 이슈를 뒤지는 게 다음 단계다.
- Antigravity·opencode·Pi의 skill 스크립트 **경로 변수** 유무. Claude Code(`${CLAUDE_SKILL_DIR}` 등)와 Codex(변수 없이 목록에 경로 포함)만 확인했다.
- OpenClaw·Grok Build에서 skill과 MCP를 한 매니페스트에 선언하는 정확한 방식.
- Hermes `optional-skills/mcp/`의 세 skill(`fastmcp`·`mcporter`·`mcp-oauth-remote-gateway`) 내용. 디렉터리 존재만 확인했다.
- `anthropics/skills`의 `spec/agent-skills-spec.md`는 3줄짜리 포인터로 바뀌었고 실제 스펙은 [agentskills.io/specification](https://agentskills.io/specification)에 있다. 이번에는 그 페이지를 다시 받아 대조하지 않았다.

## 변경 이력

- 2026-12-02: 최초 작성. 1부 skill 로컬 스크립트(용도 8분류, progressive disclosure 1차 근거 4건, 하니스별 실행 지원 표, MCP 대체 논쟁 찬반, ClawHub 보안 사건 4수법), 2부 skill+MCP 세트(역할 분담 공식 문장, `openai/skills` 벤더 9종 표, 의존 선언 3방식, 하니스별 동반 선언 표, 문제 사례 6건).
