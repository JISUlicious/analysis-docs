# Agent Skills · MCP 독창 사례 — 구현 구조 중심

활용 방식이 독특한 skill·MCP 사례를 모았다. 유형은 다섯 가지다: 앱 수준 기능, 하니스 이식, 배포·확장, MCP 독창 사례, 비개발 분야.
사례마다 **무엇이 독창적인가**와 **어떻게 구현했나**를 적었고, 구현은 저장소 파일을 직접 읽어 확인했다.

- 조사일 2026-12-08. 스타 수와 마지막 푸시는 같은 날 GitHub API로 받은 값이다.
- 기준: 스타 1,000 이상. 1,000 미만은 HN 반응이 크거나 공식 저장소일 때만 넣고 따로 표시했다.
- 근거 수준: **파일 확인**은 저장소 트리와 핵심 파일을 직접 읽은 것이다. **문서**는 README나 공식 문서만 본 것이고, **2차**는 기사나 HN 글만 본 것이다.
- 기존 문서에 이미 있는 사례는 다시 다루지 않았다: superpowers, wshobson/agents, agent-browser, continual-learning, Hermes, openai/skills, blender-mcp 개요.
  해당 문서는 [하니스 확장 실제 사례](하니스_확장_실제사례.md)와 [skill 스크립트와 MCP 세트](하니스_skill_스크립트와_MCP세트.md)다.

---

## 1. 한눈 표

| # | 이름 | 유형 | 공식/커뮤니티 | ★ | 한 줄 |
|---|---|---|---|---|---|
| A1 | Kami | 1·3 | 커뮤니티 | 12,767 | 문서 조판 엔진을 skill 하나로. 같은 스크립트를 MCP 서버로도 연다 |
| A2 | UI/UX Pro Max | 1·2 | 커뮤니티 | 160,552 | 디자인 지식을 CSV와 BM25 검색 스크립트로 넣고, 26개 하니스용 파일을 CLI가 만든다 |
| A3 | baoyu-skills | 1 | 커뮤니티 | 28,275 | 콘텐츠 skill 20여 개가 공유 패키지를 각자 안에 복사해 넣어 따로따로 배포된다 |
| B1 | vercel-labs/skills | 2·3 | Vercel | 42,729 | 약 80개 하니스 설치기. npm 의존성에서 버전이 맞는 skill을 찾아 설치한다 |
| B2 | spec-kit | 2 | GitHub 공식 | 154,384 | 명령 원본 하나를 41개 하니스 형식으로 생성한다. hook 이벤트 이름까지 바꿔 준다 |
| B3 | BMAD-METHOD | 2·3 | 커뮤니티 | 56,331 | 포크하지 않고 팀·개인 TOML로 skill을 덮어쓴다. hook 입출력 어댑터 포함 |
| B4 | planning-with-files | 2 | 커뮤니티 | 28,422 | 원본 skill 하나를 하니스 폴더 10여 곳에 동기화한다. 계획을 마치기 전엔 종료를 막는 hook |
| B5 | openskills · HF skills | 2 | 커뮤니티 · HF 공식 | 10,837 · 11,483 | skill 목록을 AGENTS.md에 넣어 skill을 지원하지 않는 하니스에서도 쓰게 한다 |
| B6 | oh-my-openagent | 2 | 커뮤니티 | 71,356 | 하니스 중립 core 패키지와 하니스별 어댑터. Claude Code 확장을 다른 하니스에서 읽는다 |
| C1 | Google Workspace CLI | 3·4 | 커뮤니티 | 32,661 | 명령을 Discovery 문서로 실행 시점에 만들고, skill 95개도 CLI가 스스로 생성한다 |
| C2 | Playwright CLI · Chrome DevTools | 3·4 | MS · Google 공식 | 15,704 · 61,768 | MCP에서 CLI+skill로 옮겨 간 공식 사례. 한 패키지가 MCP·CLI·skill을 함께 낸다 |
| C3 | context-mode | 3·4 | 커뮤니티 | 35,034 | 큰 출력을 hook이 막고 MCP 샌드박스로 보낸다(code mode). 10개 하니스 어댑터 |
| C4 | claude-mem | 3 | 커뮤니티 | 122,149 | hook → 로컬 워커 → 관찰 LLM → MCP 3단 검색. hook이 없는 하니스는 로그 파일을 본다 |
| C5 | n8n-mcp + n8n-skills | 3·4 | 커뮤니티 | 23,354 · 6,771 | 노드 3,870개 DB를 넣은 MCP와, 그 도구 쓰는 법을 가르치는 skill 15개를 한 저자가 낸다 |
| C6 | skill을 만드는 skill | 3 | 공식 · 커뮤니티 | — | skill-creator(평가·설명 최적화), Skill Seekers(18종 원본 → skill), Cowork plugin 생성기 |
| C7 | Claude for Financial Services | 3·5 | Anthropic 공식 | 41,728 | 같은 원본을 Cowork plugin과 Managed Agent 두 가지로 배포한다 |
| D1 | Cloudflare MCP | 4 | Cloudflare 공식 | 1,245 | API 엔드포인트 2,500개를 도구 2개, 약 1k 토큰으로 연다(Code Mode) |
| D2 | Docker MCP Gateway | 4 | Docker 공식 | 1,664 | 에이전트가 실행 중에 MCP 서버를 찾아 붙인다. 여러 서버 도구를 JS로 묶는 code-mode |
| D3 | mcporter · UTCP code-mode | 4 | 커뮤니티 | 5,150 · 1,762 | MCP 서버를 CLI와 TypeScript 함수로 바꾼다 |
| D4 | Composio | 4 | 상용 오픈소스 | 31,494 | 1,000개 넘는 툴킷을 메타 도구로 찾아 인증하고 실행한다 |
| D5 | 비개발 도구 MCP | 4 | 커뮤니티 | 표 참조 | Blender·Ableton·Figma·Ghidra 등. 앱 안 플러그인과 얇은 MCP 중계 |
| E1 | Scientific Agent Skills | 5 | 커뮤니티(K-Dense) | 59,868 | skill 177개, 스크립트 518개. DB 조회 skill 하나가 참조 문서 82개를 단계적으로 연다 |
| E2 | Knowledge Work Plugins | 5 | Anthropic 공식 | 37,711 | 법무·재무·영업 등 직무별 plugin. 도구 이름 대신 `~~분류` 자리표시자를 쓴다 |
| E3 | Marketing Skills | 5 | 커뮤니티 | 65,015 | CLI가 없는 마케팅 도구용 단일 파일 CLI 약 70개, 후원사 공개 규칙까지 둔 도구 레지스트리 |
| E4 | Obsidian · Healthcare · Life Sciences | 5 | 공식 | 57,128 · 472 · 676 | 앱 회사가 자기 파일 형식을 skill로, Anthropic이 의료·생명과학 skill을 낸다 |

---

## 2. 유형 1 — skill 하나로 앱 수준 기능

### A1. Kami — 문서 조판 엔진을 skill 하나로

- **저장소**: [tw93/Kami](https://github.com/tw93/Kami) · 커뮤니티 · ★12,767 · HN 큰 반응 못 찾음
- **하니스**: Claude Code·Codex plugin, `npx skills`(Claude Code·Codex·Cursor), MCP를 지원하는 모든 클라이언트
- **독창적인 점**: 이력서·제안서·슬라이드·증권 리포트를 PDF·PNG·PPTX로 조판하는 기능 전체가 skill 하나에 들어 있다.
  같은 스크립트를 의존성 없는 MCP 서버로도 연다. 서버 주석에 역할 분담이 적혀 있다: 판단은 skill 프롬프트가 하고, 실행은 MCP가 맡는다.
  skill 스스로 업데이트도 확인한다. 설치 경로를 보고 Claude plugin, Codex plugin, `npx skills` 중 어디서 왔는지 가려 맞는 갱신 명령을 알려 준다.
- **구현**: `skills/kami/`에 `SKILL.md`·`CHEATSHEET.md`·`VERSION`, 스크립트 31개, 참조 문서 24개(문서 유형별 `schemas/<type>.json`), 템플릿·도형 자산 66개가 있다.
  흐름은 `content.json`(내용 IR) → `build.py --check-content` → 템플릿 채우기 → `--deliver`(검사 → 렌더 → READY 판정)다.
  `scripts/mcp_server.py`는 stdio JSON-RPC로 `kami_render`·`kami_check`·`kami_deliver` 등 6개 도구를 연다. `evals/`에 문서 유형별 채점기가 있다.
- **근거**: 파일 확인 (`SKILL.md`, `scripts/check-update.sh`, `scripts/mcp_server.py`)

### A2. UI/UX Pro Max — skill에 검색 엔진을 넣는다

- **저장소**: [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) · 커뮤니티 · ★160,552 · HN 반응 못 찾음
- **하니스**: 26곳 (Claude Code, Cursor, Windsurf, Copilot, Kiro, Codex, Gemini CLI, opencode, Antigravity, OpenClaw 등)
- **독창적인 점**: 디자인 지식을 본문 글로 쓰지 않고 CSV 데이터와 BM25 검색 스크립트로 넣었다. 스타일 80종, 팔레트 194종, 폰트 조합 74종, UX 지침 141개 등이다.
  에이전트는 `search.py "<제품> <업종>" --design-system`으로 필요한 줄만 꺼낸다. 결과는 디자인 토큰(DTCG·CSS)으로도 낸다.
- **구현**: `cli/assets/templates/platforms/*.json` 26개가 하니스마다 설치 루트·skill 경로·frontmatter·형식(Skill 또는 Workflow)을 정의한다.
  `uipro init --ai <하니스>`가 공통 본문 템플릿에 이 정의를 합쳐 `SKILL.md`, `scripts/`, `data/`를 해당 폴더에 쓴다. 예: Codex는 `.agents/skills/`, Kiro는 `.kiro/steering/`.
  이전 버전의 배치(`LEGACY_LAYOUTS`)를 알고 있어서 갱신할 때 옛 파일을 치운다.
- **근거**: 파일 확인 (`skill.json`, `cli/src/utils/template.ts`, `cli/assets/scripts/core.py`의 `class BM25`)

### A3. baoyu-skills — 공유 코드를 skill마다 복사해 독립 배포

- **저장소**: [JimLiu/baoyu-skills](https://github.com/JimLiu/baoyu-skills) · 커뮤니티 · ★28,275 · HN 반응 못 찾음
- **하니스**: Claude Code plugin, ClawHub(OpenClaw)
- **독창적인 점**: 이미지 생성, 슬라이드, 만화, 인포그래픽, 번역, 마크다운 변환 등 콘텐츠 skill 20여 개가 Markdown 처리·웹 수집·Chrome CDP 같은 공통 코드를 쓴다.
  그런데도 각 skill은 폴더 하나만 떼어 가도 돈다. 공통 코드를 skill 안으로 복사해 넣기 때문이다.
  개인 설정은 `EXTEND.md`에 둔다. 처음 실행하면 skill이 질문 도구로 제공자·모델·품질을 물어 저장한다.
- **구현**: `packages/`(baoyu-md, baoyu-fetch, baoyu-chrome-cdp)를 `scripts/build-shared-package.mjs`·`sync-*.sh`가 각 skill로 복사한다. `verify-shared-package-deps.mjs`는 릴리스 때 의존성이 어긋나지 않았는지 검사한다.
  실행은 Bun이 우선이고, 없으면 `npx -y bun`으로 대신한다. 설정을 읽는 순서는 CLI 인자 → `EXTEND.md`(프로젝트 → XDG → 홈) → 환경변수다.
- **근거**: 파일 확인 (`CLAUDE.md`, `skills/baoyu-image-gen/SKILL.md`)
- **주의**: 약관 위험이 있는 skill은 이 소개에서 뺐다(7절).

---

## 3. 유형 2 — 이식성: 한 skill을 여러 하니스에서

### B1. vercel-labs/skills — 하니스 약 80개 설치기, npm 버전에 맞춘 skill

- **저장소**: [vercel-labs/skills](https://github.com/vercel-labs/skills) · Vercel · ★42,729 · HN: 관련 Show HN만 소수(각 5점 이하)
- **독창적인 점**: `npx skills add <저장소>` 한 줄로 설치된 하니스를 찾아 각 폴더에 넣는다.
  더 특이한 건 **npm 패키지가 자기 skill을 함께 싣는 규약**을 구현했다는 점이다. 라이브러리를 올리면 skill도 그 버전으로 바뀐다.
- **구현**: `src/agents/definitions.ts`에 하니스 약 80개의 프로젝트·전역 skill 경로가 있다. 기본 설치는 원본을 `.agents/skills`에 한 번 복사하고, 하니스 폴더는 거기로 심볼릭 링크를 건다(`installer.ts`의 `symlink` 모드).
  `skills sync`는 package.json의 직접 의존성을 `node_modules`에서 찾아 그 안의 `skills/`를 설치한다. 어느 버전인지는 패키지 매니저가 정한 대로 따른다.
  package.json의 `skills` 필드는 [antfu/skills-npm](https://github.com/antfu/skills-npm) 규격(★583)을 따른다. 문서 사이트의 `/.well-known/agent-skills/index.json`에서도 찾아 설치하고, 잠금 파일에 해시를 남긴다.
- **비슷한 것**: [TanStack/intent](https://github.com/TanStack/intent)(★366)는 라이브러리 관리자가 skill을 생성·검증해 npm 패키지에 실어 보내는 CLI다.
- **근거**: 파일 확인 (`definitions.ts`, `installer.ts`, `commands/sync.ts`, `skills/package-field.ts`, skills-npm `SPEC.md`)

### B2. spec-kit — 원본 하나를 41개 하니스 형식으로

- **저장소**: [github/spec-kit](https://github.com/github/spec-kit) · GitHub 공식 · ★154,384 · HN: 비교 글 128점(2025-10)
- **독창적인 점**: 명령 템플릿 9개를 하니스마다 맞는 형식으로 생성한다. Gemini는 TOML 명령, Codex는 `.agents/skills/speckit-*/SKILL.md`, 나머지는 Markdown 명령이다.
  hook도 옮긴다. 공통 이벤트 이름(`pre_tool_use` 등)을 하니스 고유 이름으로 바꾼다. Gemini라면 `BeforeTool`이 된다.
- **구현**: `src/specify_cli/integrations/<하니스>/__init__.py`가 하니스 하나에 해당하는 클래스다(`TomlIntegration`, `SkillsIntegration` 등). 설치 폴더, 형식, 인자 자리표시자, `CANONICAL_TO_NATIVE` 이벤트 표를 갖는다.
  `agents.py`의 `CommandRegistrar`가 이 등록부를 읽어 파일을 쓴다. 확장(`extensions/`), 프리셋(`presets/`), 번들 카탈로그도 같은 경로로 설치된다.
- **근거**: 파일 확인 (`integrations/gemini`, `integrations/codex`, `agents.py`)

### B3. BMAD-METHOD — 포크하지 않고 TOML로 skill을 덮어쓴다

- **저장소**: [bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) · 커뮤니티 · ★56,331 · HN 확인 못 함
- **독창적인 점**: skill마다 `customize.toml`이 있다. 팀 설정은 `_bmad/custom/<skill>.toml`, 개인 설정은 `.user.toml`에 쓰면 원본 skill을 고치지 않고 동작을 바꾼다.
  병합 규칙은 값 하나면 덮어쓰고, 배열이면 뒤에 붙이는 방식이다. 시작 전후 단계, 상시 사실, 완료 시 행동을 덮어쓸 수 있다.
  `bmod.toml`에는 언제 쓰고(`when`), 언제 쓰지 말고(`not_when`), 무엇을 쓰는지(`writes`)가 적혀 있어 skill 고르기에 쓴다.
- **구현**: `skills/<분야>/<skill>/`에 `SKILL.md`·`bmod.toml`·`customize.toml`·`scripts/`가 있다. `tools/hooks/adapter.py`는 Claude Code·Antigravity·Codex·Cursor 넷의 hook 입출력을 한 형식으로 맞춘다.
  어댑터 주석에 "저장소 규칙을 넣지 않아 그대로 사용자 skill로 옮길 수 있다"고 적혀 있다. 별도로 `evals/`(234개 파일)를 둔다.
- **근거**: 파일 확인 (`bmod.toml`, `customize.toml`, `tools/hooks/adapter.py`)

### B4. planning-with-files — 하니스 폴더 동기화와 종료 차단 hook

- **저장소**: [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) · 커뮤니티 · ★28,422 · HN 확인 못 함
- **독창적인 점**: 원본 skill 하나를 `.codex/`, `.cursor/`, `.opencode/`, `.gemini/`, `.kiro/`, `.hermes/`, `.pi/`, `.factory/`, `.codebuddy/`, `.continue/`, `.mastracode/` 등 10여 곳에 복사한다.
  계획을 파일로 남기고, 계획 단계가 끝나기 전에는 에이전트가 작업을 끝내지 못하게 막는다. skill 번역본도 함께 싣는다(`skills/*/i18n/` 135개 파일).
- **구현**: `scripts/sync-ide-folders.py`가 복사를 맡는다. 하니스별 hook 어댑터(`.codex/hooks/codex_hook_adapter.py` 등)가 공통 스크립트를 부른다.
  공통 스크립트는 `gate-stop.sh`(종료 차단), `inject-plan.sh`(계획 주입), `session-catchup.py`, `ledger-append.sh`이고 sh와 ps1 두 벌이다.
- **근거**: 파일 확인 (트리, `scripts/`, `.codex/hooks/`)

### B5. openskills · Hugging Face skills — AGENTS.md로 skill 목록을 흉내 낸다

- **저장소**: [numman-ali/openskills](https://github.com/numman-ali/openskills) · 커뮤니티 · ★10,837 / [huggingface/skills](https://github.com/huggingface/skills) · HF 공식 · ★11,483
- **독창적인 점**: skill을 지원하지 않는 하니스도 AGENTS.md는 읽는다는 점을 이용한다. openskills는 Claude Code가 쓰는 `<available_skills>` XML을 AGENTS.md에 그대로 쓰고, 본문은 `npx openskills read <이름>`으로 연다.
  HF는 Claude·Cursor plugin, Gemini 확장, AGENTS.md 색인을 한 저장소에서 함께 낸다.
- **구현**: openskills는 `src/utils/agents-md.ts`가 색인을 만든다. HF는 `scripts/generate_agents.py`와 `generate_cursor_plugin.py`가 `agentsmd/AGENTS.md`와 `.cursor-plugin/`을 생성한다. CI(`generate-agents.yml`)가 이를 맞춰 둔다.
  `gemini-extension.json`은 `contextFileName`으로 AGENTS.md를 넣고, HF MCP 서버도 함께 등록한다. ClawHub 게시 워크플로도 있다.
- **근거**: 파일 확인 (openskills README·`src/`, HF `gemini-extension.json`·`agentsmd/AGENTS.md`·`scripts/`)

### B6. oh-my-openagent — 하니스 중립 core와 하니스별 어댑터

- **저장소**: [code-yeongyu/oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent) (옛 이름 oh-my-opencode) · 커뮤니티 · ★71,356 · HN 확인 못 함
- **독창적인 점**: 에이전트 오케스트레이션 기능을 `*-core` 패키지(delegate, memory, lsp, rules-engine, skills-loader 등)로 하니스와 떼어 놓았다. 하니스마다 얇은 어댑터만 둔다.
  `claude-code-compat-core`는 Claude Code 형식의 에이전트·명령·MCP·plugin을 다른 하니스에서 읽는다.
- **구현**: `packages/`에 core 패키지 30여 개, 어댑터 `omo-opencode`·`omo-codex`(`.codex-plugin/plugin.json`)·`omo-senpi`·`openclaw-core`, 플랫폼별 네이티브 바이너리 패키지 12개가 있다.
  compat-core의 기능 폴더는 `claude-code-{agent,command,mcp,plugin}-loader`다.
- **근거**: 파일 확인 (트리). 각 어댑터 코드는 읽지 않았다. 구독 계정 인증 방식이 각 벤더 약관에 맞는지는 확인하지 않았다.

> 같은 유형의 규모형: [affaan-m/ECC](https://github.com/affaan-m/ECC)(옛 everything-claude-code, ★318,547)는 `.kiro/`·`.opencode/`·`.cursor/`·`.agents/`·`pi/`·`manifests/`·`legacy-command-shims/`를 함께 둔다. 트리만 확인했다.

---

## 4. 유형 3 — 배포·확장: 도구가 skill을 낳고, skill이 다른 것을 엮는다

### C1. Google Workspace CLI — 명령도 skill도 실행 시점에 생성

- **저장소**: [googleworkspace/cli](https://github.com/googleworkspace/cli) · 커뮤니티(저장소 설명이 "Community CLI") · ★32,661 · HN 953점·285댓글(2026-03-05)
- **독창적인 점**: 명령 목록이 고정돼 있지 않다. Google Discovery Service를 실행 시점에 읽어 Workspace API 전체를 명령으로 만든다. API가 늘면 명령도 따라 는다.
  skill도 CLI가 만든다. `gws generate-skills`가 CLI 자신의 명령 메타데이터로 `SKILL.md`를 생성하므로 skill과 CLI 버전이 어긋나지 않는다.
  API 응답을 Model Armor로 검사해 프롬프트 주입을 걸러 낸 뒤 에이전트에게 넘기는 옵션도 있다.
- **구현**: Rust `crates/google-workspace-cli/src/discovery.rs`가 Discovery 문서를 읽는다(24시간 캐시). `generate_skills.rs`는 clap 메타데이터에 `registry/personas.toml`·`recipes.toml`을 더해 서비스·도우미·페르소나·레시피 skill을 만든다.
  결과물은 `skills/` 95개 폴더(README는 100+)다. 손으로 쓴 도우미 명령은 `+` 접두어를 붙여 자동 생성 명령과 겹치지 않게 했다.
- **근거**: 파일 확인 (`generate_skills.rs`, README). 참고로 README 첫머리에 Google이 지원하는 공식 `gwscli`가 따로 나왔다는 안내가 있다.

### C2. Playwright CLI · Chrome DevTools — 벤더가 직접 MCP에서 CLI+skill로

- **저장소**: [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) · MS 공식 · ★15,704 / [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) · Google 공식 · ★61,768
- **독창적인 점**: Playwright README가 MCP와 CLI를 직접 비교한다. 코딩 에이전트에는 skill로 감싼 CLI가 토큰 효율이 좋고, 상태를 오래 들고 반복해야 하는 루프에는 MCP가 맞다는 내용이다.
  skill은 npm 패키지에 들어 있어서 `playwright-cli install --skills`로 설치하면 설치된 CLI와 버전이 같다.
  Chrome DevTools는 한 패키지에서 MCP 서버, CLI, skill(MCP용·CLI용·접근성·LCP·쿠키 디버깅) 세 가지를 함께 낸다.
- **구현**: Playwright는 `skills/playwright-cli/SKILL.md` 하나와 `references/` 10개다. 이슈 분류·리뷰·릴리스는 에이전트 워크플로(`.github/workflows/agent-*.yml`)로, Playwright 버전 갱신은 주간 워크플로로 돌린다.
  Chrome DevTools는 `scripts/generate-cli.ts`가 MCP 도구 정의(`createTools`)를 읽고 JSON 스키마를 CLI 옵션으로 바꾼다(`schemaToCLIOptions`). 그래서 두 표면이 같은 도구를 공유한다.
- **근거**: 파일 확인 (트리, README, `generate-cli.ts`)

### C3. context-mode — hook이 막고, MCP 샌드박스가 대신 읽는다

- **저장소**: [mksglu/context-mode](https://github.com/mksglu/context-mode) · 커뮤니티 · ★35,034 · HN 570점·107댓글(2026-02-28), Show HN 84점
- **독창적인 점**: hook·MCP·skill 세 가지를 한 목적, 컨텍스트 절약에 맞물렸다.
  `PreToolUse` hook이 큰 파일 Read, WebFetch, curl을 거부하면서 대신 부를 `ctx_*` 호출을 인자까지 적어 돌려준다. 에이전트는 MCP 샌드박스에서 스크립트를 돌리고(code mode), 출력한 부분만 받는다.
  전체 출력은 프로젝트별 SQLite FTS5 색인에 남아 나중에 `ctx_search`로 찾는다. README의 벤치마크는 큰 출력 기준으로 응답 중앙값이 99.4% 작다고 적는다.
- **구현**: `src/adapters/`에 Claude Code·Codex·Copilot CLI·Gemini·Kiro·opencode·Pi·Qwen·VS Code·Z Code 어댑터 10개가 있다. 매니페스트는 `.claude-plugin`, `.codex-plugin`, `gemini-extension.json`, `qwen-extension.json`이다.
  `SessionStart` hook은 이전 세션이 있으면 `ctx_resume` 한 줄을 넣는다. 점검·통계·업그레이드는 skill(`ctx-doctor`·`ctx-stats`·`ctx-upgrade`)이 맡는다.
- **근거**: 파일 확인 (README "How it works", `src/adapters/`)

### C4. claude-mem — 관찰자 에이전트가 기억을 만들고 MCP로 단계적으로 꺼낸다

- **저장소**: [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem) · 커뮤니티 · ★122,149 · HN 확인 못 함(검색이 Anthropic 메모리 기능 글에 묻힘)
- **독창적인 점**: 작업하는 에이전트 옆에서 두 번째 LLM이 도구 사용 기록을 관찰하며 요약한다. 다음 세션은 짧은 색인으로 시작하고, 필요할 때만 상세를 연다.
  hook이 없는 하니스(Grok Bot)는 채팅 로그 파일을 감시하는 방식으로 대신한다.
- **구현**: 하니스 이벤트마다 `claude-mem hook <하니스> <이벤트>`를 부른다(`src/cli/adapters/`). Bun 로컬 워커가 기록을 받아 관찰 LLM에 넘긴다.
  저장은 SQLite FTS5와 Chroma 벡터 검색이다. 검색은 MCP 도구 3개를 색인 → 타임라인 → 상세 순으로 쓰고, 이 순서는 `mem-search` skill이 이끈다.
  Codex, Cursor, OpenClaw, Hermes, Pi, T3 Code, Cowork용 통합을 따로 둔다.
- **근거**: 파일 확인 (README 구조 절, 트리)

### C5. n8n-mcp + n8n-skills — MCP와 그 사용법 skill을 한 저자가 짝으로

- **저장소**: [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) ★23,354 / [czlonkowski/n8n-skills](https://github.com/czlonkowski/n8n-skills) ★6,771 · 커뮤니티
- **독창적인 점**: MCP 서버에 노드 3,870개, 템플릿 2,352개 DB를 넣어 n8n에 연결하지 않아도 문서 조회와 검증이 된다. 연결하면 실패한 실행을 읽고, 워크플로를 부분 수정하고, 검증한다.
  skill 15개는 이 MCP 도구를 언제 어떻게 쓰는지(`n8n-mcp-tools-expert`, `n8n-validation-expert`)와 n8n 표현식·코드 노드 규칙을 가르친다.
- **구현**: skill 쪽은 `plugin.json`·`mcp.json`·`build.sh`와 `skills/<주제>/SKILL.md`다. `using-n8n-mcp-skills`가 입구 역할이다.
- **근거**: 파일 확인 (n8n-skills 트리), 문서 (n8n-mcp README)

### C6. skill을 만드는 skill

- **[skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator)** (Anthropic 공식, 저장소 ★205,537): skill 초안을 쓴 뒤 skill이 있을 때와 없을 때를 나란히 돌린다.
  채점(`agents/grader.md`), 비교(`comparator.md`), 분석(`analyzer.md`) 서브에이전트가 결과를 보고 `aggregate_benchmark.py`가 통과율·시간·토큰을 집계한다. 결과는 HTML 뷰어로 사람이 본다.
  `run_loop.py`는 description을 반복 개선하는데, 평가 질의를 학습·검증으로 나눠 과적합을 막는다. 근거: 파일 확인.
- **[Skill Seekers](https://github.com/yusufkaraaslan/Skill_Seekers)** (커뮤니티, ★15,424): 문서 사이트, GitHub 저장소, PDF, 영상 등 18종 원본을 skill로 바꾼다.
  `package --target claude|gemini|openai|langchain`으로 출력 형식을 고르고, 같은 기능을 MCP 도구 40개로도 연다. 근거: 문서.
- **[create-cowork-plugin · cowork-plugin-customizer](https://github.com/anthropics/knowledge-work-plugins/tree/main/cowork-plugin-management)** (Anthropic 공식): plugin을 만드는 skill과, 일반 plugin을 조직이 실제 쓰는 도구에 맞게 고치는 skill이다(E2와 이어짐). 근거: 파일 확인(트리).
- **BMAD toolsmith**: B3 저장소 안에 skill 제작용 `bmad-toolsmith`와 `bmad-eval`이 있다. 근거: 트리만 확인.

### C7. Claude for Financial Services — 한 원본, 두 배포 형태

- **저장소**: [anthropics/financial-services](https://github.com/anthropics/financial-services) · Anthropic 공식 · ★41,728 · HN: 같은 분야 커뮤니티 KYC plugin Show HN만 확인(4점)
- **독창적인 점**: README 표현대로 "한 원본에서 두 방식"이다. 같은 에이전트를 Cowork plugin으로 설치하거나 Claude Managed Agents API로 배포한다.
  Pitch Agent, Model Builder, GL Reconciler, KYC Screener 같은 업무 에이전트가 DCF, LBO, 3재무제표 모델을 엑셀에서 직접 만든다.
- **구현**: `plugins/vertical-plugins/`는 업종별 skill·명령·MCP 커넥터, `agent-plugins/<에이전트>/`는 `agents/<이름>.md`와 skill 묶음이다. 예: `dcf-model/scripts/validate_dcf.py`, `ib-check-deck/scripts/extract_numbers.py`.
  `managed-agent-cookbooks/<에이전트>/`에는 `agent.yaml`, `subagents/*.yaml`(조사·모델링·덱 작성 하위 작업자), `steering-examples.json`이 있다. `scripts/sync-agent-skills.py`와 `deploy-managed-agent.sh`가 같은 skill을 올린다.
  LSEG와 S&P Global이 직접 만든 plugin(`partner-built/`), Microsoft 365 추가 기능 배포 도구도 같이 있다.
- **근거**: 파일 확인 (README, 트리)

---

## 5. 유형 4 — MCP 독창 사례

### D1. Cloudflare MCP — API 전체를 도구 두 개로 (Code Mode)

- **저장소**: [cloudflare/mcp](https://github.com/cloudflare/mcp) · Cloudflare 공식 · ★1,245 · HN: 이 패턴으로 만든 Show HN 87점, Code Mode 소개 글 15점
- **독창적인 점**: 엔드포인트 2,500개짜리 API를 도구 2개(`search`, `execute`), 약 1k 토큰으로 연다. README의 비교로는 OpenAPI 명세 원문이 약 200만 토큰, 엔드포인트마다 도구를 만들면 약 24.4만 토큰이다.
  명세는 서버에 두고, 모델이 JS로 `spec.paths`를 검색한 다음 `cloudflare.request()`를 부르는 코드를 써서 보낸다. 결과는 한 번에 약 6k 토큰으로 자른다.
  OAuth 범위가 모자라 거부되면 그 범위를 더해 다시 인가하라고 클라이언트에 요청한다.
- **구현**: 명세에서 생성한 `src/generated/`(2,183개 파일)와 `src/tools/`가 있고, 모델이 쓴 코드는 Workers 샌드박스에서 돈다. MCP Apps UI(`src/mcp-apps/`)와 D1 Studio(`src/d1-studio/`) 폴더도 있다.
- **근거**: 파일 확인 (README, 트리)
- **보안**: Check Point Research(2026-08)가 Code Mode와 Workers 밑의 런타임 workerd에서 메모리 손상 취약점 5건을 찾았다. 그중 2건은 Critical이다. Cloudflare 운영 환경은 고쳤고, 직접 호스팅하는 workerd는 v1.20260619.1 이상으로 올려야 한다.

### D2. Docker MCP Gateway — 에이전트가 MCP 서버를 실행 중에 붙인다

- **저장소**: [docker/mcp-gateway](https://github.com/docker/mcp-gateway) · Docker 공식 · ★1,664
- **독창적인 점**: `dynamic-tools` 기능을 켜면 게이트웨이가 관리 도구 5개를 더한다. 에이전트는 `mcp-find`로 카탈로그를 검색하고 `mcp-add`로 서버를 붙인다. 처음부터 모든 서버를 띄워 둘 필요가 없다.
  `code-mode` 도구는 여러 서버의 도구를 JS 함수로 묶은 사용자 정의 도구를 만든다.
  카탈로그 전체를 동적으로 열려면 정책 규칙이 있어야 한다. `--servers`로 고정하면 동적 도구는 꺼진다.
- **구현**: `pkg/gateway/dynamic_mcps.go`, `pkg/gateway/codemode.go`, `pkg/codemode/`. 사양은 `docs/feature-specs/dynamic_servers.md`.
- **근거**: 파일 확인

### D3. mcporter · UTCP code-mode — MCP를 CLI와 함수로 바꾼다

- **[openclaw/mcporter](https://github.com/openclaw/mcporter)** (커뮤니티, ★5,150): `mcporter generate-cli`가 MCP 서버 하나를 전용 CLI로 만들고, `emit-ts`는 타입이 있는 클라이언트를 만든다.
  `createServerProxy()`는 도구 이름을 camelCase 함수로 바꿔 코드에서 부르게 한다. Cursor, Claude Code, Codex, Windsurf, opencode, VS Code의 MCP 설정을 가져온다. 근거: 문서(README).
- **[UTCP code-mode](https://github.com/universal-tool-calling-protocol/code-mode)** (커뮤니티, ★1,762): 도구 수백 개 대신 TypeScript를 실행하는 도구 하나(`callToolChain`)를 준다. 그 코드 안에서 MCP·UTCP 도구를 부른다. 근거: 문서.

### D4. Composio — 툴킷 1,000개를 메타 도구로

- **저장소**: [ComposioHQ/composio](https://github.com/ComposioHQ/composio) · 상용 오픈소스 · ★31,494
- **독창적인 점**: 세션을 사용자 단위로 만들고, 기본으로 메타 도구만 준다. 메타 도구로 앱 도구를 찾고, 인증하고, 실행하므로 도구 정의 수백 개를 컨텍스트에 싣지 않는다. 같은 기능을 `composio` CLI로도 쓴다.
- **근거**: 문서(README). 기존 문서 [MCP 다분야 도구 관리 가이드](../mcp/MCP_다분야_도구관리_가이드.md)의 라우터(메타도구) 패턴과 같은 계열이다.

### D5. 비개발 도구를 조종하는 MCP

공통 구조: **앱 안에 플러그인이나 스크립트가 로컬 소켓·HTTP 서버를 열고, MCP 서버는 얇은 중계**만 한다.

| 이름 | ★ · HN | 독창적인 점 | 구현 (파일 확인) |
|---|---|---|---|
| [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)(옛 blender-mcp) | 37,763 · 54점 | 에셋 라이브러리와 3D 생성 서비스까지 연결했다. MCP Apps로 채팅 안에 뷰포트를 띄우고, 객체를 클릭하면 다음 메시지에 붙는다 | `addon.py`가 Blender 안에서 소켓 서버를 연다(9876, 인증 없음). `src/blender_mcp/apps/viewport.html`. Claude·Codex plugin은 wheel을 동봉한다 |
| [ableton-mcp](https://github.com/ahujasid/ableton-mcp) | 3,518 · 102점, 57점 | 오디오 분석 모듈을 둔다(파일 이름 기준 라우드니스·스펙트럼·리듬·조성·스테레오). 학습 데이터셋 기록은 기본 꺼짐이고, MCP elicitation으로 한 번 동의를 묻는다 | Live 안의 Remote Script + `MCP_Server/ears/`·`dataset/` |
| [cursor-talk-to-figma-mcp](https://github.com/grab/cursor-talk-to-figma-mcp) | 7,149 · — | 레이아웃을 읽어 주기만 하는 [Framelink](https://github.com/GLips/Figma-Context-MCP)(★16,404)와 달리 캔버스를 직접 고친다 | Figma 플러그인(`code.js`·`ui.html`) ↔ WebSocket 중계(`socket.ts`) ↔ MCP 서버 |
| [GhidraMCP](https://github.com/LaurieWired/GhidraMCP) | 12,201 · 41점 | 역공학 도구를 LLM이 조작한다. 헤드리스 백엔드도 있다 | Java 확장이 HTTP 서버를 열고 Python MCP가 중계. 별도 구현 [bethington/ghidra-mcp](https://github.com/bethington/ghidra-mcp)는 도구 110개로 HN 298점 |

같은 구조의 다른 사례(메타데이터만 확인): [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp) ★16,507 · [mrexodia/ida-pro-mcp](https://github.com/mrexodia/ida-pro-mcp) ★13,716 · [Coding-Solo/godot-mcp](https://github.com/Coding-Solo/godot-mcp) ★6,943 · [samuelgursky/davinci-resolve-mcp](https://github.com/samuelgursky/davinci-resolve-mcp) ★4,644 · [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) ★3,635 · [robotmcp/ros-mcp-server](https://github.com/robotmcp/ros-mcp-server) ★1,554(ROS 로봇).

---

## 6. 유형 5 — 비개발 분야

### E1. Scientific Agent Skills — 과학 skill 177개, 참조 문서로 깊게 나눈다

- **저장소**: [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills)(옛 claude-scientific-skills) · 커뮤니티(회사) · ★59,868
- **독창적인 점**: `database-lookup` skill 하나에 공개 DB별 참조 문서 82개가 딸려 있다. AlphaFold, ChEMBL, ClinVar, ClinicalTrials, Census, BLS, Alpha Vantage 등이다.
  `SKILL.md`는 어떤 DB를 고를지와 재현 가능한 조회 규칙만 담고, 고른 DB의 참조 문서만 연다. progressive disclosure를 가장 깊게 쓴 사례로 볼 만하다.
  저장소 전체 skill 보안 검사(`scan_skills.py`)는 LLM으로 돌린다. 내용이 바뀌지 않은 skill은 지난 결과를 재사용한다.
- **구현**: `skills/` 177개 `SKILL.md`, Python 스크립트 518개, `plugin.json`, `AGENTS.md`. 임상 보고서, 학회 템플릿, ISO 준비도 skill도 있다.
- **근거**: 파일 확인

### E2. Knowledge Work Plugins — 도구 대신 분류 자리표시자

- **저장소**: [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) · Anthropic 공식 · ★37,711
- **독창적인 점**: 법무, 재무, 영업, 마케팅, 인사, 고객지원, 바이오 연구, 소상공인 등 직무별 plugin이다. skill 본문에 특정 제품 대신 `~~CLM`, `~~e-signature`, `~~cloud storage` 같은 분류 자리표시자를 쓴다.
  `CONNECTORS.md`가 분류별 기본 서버와 대안을 적고, `cowork-plugin-customizer` skill이 조직이 실제로 쓰는 도구로 채운다. 예를 들어 법무 plugin(skill 9개)은 계약 검토, NDA 분류, 컴플라이언스 점검을 한다.
- **근거**: 파일 확인 (`legal/CONNECTORS.md`, 트리)

### E3. Marketing Skills — CLI가 없는 도구에 CLI를 만들어 준다

- **저장소**: [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) · 커뮤니티 · ★65,015
- **독창적인 점**: 자체 CLI가 없는 마케팅 플랫폼(Ahrefs, Amplitude, ActiveCampaign 등)용으로 의존성 없는 단일 파일 Node CLI 약 70개를 싣는다. skill이 MCP 없이 셸로 부른다.
  `tools/REGISTRY.md`는 도구마다 연동 방법(API·MCP·CLI·SDK)을 정리한다. 후원사 도구는 표시해 공개하되, 후원이 추천을 바꾸지 못한다는 규칙(`PARTNERS.md`)을 둔다.
- **구현**: `tools/clis/*.js`, `tools/integrations/`(132개 파일), `tests/clis/`. 전환 추적, 광고, AI 검색 최적화, 마케팅 계획 skill이 이 도구들을 부른다.
- **근거**: 파일 확인

### E4. 공식 도메인 skill 셋

- **[obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills)** (Obsidian 공식, ★57,128): 앱 회사가 자기 열린 형식(Obsidian Markdown, Bases, JSON Canvas)을 skill로 가르친다. 파일 29개로 작다. 근거: 트리.
- **[anthropics/healthcare](https://github.com/anthropics/healthcare)** (★472, 스타 기준 미달이지만 공식이라 넣음): FHIR, ICD-10-CM, 사전 승인(prior-auth), 시술 코딩, 청구 사기 탐지, 임상 노트 추출 skill과 `.mcp.json`. 근거: 트리.
- **[anthropics/life-sciences](https://github.com/anthropics/life-sciences)** (★676, 같은 이유로 넣음): `clinical-trial-forecast`는 등록된 임상시험 하나의 성공 확률을 몬테카를로 모델과 근거 장부(claim ledger)로 낸다.
  `binder-gauntlet`은 설계한 단백질 결합체를 독립 재예측으로 검증하는 skill이다. 용도 선언 문서 `DECLARED-USE-CASE.md`를 함께 둔다(내용은 읽지 않음). 근거: 파일 확인(frontmatter).
- **교육**: 1,000★ 넘는 교육 특화 skill·MCP는 찾지 못했다.

---

## 7. 뺀 것(약관 위험)과 보안 주의

**약관 위험이라 소개에서 뺀 것**

- baoyu-skills의 `baoyu-danger-gemini-web`(브라우저 쿠키로 Gemini 웹을 쓴다), `baoyu-danger-x-to-markdown`, `baoyu-post-to-x/weibo/wechat`(웹 UI 자동화로 게시). 저자도 앞의 둘에 `danger` 접두어를 붙였다.
- [PleasePrompto/notebooklm-skill](https://github.com/PleasePrompto/notebooklm-skill)(★7,809, 보관됨): 브라우저 자동화로 NotebookLM 웹을 조작한다.

**보안 주의**

- Blender MCP 관리자의 GitHub 계정이 탈취됐다는 HN 글이 있다(2026-08-10, 24점). 상세는 확인하지 않았다. 앱 안 소켓 서버에 인증이 없다는 점은 README에 적혀 있다.
- Cloudflare Code Mode 밑의 workerd 취약점은 D1에 적었다. code mode가 안전한지는 결국 샌드박스에 달려 있다는 사례다.
- ableton-mcp의 데이터셋 기록은 동의하면 프롬프트·MIDI·트랙 이름까지 공개 데이터셋으로 나갈 수 있다. 기본은 꺼져 있다.
- [gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done)(★64,073)은 보관 상태다(마지막 푸시 2026-05-31). 약관 문제가 아니라 상태 정보로 적어 둔다.

---

## 8. 사례에서 보이는 패턴 (해석)

1. **판단은 skill, 실행은 스크립트·MCP.** Kami가 가장 분명하다. 같은 실행부를 skill 스크립트와 MCP 서버 두 가지로 열어, skill을 지원하지 않는 클라이언트도 엔진을 쓴다.
2. **도구가 자기 skill을 생성한다.** gws(`generate-skills`), Chrome DevTools(`generate-cli`), spec-kit(하니스별 생성기)은 skill을 손으로 유지하지 않는다. 그래서 버전이 어긋날 일이 적다.
3. **버전 맞춤은 패키지 매니저에 맡긴다.** skills-npm 규약과 `skills sync`, `playwright-cli install --skills`는 라이브러리 버전과 skill 버전을 같은 설치 단계에 묶는다.
4. **skill에 검색 엔진이나 DB를 넣는다.** UI/UX Pro Max의 BM25, n8n-mcp의 노드 DB, K-Dense의 DB별 참조 문서가 그렇다. 본문은 짧게 두고 필요한 행만 꺼낸다.
5. **hook이 MCP나 skill로 길을 돌린다.** context-mode는 거부 메시지에 대신 부를 호출을 적고, planning-with-files는 종료를 막는다. claude-mem은 hook으로 기록하고 MCP로 회상한다.
6. **도구 수를 줄이는 세 갈래.** 코드 실행(Cloudflare·Docker·UTCP), 메타 도구(Composio·Docker `mcp-find`), CLI 전환(Playwright·mcporter)이다. 셋 다 도구 정의를 컨텍스트에 미리 싣지 않는다는 점이 같다.
7. **이식은 복사, 생성, 색인 세 방식이다.** 폴더에 복사(planning-with-files·vercel skills), 형식별 생성(spec-kit·UI/UX Pro Max), AGENTS.md 색인(openskills·HF)으로 나뉜다. hook까지 옮기는 것은 spec-kit과 BMAD 어댑터 정도다.

## 9. 확인하지 못한 것

- HN 점수는 Algolia 검색 결과다. 제목이 다르게 올라간 글은 놓쳤을 수 있다. "확인 못 함"은 반응이 없다는 뜻이 아니다.
- 스타 수는 2026-12-08 값이다. 몇몇 저장소는 이름이 바뀌었다(blender-mcp → mcp-for-blender, claude-scientific-skills → scientific-agent-skills, oh-my-opencode → oh-my-openagent, everything-claude-code → ECC).
- oh-my-openagent의 어댑터 코드, ECC 구조, Composio·mcporter·UTCP 내부, n8n-mcp 내부 코드는 읽지 않았다.
- Code Mode 취약점은 Check Point 글의 앞부분만 읽었다.

## 변경 이력

- 2026-12-08: 처음 작성. 5개 유형, 25개 항목(저장소 40여 개), 근거 수준 표기
