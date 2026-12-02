# IDE·에디터 계열 하니스 — 사용자 관점 기능 조사

조사일: **2026-12-02**
대상: Cursor(→ Grok Build), GitHub Copilot(VS Code agent / Copilot cloud agent), Cline, Roo Code

근거 강도 표기: **강** = 공식 문서 또는 태그 고정 소스에서 직접 확인 / **중** = 문서에 간접적으로만 나옴 / **약** = 추론

---

## 0. 머리말 — 참고 자료와 조사 중 확인된 전제 변경

### 0.1 조사 전에 알아야 할 두 가지 사실

조사 지시에 주어진 URL 두 개가 현재는 다른 곳을 가리킨다. 발표 자료의 전제에 영향이 있으므로 먼저 적는다.

**(1) Cursor 문서는 `docs.grok.com`으로 넘어갔다 (강)**

`https://cursor.com/docs` 와 `https://cursor.com/docs/context/mcp` 는 둘 다 **308 Permanent Redirect**로 `docs.grok.com` 아래로 보낸다. 리다이렉트를 내보내는 서버는 cursor.com 자신(`server: Vercel`)이다.

```
$ curl -sS -o /dev/null -D - https://cursor.com/docs
HTTP/2 308
location: https://docs.grok.com/build
server: Vercel
date: Wed, 02 Dec 2026 02:44:48 GMT

$ curl -sS -o /dev/null -D - https://cursor.com/docs/context/mcp
HTTP/2 308
location: https://docs.grok.com/build/agents-window/mcp
```

`docs.grok.com/llms.txt` 는 자신을 "**SpaceXSI (xAI)** developer documentation"으로 소개한다. 제품 문서의 본문 표기는 **"Grok Build"** 이고, 기존 Cursor의 IDE 패널은 **"Agents Window"** 로 불린다. 다만 설정 경로(`.cursor/rules`, `~/.cursor/mcp.json`), 마켓플레이스 주소(`cursor.com/marketplace`), 다운로드·체인지로그 링크(`cursor.com/downloads`, `cursor.com/changelog`)는 **여전히 `cursor` 이름을 쓴다**. 레거시 요금제 페이지 이름도 `legacy-cursor-plans`다.

문서 어디에도 인수·개명 경위를 설명하는 문장은 없다(강: 없음을 확인). 따라서 이 보고서는 **"제품 문서상 명칭은 Grok Build, 설정 파일 체계는 `.cursor/` 그대로"** 라는 사실만 적고, 기업 거래에 관한 해석은 하지 않는다. 발표 자료에서 "Cursor"로 부를지 "Grok Build"로 부를지는 발표자가 정할 문제다.

**(2) `docs.roocode.com` 은 GitHub Pages로 옮겨졌고, Roo Code는 원팀 기준 마지막 릴리스 상태다 (강)**

`docs.roocode.com/robots.txt` 가 사이트맵을 `https://roocodeinc.github.io/Roo-Code/sitemap.xml` 로 가리키고, 루트는 `roocodeinc.github.io/Roo-Code/` 로 리다이렉트된다. 최신 릴리스는 **v3.54.0 (2026-05-15)** 이고, 그 체인지로그가 스스로를 "the final Roo Code release"라 적는다. 자세한 영향은 §4.0.

### 0.2 제품별 참고 자료

| 제품 | 공식 문서 | 저장소 / 태그 / 커밋 | 소스 공개 |
|---|---|---|---|
| Cursor → **Grok Build** (Agents Window) | `https://docs.grok.com/build/agents-window/*` (cursor.com/docs에서 308 리다이렉트) | — | **비공개** |
| **GitHub Copilot** (VS Code) | `https://code.visualstudio.com/docs/agents/*` | — | **비공개** |
| **GitHub Copilot** (cloud agent) | `https://docs.github.com/en/copilot/*` | — | **비공개** |
| **Cline** | `https://docs.cline.bot` | `cline/cline` · `v4.1.28` · `cbc7d1419a74464c622117a740fdfe87a5e0a7b2` | 공개 |
| **Roo Code** | `https://roocodeinc.github.io/Roo-Code/` | `RooCodeInc/Roo-Code` · `v3.54.0` · `27001b2b5aa47b65e8a6ba1914e0f4216be0ebb0` | 공개 |

Cursor/Grok Build와 Copilot은 비공개 소스이므로 **공식 문서만** 근거로 썼다. 유출 소스나 비공식 분석은 쓰지 않았다.
Cline과 Roo Code는 위 태그로 얕게 clone해 읽기만 했다(실행·설치·빌드 없음). Cline은 저장소 안에 `docs/` 를 함께 담고 있어 문서도 태그 고정 상태로 교차 확인했다.

### 0.3 VS Code Copilot의 "하니스" 구조 — 이 제품을 읽기 전에 필요한 배경 (강)

VS Code 문서가 `/docs/copilot/*` 에서 `/docs/agents/*` 로 재편되면서, **하나의 UI 안에서 여러 "harness"를 골라 쓰는** 구조가 되었다. 사용자가 Chat의 **Session Target** 드롭다운에서 고른 값에 따라 설정 파일 경로와 기능이 **달라진다**.

| harness | 상태 |
|---|---|
| **Copilot** | 현행 기본 |
| **Local** | **deprecated — 2027년 2월 제거 예정** ("The Local harness is deprecated and will be removed in February 2027.") |
| **Anthropic Claude** | 지원 (`CLAUDE.md`, `.claude/rules/`, `.claude/skills/` 를 읽음) |
| **OpenAI Codex** | 실험적 (`AGENTS.md`, `.agents/skills/`) |

이 때문에 "VS Code Copilot의 MCP 설정 파일 경로"처럼 단일 답이 있던 항목이 지금은 harness별로 갈린다. 아래 표에서는 그 구분을 명시했다.

---

## 1. Cursor → Grok Build (Agents Window)

출처: `https://docs.grok.com/build/agents-window/mcp`, `/rules`, `/skills`, `/customize-cursor`, `/agent/security/run-modes`
문서에 보이는 버전 표기: "Grok Build 3.23+"(Read Access), "deprecated in version 3.5"(Ask Every Time) — 중

### A. MCP

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| A1 | 서버 추가·목록·상태 | 사이드바에서 **Customize** 를 열어 설치·활성/비활성·로그아웃. 서버 비활성은 Customize의 **토글**. 로그는 Output 패널(`Cmd+Shift+U` / `Ctrl+Shift+U`)에서 **"MCP Logs"** 선택 | [mcp](https://docs.grok.com/build/agents-window/mcp) **강** |
| A1 | 원클릭 설치 | 마켓플레이스 항목의 **"Add to Grok Build"** 버튼 → 설치 + OAuth 인증까지 한 번에 | 같은 문서 **강** |
| A1 | 서버 디렉터리 | 공식 **Grok Build Marketplace** = `cursor.com/marketplace` / 커뮤니티 = `cursor.directory` / 팀 관리자가 배포하는 **team marketplace** 도 Customize에 나타남 | 같은 문서 **강** |
| A1 | 명령 팔레트·슬래시 명령 | **자료에 없음** (문서가 Settings 탭 경로·명령 팔레트 명령·MCP 슬래시 명령을 다루지 않음) | **강**(없음 확인) |
| A2 | 설정 파일 | 프로젝트 `.cursor/mcp.json` (프로젝트 루트) / 전역 `~/.cursor/mcp.json` (홈) | 같은 문서 **강** |
| A2 | 최상위 키 | `"mcpServers"` — 서버 이름을 키로 갖는 객체 | 같은 문서 **강** |
| A2 | stdio 키 | `"type": "stdio"`(필수), `"command"`(필수), `"args"`, `"env"`, `"envFile"`(stdio 전용) | 같은 문서 **강** |
| A2 | 원격 키 | `"url"`(SSE 또는 Streamable HTTP 엔드포인트), `"headers"`. 문서 예시에는 원격용 `type` 키가 안 나옴 | 같은 문서 **중** |
| A2 | 보간 문법 | `command`·`args`·`env`·`url`·`headers` 에서 `${env:NAME}`, `${userHome}`, `${workspaceFolder}`, `${workspaceFolderBasename}`, `${pathSeparator}`, `${/}` | 같은 문서 **강** |
| A2 | 범위 주의 | Hosted Cloud Agents는 `~/.cursor/mcp.json` 을 **읽지 않음**. cursor.com/agents 설정과 팀 서버를 씀 | 같은 문서 **강** |
| A3 | OAuth | 원격 서버 항목에 `"auth"` 객체: `"CLIENT_ID"`, 선택 `"CLIENT_SECRET"`, 선택 `"scopes"`. `scopes` 생략 시 `/.well-known/oauth-authorization-server` 로 발견. **PKCE 인가 코드 흐름**, RFC 9728 보호 리소스 메타데이터 사용. static client ID 없으면 **동적 클라이언트 등록**(public client). 리프레시 토큰으로 갱신 | 같은 문서 **강** |
| A3 | 리다이렉트 URL | Web: `https://www.cursor.com/agents/mcp/oauth/callback` / Desktop: `http://localhost:8787/callback` | 같은 문서 **강** |
| A3 | 비밀값 | stdio는 `"env"`, 원격은 `"headers"`. 하드코딩 대신 환경변수 참조 권장 — 예: `"Bearer ${env:MY_SERVICE_TOKEN}"` | 같은 문서 **강** |
| A4 | 도구 승인 UI | **기본적으로 매번 승인**을 요청. 도구 이름 옆 화살표를 눌러 인자 확인 | 같은 문서 **강** |
| A4 | 승인 모드 | MCP는 터미널 **run modes** 를 따름. 설정 위치 = **Settings > Agents > Approvals & Execution**. 모드: **Auto-review**(allowlist 항목은 즉시 실행, 나머지는 classifier 경유) / **Allowlist**(allowlist만 무승인, classifier 없음) / **Run Everything**(전부 자동). **Ask Every Time** 은 3.5에서 deprecated — "Use **Allowlist** with an empty allowlist for the same behavior" | [run-modes](https://docs.grok.com/build/agents-window/agent/security/run-modes) **강** |
| A4 | 승인 규칙 파일 | `~/.cursor/permissions.json` (머신 전체) / `<project-dir>/.cursor/permissions.json` (프로젝트). 둘 있으면 병합, **팀 설정이 있으면 둘 다 무시하고 우선**. 스키마: `{"autoRun": {"allow_instructions": [], "block_instructions": []}}` — **자연어 지시문**을 담는다 | 같은 문서 **강** |
| A4 | 추가 보호 | **Browser Protection** / **File-Deletion Protection** / **External-File Protection** 는 자동 모드에서도 승인을 요구할 수 있음. 문서 경고: "Auto-review is not a security boundary." | 같은 문서 **강** |
| A4 | 엔터프라이즈 | 승인된 서버 중 어떤 도구가 자동 실행될지 **tool allowlist** 로 제한. **빈 allowlist는 그 서버의 전체 도구 허용**(주의: 직관과 반대). 전사 허용 목록은 Team Settings > MCP Configuration = `grok.com/dashboard/plugins/mcp` | [mcp](https://docs.grok.com/build/agents-window/mcp) **강** |
| A4 | 도구 개수 상한 | **자료에 없음** | **강**(없음 확인) |
| A5 | MCP resources | 지원 기능 목록에 **Resources** 가 올라 있으나, `@` 멘션 등 **붙이는 UI는 자료에 없음** | 같은 문서 **중** |
| A6 | MCP prompts | 지원 기능 목록에 **Prompts** 가 올라 있으나, **슬래시 명령 노출 여부·표기 형식은 자료에 없음** | 같은 문서 **중** |

> MCP resources/prompts는 "지원한다"는 목록 한 줄만 있고 사용자 UI 서술이 없다. 발표 자료에서 UI 비교를 한다면 이 칸은 비워 두는 게 정확하다.

### B. Skills — 있음, 그리고 가장 넓은 호환 범위

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| B1 | 목록 보기 | 사이드바 **Customize** → **Skills**. 플러그인·프로젝트 skill은 **Agent Decides** 아래에 rules와 함께 표시. **개별 enable/disable 토글은 문서에 서술 없음** | [skills](https://docs.grok.com/build/agents-window/skills) **강** |
| B2 | 호출 방식 | ① **자동**: 에이전트가 관련성 판단해 적용 ② **수동**: Agent chat에서 `/` 입력 후 skill 이름 검색 → **그 메시지 한 번에만** 첨부 ③ **세션 전체**: Custom Mode로 써서 `Option+Enter` / `Alt+Enter` ④ `disable-model-invocation: true` 면 `/skill-name` 으로만 | 같은 문서 **강** |
| B3 | 설치·공유 | **플러그인을 통해 설치**. GitHub 저장소를 **From GitHub Repository** 로 가져오기(저장소에 `.cursor-plugin/marketplace.json` 필요), 또는 team marketplace 추가 후 설치. 팀 공유는 team marketplace에 **publish** | 같은 문서 **강** |
| B3 | 클라우드 동기화 | **Settings → Agents** 의 **Sync Skills for Cloud Agents** — `~/.cursor/skills/` **만** 동기화. **Customize → Skills** 에서도 동기화 시작 가능. 동기화된 skill은 비공개이고 automation은 로드하지 않음. 팀 관리자가 **Team Settings → Security & Identity** 에서 전사 동기화 차단 가능 | 같은 문서 **강** |
| B4 | 경로 | 프로젝트: `.agents/skills/`, `.cursor/skills/` / 사용자: `~/.agents/skills/`, `~/.cursor/skills/` | 같은 문서 **강** |
| B4 | **`.claude/skills` 읽는가** | **읽는다.** 문서가 "also loads skills from Claude and Codex directories"라며 `.claude/skills/`, `.codex/skills/`, `~/.claude/skills/`, `~/.codex/skills/` 를 명시 | 같은 문서 **강** |
| B4 | 중첩 | skills 루트를 **재귀 탐색**. 저장소 안의 중첩 `.cursor/skills/`·`.agents/skills/` 도 발견되며 **그 디렉터리로 스코프** | 같은 문서 **강** |
| B5 | agentskills.io 스펙 | 따른다. "Agent Skills is an open standard for extending AI agents with specialized capabilities." + agentskills.io 안내. `SKILL.md` + frontmatter `name`(소문자·숫자·하이픈, **부모 폴더명과 일치 필수**), `description`(필수) | 같은 문서 **강** |
| B5 | 확장 frontmatter | `paths`(glob, 리스트 또는 콤마 구분 — 레거시 `globs` 도 허용), `disable-model-invocation`, `icon`·`color`(Custom Mode 배지), `metadata`(임의 key-value) | 같은 문서 **강** |
| B5 | 번들 | `scripts/`(실행 코드), `references/`(필요 시 로드되는 문서), `assets/`(템플릿·이미지·데이터). `SKILL.md` 가 skill 루트 기준 상대 경로로 참조 | 같은 문서 **강** |
| — | 내장 명령 | `/create-skill` (새 skill 생성), **`/migrate-to-skills`** (적격 dynamic rules·slash commands → skills 변환) | 같은 문서 **강** |

### C. 커스텀 슬래시 명령 · 규칙 파일 · 확장

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| C1 | 커스텀 명령 | "Commands are markdown files that define a focused workflow or action." / "Reusable prompts you invoke with `/` in Agent chat." 홈 경로 **`~/.cursor/commands/`** — 에디터와 legacy CLI가 읽고 **Hosted Cloud Agents는 읽지 않음** | [customize-cursor](https://docs.grok.com/build/agents-window/customize-cursor) **강** |
| C1 | 프로젝트 경로·인자 문법 | **자료에 없음.** Agents Window 전용 commands 문서 페이지가 사이트맵에 없고, `~/.cursor/commands/` 외의 경로와 인자 전달 문법을 적은 곳을 찾지 못했다. (`/build/modes-and-commands` 는 **Terminal UI 전용** 문서임을 본문이 명시) | **강**(없음 확인) |
| C2 | 프로젝트 규칙 | `.cursor/rules` 의 **`.mdc`** 파일, 버전 관리 대상. **같은 폴더의 평범한 `.md` 는 Agents Window가 무시**. 하위 폴더 허용 — 예: `.cursor/rules/frontend/components.mdc` | [rules](https://docs.grok.com/build/agents-window/rules) **강** |
| C2 | frontmatter | `description`, `globs`, `alwaysApply` | 같은 문서 **강** |
| C2 | 규칙 타입(드롭다운 라벨) | **"Always Apply"** / **"Apply Intelligently"** / **"Apply to Specific Files"** / **"Apply Manually"**(`@my-rule` 로 멘션) — 과거의 Always / Auto Attached / Agent Requested / Manual 과 **라벨이 바뀌었다** | 같은 문서 **강** |
| C2 | frontmatter 동작 | `alwaysApply: true` → 항상 포함, globs·description 무시 / `false` + `globs` → 매칭 파일이 컨텍스트에 있을 때 자동 첨부 / `false` + `description` 만 → 관련 시 에이전트가 끌어옴 / `false` + 둘 다 없음 → `@` 멘션 시에만 | 같은 문서 **강** |
| C2 | 규칙 생성 | 채팅에서 **`/create-rule`** → `.cursor/rules` 에 저장. 또는 **Customize → Rules** 에서 프로젝트 옆 **New** | 같은 문서 **강** |
| C2 | 사용자 규칙 | **Customize → Rules** 에서 정의, 전 프로젝트 적용. **파일 위치는 자료에 없음** | 같은 문서 **중** |
| C2 | **AGENTS.md** | **지원.** 프로젝트 루트에 메타데이터 없는 순수 마크다운. **하위 디렉터리도 지원** — 중첩 파일은 부모와 합쳐지고 더 구체적인 쪽이 우선 | 같은 문서 **강** |
| C2 | `.cursorrules` | **자료에 없음** (rules 문서가 언급하지 않음) | **강**(없음 확인) |
| C2 | 팀 규칙 | Grok Dashboard(`grok.com/dashboard/rules`), Team·Enterprise 플랜. 옵션 **"Enable this rule immediately"**, **"Enforce this rule"** — enforce된 규칙은 Customize에서 끌 수 없음. glob 지원. 우선순위 **Team Rules → Project Rules → User Rules** | 같은 문서 **강** |
| C3 | 플러그인 | "Distributable bundles that package **rules, skills, subagents, commands, MCP servers, and hooks**." Grok Build Marketplace 또는 team marketplace에서 설치. 로컬 플러그인은 `~/.cursor/plugins/local/` (로컬 import 허용 시에만 로드). Customize에 인기 플러그인·skill·MCP **리더보드** 표시 | [customize-cursor](https://docs.grok.com/build/agents-window/customize-cursor) **강** |
| C3 | 기타 홈 경로 | subagents `~/.cursor/agents/` · hooks `~/.cursor/hooks.json` · MCP `~/.cursor/mcp.json` · plugins `~/.cursor/plugins/local/` | 같은 문서 **강** |
| C4 | 명령과 skill의 통합 | **통합 방향이 명시적이다.** ① Customize가 plugins·skills·MCPs·subagents·rules·commands·hooks를 **한 화면에서** 관리 ② 플러그인이 이 전부를 하나로 묶어 배포 ③ **`/migrate-to-skills`** 가 dynamic rules와 slash commands를 **skill로 변환** ④ skill 자체를 Custom Mode로 승격 가능 | **강** |

---

## 2. GitHub Copilot — VS Code agent mode

출처: `https://code.visualstudio.com/docs/agents/*`, `https://code.visualstudio.com/docs/copilot/customization/*`
**§0.3의 harness 구분이 이 절 전체에 걸린다.**

### A. MCP

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| A1 | 명령 팔레트 | **"Chat: Open Customizations"**(Agent Customizations 에디터 열기) · **"MCP: Browse MCP Servers"** · **"MCP: Add Server"**(가이드 흐름) · **"MCP: List Servers"**(서버 선택 후 동작 또는 **Show Output**) · **"MCP: Reset Trust"**(에디터 관리 MCP trust 초기화 — Workspace Trust나 Copilot 런타임 도구 승인은 초기화하지 않음) · **"MCP: Open Remote User Configuration"** | [mcp-servers](https://code.visualstudio.com/docs/copilot/customization/mcp-servers), [manage-mcp-servers](https://code.visualstudio.com/docs/agents/run/manage-mcp-servers) **강** |
| A1 | 전제 조건 | AI features 활성화 + 로컬 폴더 열기 + **Session Target** 드롭다운에서 **Copilot** 선택 | **강** |
| A1 | 마켓플레이스 | "Chat: Open Customizations" → **Browse** → **GitHub Feed**(Experimental). 이름 또는 **`@type:mcp`** 로 검색 후 **Install**. 조직 정책으로 제한 가능 | **강** |
| A1 | 설치 소스 | "MCP: Add Server" 가 제공: **Add from another application**, **NPM Package**, **Pip Package**, **Docker Image**. 패키지 기반은 **모델이 설정을 생성**하므로 승인 전 검토 필요 | **강** |
| A1 | URL로 추가 | Customizations → **MCP Servers** → **User** 그룹의 **Add Server (+)** → **HTTP (HTTP or Server-Sent Events)** → 엔드포인트 → 서버 ID → **Global > Copilot Global** | **강** |
| A1 | 명령으로 추가 | **Command (stdio)** 선택 후 실행 명령 입력. 문서 예: `npx -y @playwright/mcp@latest`, 서버 ID `playwright`, Node.js 18+ 필요 | **강** |
| A1 | 설치 목록 UI | ① **Agent Customizations** 에디터의 **MCP Servers** 섹션 — enabled 토글 + 줄임표(**...**) 메뉴 ② **Extensions view** 의 **MCP SERVERS - INSTALLED** 섹션(제거용) | **강** |
| A1 | 서버 동작(... 메뉴) | **Start Server** / **Stop Server** / **Restart Server** / **Authenticate** / **Enable**·**Disable** / **Uninstall** / **Show Output**. Disable은 Stop과 별개이며, 범위는 서버·harness에 따라 global / workspace / session | **강** |
| A2 | **설정 파일 (Copilot harness)** | 사용자: **`$COPILOT_HOME/mcp-config.json`** (`COPILOT_HOME` 미설정 시 **`~/.copilot/mcp-config.json`**) / 워크스페이스: 루트의 **`.mcp.json`** (팀 공유). 런타임이 **직접** 읽는 portable 형식 | [mcp-configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration) **강** |
| A2 | 설정 파일 (Local, deprecated) | `.vscode/mcp.json`(워크스페이스), 사용자 프로필 `mcp.json`. 문서가 **새 Copilot 설정에는 쓰지 말라고 명시** | 같은 문서 **강** |
| A2 | **최상위 키가 둘로 갈림** | portable(Copilot): **`"mcpServers"`** / editor-managed(Local): **`"servers"`** + 선택 **`"inputs"`** + 선택 **`"sandbox"`** | 같은 문서 **강** |
| A2 | portable 서버 필드 | `type`: `"stdio"`/`"http"`/`"sse"`, `command`·`args`(stdio), `env`(문자열 값), `cwd`(사용자 설정 형식에서만), `url`·`headers`(HTTP/SSE), `tools`: `["*"]` 또는 이름 목록, `oauthClientId`(평탄한 필드) | 같은 문서 **강** |
| A2 | editor-managed 서버 필드 | `type`, `command`(stdio 필수), `args`, `cwd`, `env`, `envFile`, `dev`(`watch`·`debug`), `sandboxEnabled`(macOS·Linux), `sandbox`(`filesystem`: `allowWrite`/`denyRead`/`denyWrite`, `network`: `allowedDomains`/`deniedDomains`), `url`(HTTP/SSE 필수), `headers`, `oauth`(`clientId`; client secret은 `mcp.json` 밖에 별도 저장). Unix 소켓·named pipe URL 허용 — 예 `unix:///path/to/server.sock` | 같은 문서 **강** |
| A2 | 변수 치환 | editor-managed: `${workspaceFolder}`, `${userHome}`, `${input:id}`, `${env:NAME}` / portable: **`${NAME}`**, **`${NAME:-default}`** (맨 `$NAME` 은 VS Code 클라이언트가 리터럴로 취급) | 같은 문서 **강** |
| A3 | 비밀값 입력(inputs) | **editor-managed 전용.** `id`(필수), `type`(필수): `promptString`/`pickString`/`command`, `description`, **`password`**(입력 숨김, 기본 false), `default`, `options`(`pickString` 필수), `command`. **portable 파일은 inputs 미지원**이며, inputs가 필요한 서버는 **Copilot 세션으로 전달되지 않음** | 같은 문서 **강** |
| A3 | 인증 | 로그인 필요한 서버는 **Authenticate** 동작이 나타남. HTTP 서버는 배포자 안내를 따름. 가이드 흐름에서 입력 요청이 뜨면 **"Don't enter passwords or API keys in these forms"** 라고 문서가 경고 | **강** |
| A3 | OAuth 흐름 | **문서가 OAuth를 명시적으로 서술하지 않음** (`oauth.clientId`·`oauthClientId` 필드만 존재) | **중** |
| A4 | 도구 승인 UI | 프롬프트 버튼: **"Allow Once"** / **"Skip"**. 범위 선택: **"In this Session"** / **"Always Allow"**. 웹 fetch는 **"Always Allow Fetching"**. 샌드박스는 **"Allow Outside Sandbox"** | [approvals](https://code.visualstudio.com/docs/agents/run/approvals) **강** |
| A4 | 승인 범위 | Allow Once는 저장 안 함 / In this Session은 그 세션 계속·재개 시에만(새 세션엔 적용 안 됨) / Always Allow는 **같은 Agent Host의 이후 세션까지** 지속. Local 세션은 session·workspace·user profile 단위로 저장 가능 | 같은 문서 **강** |
| A4 | 권한 레벨(Copilot) | **"Manual permissions"**(기본) / **"Assisted permissions"** / **"Allow all"** | 같은 문서 **강** |
| A4 | 승인 관련 명령 | **"Chat: Manage Tool Approval"**, **"Chat: Reset Tool Confirmations"** | 같은 문서 **강** |
| A4 | 자동 승인 설정 키 | `chat.defaultConfiguration`(`"approvals"` 포함 — 새 Copilot 세션 시작 레벨) · `chat.tools.terminal.autoApprove`(명령 패턴 → `true`/`false`) · `chat.tools.terminal.enableAutoApprove` · `chat.tools.terminal.ignoreDefaultAutoApproveRules`(실험) · `chat.tools.urls.autoApprove` · **`chat.tools.global.autoApprove`**(모든 워크스페이스에서 일반 도구 확인 생략) · `chat.tools.eligibleForAutoApproval` · `chat.permissions.assisted.instructions` · `chat.permissions.default`(Local 전용) · `chat.autopilot.advanced.enabled`(실험) | 같은 문서 **강** |
| A4 | Workspace Trust 연동 | 워크스페이스 `.vscode/mcp.json`·`.mcp.json` 의 서버는 **Workspace Trust를 상속**. Restricted mode에서는 **시작 불가** | [manage-mcp-servers](https://code.visualstudio.com/docs/agents/run/manage-mcp-servers) **강** |
| A4 | sampling 승인 | **"Allow Once"** / **"Always Allow for This Server"** / **"Skip"**. 서버를 신뢰하거나 도구를 켜는 것이 **sampling 권한을 주지는 않음** | 같은 문서 **강** |
| A4 | **도구 개수 상한** | **128개 — 단 Local harness에만 해당.** 초과 시 `"Cannot have more than 128 tools per request"`. 실험 설정 **`github.copilot.chat.virtualTools.threshold`** 가 도구 그룹화(on-demand discovery) 시점을 제어하고 **`0` 이면 그룹화 해제**. **Copilot harness에서 초과 시 동작은 자료에 없음** | [tools](https://code.visualstudio.com/docs/agents/run/tools) **강** |
| A4 | 개별 도구 on/off | Agent Customizations의 **Tools** 탭 — 그룹을 펼쳐 개별 도구 변경. 선택은 harness 단위로 창·사용자 프로필을 넘어 유지되고, **원격 세션은 원격 호스트·harness별로 별도 선택**. Copilot harness에서는 서버의 `tools` 목록으로 제한 | 같은 문서 **강** |
| A5 | **MCP resources** | **자료에 없음.** `#` 멘션·Add Context 문서(`copilot-chat-context`)와 MCP 관리 문서 **어느 쪽도** MCP resource 첨부를 다루지 않음. 참고로 **MCP Apps**(Experimental, `chat.mcp.apps.enabled`)는 도구 결과 옆에 폼·시각화를 띄움 | **강**(없음 확인) |
| A6 | **MCP prompts** | **자료에 없음.** `/mcp.server.prompt` 류 표기 형식을 어느 문서에서도 확인하지 못함 | **강**(없음 확인) |
| — | 기타 MCP 설정 키 | `chat.mcp.discovery.enabled`(다른 앱 설정 발견) · `chat.mcp.autostart`(실험) · `chat.mcp.serverSampling` · `chat.mcp.access`(사용 가능한 서버 제한) · `chat.mcp.workspaceRootConfig.enabled`(실험 — 가이드 설정에서 루트 `.mcp.json` 제안) · `chat.mcp.apps.enabled`(실험) · `chat.agent.sandbox.mcpServers` · `accessibility.verbosity.mcpServerConfiguration` | [mcp-configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration) **강** |

### B. Skills — 있음, 그리고 prompt files를 대체하는 방향

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| B1 | 목록 보기 | **Agent Customizations** 에디터가 선택된 harness에 맞는 생성 위치를 제공. 상세 발견·생성·검증 절차는 별도 "Use Agent Skills in VS Code" 문서로 넘김(이 reference 페이지에는 Skills 섹션 UI·명령 팔레트 서술 없음) | [agent-skills-reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) **중** |
| B2 | 호출 방식 | 기본은 **모델 자동 로드**. 사용자도 채팅의 **`/` 메뉴**에서 슬래시 명령으로 호출. 플러그인 배포 skill은 **접두사** — 예 **`/my-plugin:test-runner`** | 같은 문서 **강** |
| B2 | 호출 제어 frontmatter | `user-invocable`(기본 `true`; `false` 면 `/` 메뉴에서 숨김) · `disable-model-invocation`(기본 `false`; `true` 면 슬래시 명령으로만) | 같은 문서 **강** |
| B3 | 설치·공유 | 프로젝트 skill은 저장소에 커밋해 공유, 개인 skill은 홈 디렉터리. **확장**은 `package.json` 의 **`chatSkills`** contribution point로 기여(`path` 가 `SKILL.md` 를 가리킴 — 예 `./skills/my-skill/SKILL.md`, 구조는 `skills/<name>/SKILL.md`). **플러그인**은 플러그인 이름이 명령 접두사가 됨. 이 페이지에는 마켓플레이스·git 설치 서술 없음 | 같은 문서 **강** |
| B4 | **경로 (harness별)** | **Copilot**: 프로젝트 `.github/skills/` · 개인 `~/.copilot/skills/` / **Anthropic Claude**: `.claude/skills/` · `~/.claude/skills/` / **OpenAI Codex**: `.agents/skills/` · `~/.agents/skills/` (이 통합은 `.github/skills/` 도 발견) / **Local**(deprecated): `.github/skills/` · `~/.copilot/skills/` | 같은 문서 **강** |
| B4 | **`.claude/skills` 읽는가** | **harness에 달렸다.** 표가 "a supported project and personal location for each harness, **not every directory it recognizes**"라고 단서를 달고, **Local 세션은 `.claude/skills/`·`.agents/skills/`(프로젝트)와 `~/.claude/skills/`·`~/.agents/skills/`(개인)도 읽는다**고 명시. 반면 **Copilot harness가 `.claude/skills/` 를 읽는지는 문서가 말하지 않음** | 같은 문서 **강**(Local) / **자료에 없음**(Copilot harness) |
| B5 | agentskills.io 스펙 | 따른다. "Agent Skills is an open standard that enables portability across different AI agents." 확장 기여 skill은 **agentskills.io 의 "Agent Skills specification"을 따라야 함**. 표준 섹션이 나열하는 지원 범위: GitHub Copilot in VS Code(chat·agent mode), GitHub Copilot CLI, GitHub Copilot app, 실험적 OpenAI Codex 통합 | 같은 문서 **강** |
| B5 | frontmatter | `name`(필수, 소문자·숫자·하이픈, **최대 64자**, **부모 디렉터리명과 일치 필수**; 잘못된 문자는 **조용히 로드 실패**) · `description`(필수, **최대 1024자**) · `argument-hint`(선택) · `user-invocable` · `disable-model-invocation` · **`context: fork`**(선택·실험 — skill을 subagent에서 실행, `github.copilot.chat.skillTool.enabled` 필요). **`license`·`allowed-tools` 는 이 페이지에 없음** | 같은 문서 **강** |
| B5 | 번들 파일 | 본문에서 마크다운 링크 또는 **`#file:`** 로 `SKILL.md` 기준 상대 경로 참조(예 `./test-template.js`). `~` 는 홈. 이식성을 위해 `/` 구분자 | 같은 문서 **강** |

### C. 커스텀 슬래시 명령 · 규칙 파일 · 확장

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| C1 | **prompt files (Local 전용·레거시)** | **`.prompt.md`** 확장자 마크다운. 워크스페이스 **`.github/prompts`**, 사용자는 VS Code 프로필 사용자 데이터. frontmatter: `description` · **`name`**(`/` 뒤 이름, 기본은 파일명) · **`argument-hint`** · **`agent`**(`ask`/`agent`/`plan`/커스텀 에이전트명) · `model` · `tools`(**`<server name>/*`** 로 MCP 서버 전체 지정 가능; tool-set 참조는 deprecated) | [prompt-files](https://code.visualstudio.com/docs/copilot/customization/prompt-files) **강** |
| C1 | 호출·인자 | 채팅에서 **`/` + 이름** — 예 **`/review-api-security src/api`**. **이름 뒤 텍스트가 입력으로 전달**. 변수: **`${input:variableName}`**, **`${input:variableName:placeholder}`**, `${selection}`. 파일·도구 참조: **`#file:`**, **`#tool:<tool-name>`**. (`${file}`·`$ARGUMENTS` 는 문서에 없음) | 같은 문서 **강** |
| C1 | 명령 팔레트 | **"Chat: New Prompt File"** / **"Chat: New Untitled Prompt File"** / **"Chat: Run Prompt"** / **"Chat: Open Customizations"**. 에디터 제목 영역의 **재생 버튼**으로도 실행. 동기화는 "Settings Sync: Configure" → **"Prompts and Instructions"** | 같은 문서 **강** |
| C1 | 관련 설정 | `chat.promptFilesRecommendations`(prompt를 추천 동작으로 표시), `chat.useCustomizationsInParentRepositories`(모노레포 발견). **`chat.promptFilesLocations` 는 이 문서에 없음** | 같은 문서 **강** |
| C1 | **이 체계의 수명** | prompt file은 **Local harness 세션에서만 동작**하고, Local은 **2027년 2월 제거**. 문서가 **"새 재사용 워크플로는 agent skill로 만들라"**, **"prompt file을 Copilot harness용 skill로 변환하라"** 고 권고 | 같은 문서 **강** |
| C2 | 프로젝트 지시 파일 (harness별) | **Copilot**: `.github/copilot-instructions.md` 또는 **`AGENTS.md`** / **Anthropic Claude**: **`CLAUDE.md`** / **OpenAI Codex**: **`AGENTS.md`** / **Local**(deprecated): `.github/copilot-instructions.md` 또는 `AGENTS.md`. 문서가 `AGENTS.md` 를 **Codex 전용이 아니라 cross-agent 포맷**으로 서술 | [custom-instructions](https://code.visualstudio.com/docs/copilot/customization/custom-instructions) **강** |
| C2 | 타깃 지시 파일 | **Copilot·Local**: **`.github/instructions/<name>.instructions.md`** — frontmatter **`applyTo`** 가 파일 패턴(예 `applyTo: 'tests/**/*.py'`, 워크스페이스·프로젝트 루트 기준), **`description`** 은 **Local 세션에서만** task 기반 발견을 활성화 / **Claude**: **`.claude/rules/<name>.md`** — frontmatter **`paths`**(프로젝트 루트 기준 패턴; 없으면 일반 적용) / **Codex**: 하위 디렉터리의 중첩 **`AGENTS.md`**(예 `tests/AGENTS.md`), frontmatter 없음, 저장소 루트→작업 디렉터리 순으로 로드 | 같은 문서 **강** |
| C2 | 사용자·조직 범위 | 사용자: Agent Customizations 에디터의 **User** 옆 **`+`** (**파일 경로는 문서에 없음**) / 조직: "centrally managed guidance for supported experiences"(경로·설정 없음) | 같은 문서 **중** |
| C2 | UI | **"Chat: Open Customizations"** → **Instructions**. **Workspace 옆 `+`** 로 프로젝트 지시 파일 생성·열기(타깃 파일은 폴더 선택). 채팅 입력의 **Add Context (`+`)** 로 기존 지시 파일을 **한 요청에만** 첨부 | 같은 문서 **강** |
| C2 | 설정 키·기타 | `chat.useAgentsMdFile`, `github.copilot.chat.codeGeneration.useInstructionFiles` 는 **이 페이지에 나열되지 않음**(reference 섹션으로 넘김). **`GEMINI.md` 는 언급 없음** | **강**(없음 확인) |
| C3 | **플러그인 체계** | 매니페스트 **`plugin.json`**(패키지 루트). Agent Plugins 1.0 키: `$schema`(필수, `"https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"`), `name`(필수), `version`, `description`, `author`, `homepage`, `repository`, `license`, `keywords`, `extensions` | [agent-plugin-reference](https://code.visualstudio.com/docs/agents/reference/agent-plugin-reference) **강** |
| C3 | 포맷별 매니페스트 경로 | Agent Plugins 1.0 / Copilot: `plugin.json` · **Claude: `.claude-plugin/plugin.json`** · 레거시 OpenPlugin: `.plugin/plugin.json` | 같은 문서 **강** |
| C3 | 번들 내용 | 표준(Agent Plugins 1.0): **MCP 서버 + skills**. Copilot 전용 추가: `com.github.copilot/` 아래 **`agents/`**(커스텀 에이전트), **`commands/`**(슬래시 명령), **`rules/`**, **`hooks/hooks.json`**, automation 템플릿(`automations/` 의 `*.automation.md`) | 같은 문서 **강** |
| C3 | 폴더 레이아웃 | `skills/`(각각 `SKILL.md`) · `mcp.json` · `automations/` · `com.github.copilot/` · `scripts/` | 같은 문서 **강** |
| C3 | 플러그인 MCP | `mcp.json`(Agent Plugins) 또는 루트 `.mcp.json`(Claude 스타일, 최상위 `mcpServers`). 루트 토큰: **`${PLUGIN_ROOT}`**, **`${CLAUDE_PLUGIN_ROOT}`**, **`${PLUGIN_DATA}`**(업데이트를 넘어 유지되는 쓰기 가능 상태) | 같은 문서 **강** |
| C3 | 설치 | 마켓플레이스 소스 형식: `owner/repo` 약칭(`#<ref>` 가능) · `.git` 로 끝나는 HTTPS git 리모트 · SCP 형식 git 리모트 · `file:///` 경로. 플러그인 식별자 **`<plugin>@<marketplace>`** | 같은 문서 **강** |
| C3 | 설치 설정 키 | **`chat.plugins.marketplaces`** · **`chat.pluginLocations`**(로컬 디렉터리를 `true`/`false` 로 등록, 실험) · `.claude/settings.json` 과 `.github/copilot/settings.json` 의 **`extraKnownMarketplaces`**, **`enabledPlugins`** | 같은 문서 **강** |
| C3 | 플러그인 명령 | `/plugin list` · `/plugin install <source>` · `/plugin update <plugin>` · `/plugin enable <plugin>` · `/plugin disable <plugin>` · `/plugin uninstall <plugin>` · `/plugin marketplace list` · `/plugin marketplace browse <name>` · `/plugin marketplace add <source>` · `/plugin marketplace update [name]` · `/plugin marketplace remove <name> [--force]` | 같은 문서 **강** |
| C4 | **명령과 skill의 통합** | **통합되는 중이고, 방향은 skill 쪽이다.** ① skill과 prompt file이 **같은 `/` 메뉴에 나란히** 노출 ② 문서가 새 워크플로는 skill로 만들라고 **명시적으로 권고** ③ prompt file은 Local 전용이고 Local은 2027-02 제거 ④ 단 Copilot 플러그인은 `com.github.copilot/commands/` 로 **슬래시 명령을 여전히 별도 번들**하므로 완전 통합은 아니다 | **강** |
| — | 커스터마이즈 종류 전체 | Instructions / Skills / Custom agents / Tools·integrations(MCP·connectors) / Hooks / Plugins. **Hooks만 모델 요청 없이 harness가 결정론적으로 실행**. 플러그인이 나머지를 묶고 마켓플레이스가 발견을 돕는다. 문서 권고: 공유 규약은 instructions, 작업 절차는 skills, 역할 지침은 custom agents | [concepts/customization](https://code.visualstudio.com/docs/agents/concepts/customization) **강** |

---

## 3. GitHub Copilot — cloud agent (구 coding agent) · 저장소 설정

출처: `https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers`, `https://docs.github.com/en/copilot/reference/custom-agents-configuration`

VS Code 안이 아니라 **GitHub.com 저장소 설정 화면**에서 구성한다. 사용자 관점에서 IDE와 가장 크게 다른 지점이다.

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| A1 | 설정 UI 경로 | 저장소 메인 → **Settings** 탭(안 보이면 **More** 드롭다운) → 사이드바 **"Code, planning, and automation"** 아래 **Copilot** → **MCP servers**. "Model Context Protocol (MCP)" 페이지의 **MCP configuration** 섹션에 JSON 입력 → **Save MCP configuration**. **저장 시 문법 검증** | [configure-mcp-servers](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers) **강** |
| A2 | 최상위 키 | **`mcpServers`** — 키가 서버 이름, 값이 그 서버 설정 객체 | 같은 문서 **강** |
| A2 | 모든 서버 필수 필드 | **`tools`**(`string[]`) 와 **`type`**: `"local"` / `"stdio"` / `"http"` / `"sse"` | 같은 문서 **강** |
| A2 | 로컬 / 원격 | 로컬: `command`·`args` 필수, `env` 선택 / 원격: `url` 필수, `headers` 선택 | 같은 문서 **강** |
| A4 | **도구 allowlist 필수** | `tools` 가 활성화할 도구를 나열. **`"*"` 는 전체 허용**. 문서는 **읽기 전용 도구만 골라 allowlist 하기를 권고** | 같은 문서 **강** |
| A4 | 승인 UI | **없다.** 설정되면 "Copilot can use the server's tools **autonomously without asking for approval**" | 같은 문서 **강** |
| A1 | 기본 서버 | **GitHub MCP server** 와 **Playwright MCP server** 가 **기본 활성** | 같은 문서 **강** |
| A3 | 비밀값 | **`COPILOT_MCP_`** 로 시작하는 Agents secrets/variables만 사용 가능(조직 또는 저장소 수준). 문자열 필드에서 **`$VAR`**, **`${VAR}`**, **`${VAR:-default}`** 로 참조. **`tools`·`type` 을 제외한 모든 string / string[] 필드**가 치환 지원 | 같은 문서 **강** |
| A5/A6 | **resources·prompts** | **지원하지 않는다.** "Only MCP tools are supported. Resources and prompts are not." | 같은 문서 **강** |
| A3 | OAuth 원격 서버 | 저장소 설정·custom agent 프로필의 서버는 **OAuth 원격 서버 현재 미지원** | 같은 문서 **강** |
| — | 적용 범위 | 저장소 설정은 **Copilot cloud agent(automation 포함) 와 Copilot code review 가 공유**. code review는 **`annotations.readOnlyHint` 가 `true`** 인 도구만 사용. 끄려면 Settings > Copilot > Code review 토글 | 같은 문서 **강** |
| C | **custom agents** | 파일명에서 `.md` 또는 **`.agent.md`** 를 뗀 이름으로 레벨 간 중복 제거. **디렉터리 경로는 이 reference 페이지에 없음**(`.github/agents/` 는 미확인). 우선순위는 **"the lowest level configuration takes precedence"** — 저장소 > 조직 > 엔터프라이즈 | [custom-agents-configuration](https://docs.github.com/en/copilot/reference/custom-agents-configuration) **강**(내용) / **자료에 없음**(경로) |
| C | custom agent frontmatter | `name`(선택) · **`description`(필수)** · **`target`**: `vscode` / `github-copilot`(미설정 시 둘 다) · `tools` · `model` · `disable-model-invocation`(기본 `false`) · `user-invocable`(기본 `true`) · `infer`(**retired**) · **`mcp-servers`**(객체, **VS Code 등 IDE 에이전트에서는 미사용**) · `metadata`(IDE 미사용). 본문 프롬프트 **최대 30,000자** | 같은 문서 **강** |
| C | tools 지정 문법 | 생략 또는 `tools: ["*"]` → 전체 / 별칭: `execute`, `read`, `edit`, `search`, `agent`, `web`, `todo` / MCP 도구는 **`server-name/tool-name`** 또는 **`server-name/*`** / `tools: []` → 전부 비활성. 모르는 이름은 무시 | 같은 문서 **강** |
| C | custom agent의 MCP | `mcp-servers` 는 저장소 JSON 형식의 YAML 버전. **`stdio` 가 `local` 로 매핑**. 비밀값은 **`${{ secrets.NAME }}`** / **`${{ vars.NAME }}`** | 같은 문서 **강** |
| C | 선택·호출 | `disable-model-invocation: true` → 수동 선택 필수 / `user-invocable: false` → 수동 선택 불가, 프로그램 접근만. **GitHub.com에서는 `argument-hint`·`handoffs` 무시**. JetBrains·Eclipse·Xcode는 public preview | 같은 문서 **강** |
| — | 버전 관리 | 프로필 파일의 **Git commit SHA** 기준. 작업은 해당 저장소·브랜치의 최신 프로필 버전 사용 | 같은 문서 **강** |

---

## 4. Cline

출처: `https://docs.cline.bot` + 저장소 `cline/cline` `v4.1.28` (`cbc7d1419a74464c622117a740fdfe87a5e0a7b2`)

### 4.0 읽기 전에 — 설정 레이아웃이 `.cline/` 로 세대교체되었다 (강)

`docs/getting-started/config.mdx` (태그 고정)가 전체 레이아웃을 한 번에 보여 준다. 전역은 **`~/.cline/`**, 프로젝트는 **`.cline/`** 이고, **`.clinerules/` 는 "older layout"** 으로 호환 유지된다.

```text
~/.cline/
  data/settings/providers.json          # API 키·프로바이더
  data/settings/global-settings.json
  data/settings/cline_mcp_settings.json # MCP 설정
  rules/  workflows/  hooks/  skills/  agents/  plugins/  cron/
~/Documents/Cline/                      # 호환용 추가 탐색 경로
  Rules/  Hooks/  Plugins/  Workflows/
.cline/                                 # 프로젝트
  rules/  workflows/  skills/  hooks/  agents/  plugins/
```

문서 원문: "In a project, Cline also reads the older `.clinerules/` layout (rules, plus its `workflows/`, `skills/` and `hooks/` folders), `AGENTS.md` at the project root, and skills in `.agents/skills/`. Globally, it also reads `~/.agents/AGENTS.md` and skills in `~/.agents/skills/`."

소스에서도 레거시 상수가 그대로 확인된다 — `apps/vscode/src/core/storage/disk.ts:24` 와 `apps/vscode/src/core/context/instructions/user-instructions/rule-helpers.ts:152` 가 모두 `workflows: ".clinerules/workflows"`.

### A. MCP

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| A1 | 패널 | Cline 패널 상단 툴바의 **MCP Servers 아이콘**(쌓인 서버 모양) | [mcp-overview](https://docs.cline.bot/mcp/mcp-overview) **강** |
| A1 | 수동 설정 | **Configure** 탭 하단의 **"Configure MCP Servers"** → 확장의 MCP 설정 JSON이 열리고 `mcpServers` 아래에 추가 | 같은 문서 **강** |
| A1 | 원격 서버 추가 | **Remote Servers** 탭에서 Server Name / Server URL / Transport Type 입력 → **Add Server**. Transport Type은 **"Streamable HTTP"**(권장) 와 **"SSE (Legacy)"** | 같은 문서 **강** |
| A1 | 관리 | MCP 설정에서 서버 enable/disable, 무응답 서버 **restart**, **request timeout** 설정, 제거 | 같은 문서 **강** |
| A1 | **마켓플레이스** | 문서의 MCP 개요 페이지는 **Marketplace 탭을 서술하지 않는다**. 그러나 소스에는 마켓플레이스가 살아 있다 — `apps/vscode/src/core/controller/marketplace/` (`getMarketplaceCatalog.ts`, `uninstallMarketplaceEntry.ts`, `listMarketplaceLocalInstalledEntries.ts` 등)와 `marketplace-helpers.ts:43` 의 **`type MarketplaceType = "mcp" \| "skill" \| "plugin"`**. 즉 **MCP·skill·plugin 세 종류를 다루는 마켓플레이스가 코드에 존재**하고 문서가 뒤처진 상태 | 소스 **강** / 문서 **없음** |
| A2 | 설정 파일 | CLI 기준 **`~/.cline/data/settings/cline_mcp_settings.json`**. 환경변수 **`CLINE_MCP_SETTINGS_PATH`** 로 위치 재지정 | [mcp-overview](https://docs.cline.bot/mcp/mcp-overview) **강** |
| A2 | 최상위 키 | **`mcpServers`** | 같은 문서 **강** |
| A2 | stdio 키 | `command`, `args`, `env`(API 키 등), `disabled`, **`autoApprove`** | 같은 문서 **강** |
| A2 | 원격 키 | `url`, `headers`, `type`, `disabled`, `autoApprove` | 같은 문서 **강** |
| A2 | `type` 값 | **`"streamableHttp"`**(권장) / **`"sse"`**(레거시). **생략 시 `sse` 로 기본값**이므로 `streamableHttp` 를 명시해야 함 | 같은 문서 **강** |
| A2 | 타임아웃 | `timeout` 키 / UI에서 request timeout 조절 | 같은 문서 **강** |
| A3 | 인증 | 원격은 `headers` 로 자격 증명(예 Bearer 토큰 `Authorization` 헤더). 비밀값은 환경변수에 저장 권장 | 같은 문서 **강** |
| A3 | OAuth | 문서상 **CLI에서만** 서술 — `cline mcp` 위저드의 **Authorize OAuth** 동작이 원격 서버 브라우저 인증을 실행·재실행. (소스에는 `McpOAuthAuthStatus` 타입이 있어 확장에서도 상태를 다루는 것으로 보이나, **확장 UI 흐름은 문서에 없음**) | 문서 **강**(CLI) / 확장 UI **자료에 없음** |
| A4 | 자동 승인 | **`autoApprove`** = 서버별 배열. 문서는 안전한 도구로만 제한하라고 권고 | 같은 문서 **강** |
| A4 | 승인 UI 범주 | Auto Approve 권한 표: **"Read project files"** / **"Read all files"** · **"Edit project files"** / **"Edit all files"** · **"Execute safe commands"** / **"Execute all commands"** · **"Use the browser"** · **"Use MCP servers"**(MCP 도구와 **리소스** 포함) · **"Enable notifications"**. "all files"·"all commands"는 **기본 토글이 켜져 있을 때만** 확장 적용 | [auto-approve](https://docs.cline.bot/features/auto-approve) **강** |
| A4 | YOLO mode | Cline Settings → **Features** → **"YOLO Mode"** 체크. 파일 작업·터미널·브라우저·MCP 도구·모드 전환(Plan→Act)을 **전부 자동 승인**. **확인 다이얼로그 없음** | 같은 문서 **강** |
| A4 | 도구 개수 상한 | **자료에 없음** | **강**(없음 확인) |
| A5 | **MCP resources** | **프로토콜은 지원, 전용 멘션 UI는 없음.** 소스에 `McpResource`·`McpResourceTemplate` 타입(`apps/vscode/src/shared/mcp.ts:54,61`)과 **`access_mcp_resource`** 도구(`apps/vscode/src/shared/tools.ts:20`)가 있다. 반면 채팅 `@` 컨텍스트 메뉴의 선택지는 `apps/vscode/webview-ui/src/utils/context-mentions.ts:82` 의 enum이 전부다 — **`File`, `Folder`, `Problems`, `Terminal`, `URL`, `Git`** 뿐이고 **MCP resource 항목이 없다**. 즉 사용자가 `@` 로 붙이는 게 아니라 **모델이 도구로 읽는다** | 소스 **강** |
| A6 | **MCP prompts** | **슬래시 명령으로 노출된다. 표기 형식 `/mcp:<server-name>:<prompt-name>`.** `apps/vscode/webview-ui/src/utils/slash-commands.ts:77` 의 `getMcpPromptCommands()` 가 **`status === "connected"`** 인 서버의 `prompts` 를 순회해 `name: \`mcp:${server.name}:${prompt.name}\`` 로 만들고 `section: "mcp"` 로 분류. 같은 파일의 주석도 "Colons are allowed to support MCP prompt commands like `/mcp:server:prompt`" 라고 적는다. 슬래시 명령 정규식: `/(^|\s)(\/[a-zA-Z0-9_.:@-]+)(?=\s\|$)/` | 소스 **강** |

### B. Skills — 있음, `.claude/skills` 를 읽는다

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| B1 | 목록 보기 | Cline 패널 하단, **모델 선택기 왼쪽의 저울(scale) 아이콘** → **Skills** 탭 | [skills](https://docs.cline.bot/customization/skills) **강** |
| B1 | 생성·토글 | **"New skill..."** 로 템플릿 `SKILL.md` 생성. 각 skill에 **enable/disable 토글**, 발견 시 기본 활성 | 같은 문서 **강** |
| B2 | 호출 방식 | **둘 다.** ① 자동: Cline이 description을 보고 **`skills` 도구**로 활성화 ② 사용자: 채팅에 `/` 입력 후 skill 명령 선택(예 **`/aws-deploy`**) → `SKILL.md` 즉시 로드 | 같은 문서 + [using-commands](https://docs.cline.bot/core-workflows/using-commands) **강** |
| B3 | 설치·공유 | UI에서 생성하거나 디렉터리에 직접 만들면 **자동 감지**. 팀 공유는 **`.cline/skills/` 를 버전 관리에 커밋**. (문서는 마켓플레이스를 언급하지 않지만 §A1대로 소스에는 `"skill"` 타입 마켓플레이스가 있음) | [skills](https://docs.cline.bot/customization/skills) **강** |
| B4 | 프로젝트 경로 | **`.cline/skills/`**(권장) / `.clinerules/skills/` / **`.claude/skills/`** / `.agents/skills/` | 문서 + `config.mdx` **강** |
| B4 | 전역 경로 | `~/.cline/skills/` (Windows `C:\Users\USERNAME\.cline\skills\`), `~/.agents/skills/`. **이름이 겹치면 전역 skill이 우선**(프로젝트가 아니라 전역이 이김 — 다른 제품과 반대) | 같은 문서 **강** |
| B4 | **`.claude/skills` 읽는가** | **읽는다.** 문서가 프로젝트 skill 위치 목록에 `.claude/skills/` 를 명시 | 같은 문서 **강** |
| B5 | agentskills.io 스펙 | **사실상 같은 형태지만 문서가 표준을 인용하지 않는다.** 디렉터리 + `SKILL.md` + YAML frontmatter `name`(**디렉터리명과 정확히 일치 필수**), `description`(**최대 1024자**)까지 동일. 그 외 frontmatter 키는 문서화되지 않았고, **agentskills.io·Anthropic Agent Skills 스펙 언급이 없다** | 같은 문서 **강**(형태) / **없음**(스펙 인용) |
| B5 | 번들·로딩 | 선택 하위 디렉터리 `docs/`, `templates/`, `scripts/`. 점진적 로딩: 시작 시 `name`+`description` 만(**skill당 약 100토큰**), 트리거 시 본문(**5k 토큰 미만 권장**), 번들 리소스는 필요 시 | 같은 문서 **강** |

### C. 커스텀 슬래시 명령 · 규칙 파일 · 확장

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| C1 | **내장 슬래시 명령** | **`/newtask`**(현재 대화에서 정제한 컨텍스트로 새 작업 시작) · **`/smol`**(대화 압축, 별칭 **`/compact`**) · **`/newrule`**(규칙 파일 생성, `.clinerules` 에 저장) · **`/deep-planning`**(코드베이스 조사 → 질문 → **`implementation_plan.md`** 생성 → 추적 가능한 단계로 작업 생성) · **`/reportbug`** | [using-commands](https://docs.cline.bot/core-workflows/using-commands) + `docs/core-workflows/using-commands.mdx` **강** |
| C1 | **커스텀 명령 = workflows** | 프로젝트 **`.cline/workflows/`**(신) / **`.clinerules/workflows/`**(구) · 전역 **`~/.cline/workflows/`** / **`~/Documents/Cline/Workflows/`**(호환) | `config.mdx` + `disk.ts:24` **강** |
| C1 | 파일 형식·명령 이름 | 허용 확장자 **`.md`, `.markdown`, `.txt`** (`WORKFLOW_FILE_EXTENSION_REGEX = /\.(md\|markdown\|txt)$/i`). **SDK는 확장자를 떼고 명령 이름을 만들지만, webview 자동완성과 레거시 토글 상태는 확장자를 유지한다** — 소스 주석이 이 불일치를 명시하고 `canonicalWorkflowName()` 으로 양쪽을 비교 | `apps/vscode/src/sdk/slash-command-expansion.ts` **강** |
| C1 | 토글 | 워크플로는 **local / global / remote 토글**로 켜고 끈다. 활성된 것만 `/` 메뉴에 `section: "custom"` 으로 노출. **같은 이름의 local 워크플로가 있으면 global은 건너뜀** | `webview-ui/src/utils/slash-commands.ts` **강** |
| C1 | 원격(조직) 워크플로 | 조직 설정이 내려주는 워크플로는 `.cline/remote-config/` 로 materialize되고, 이름은 소문자화·허용문자 외 `-` 치환·**80자 제한**으로 sanitize(`sanitizeRemoteSegment`). `alwaysEnabled` 면 토글과 무관하게 활성 | 같은 파일 **강** |
| C1 | **인자 전달 문법** | **자료에 없음.** 문서가 "The page does not describe a syntax for passing arguments"이고, 소스에서도 워크플로용 인자 치환 문법을 확인하지 못했다 | **강**(없음 확인) |
| C2 | 규칙 — 프로젝트 | **`.clinerules/`** 와 **`.cline/rules/`** 둘 다 "Supported workspace rule directories"로 **둘 다 탐색**. VS Code Rules 패널은 새 규칙을 **`.clinerules/`** 에 만든다 | [cline-rules](https://docs.cline.bot/customization/cline-rules) **강** |
| C2 | 규칙 — 전역 | macOS/Linux/WSL **`~/Documents/Cline/Rules`**, Windows **`Documents\Cline\Rules`**. 추가로 **`~/.cline/rules`**, **`~/Cline/Rules`** 도 탐색. Windows에서는 `OneDrive`·`OneDriveConsumer`·`OneDriveCommercial` 환경변수가 가리키는 OneDrive 아래 `Documents\Cline\Rules` 까지 확인 | 같은 문서 **강** |
| C2 | **타 제품 규칙 파일 수용** | **`.cursorrules`**(Cursor) 와 **`.windsurfrules`**(Windsurf) 를 **"Automatically detected"**. **`AGENTS.md`**(프로젝트 루트) 와 **`~/.agents/AGENTS.md`** 를 "Standard format"으로 지원. **`CLAUDE.md` 는 언급 없음** | 같은 문서 **강** |
| C2 | 형식·조건부 규칙 | `.md` 마크다운, 숫자 접두사(`01-coding.md`)는 선택. 조건부 규칙은 `---` YAML frontmatter의 **`paths`** glob 배열. frontmatter 없으면 항상 활성. **`paths: []` 는 절대 활성화되지 않음**. frontmatter 파싱 실패 시 원문이 그대로 보이며 활성화 | 같은 문서 **강** |
| C2 | 규칙 UI | 모델 선택기 왼쪽 **저울 아이콘** → Rules 메뉴 → **"New rule file..."**(`.md` 자동 부가). 또는 **`/newrule`**. 각 규칙에 **토글** — 꺼진 조건부 규칙은 paths가 맞아도 활성화되지 않음 | 같은 문서 **강** |
| C2 | 우선순위 | 워크스페이스와 전역 규칙을 **합치고**, 충돌 시 **워크스페이스 우선** | 같은 문서 **강** |
| C3 | **플러그인** | **VS Code·JetBrains 확장에는 없다** — "currently only applies to Cline SDK, CLI, and Kanban". 즉 **IDE 사용자에게는 해당 없는 기능** | [plugins](https://docs.cline.bot/customization/plugins) **강** |
| C3 | 플러그인 내용 | custom tools, lifecycle hooks, slash commands. 매니페스트는 별도 파일이 아니라 **`package.json` 의 `cline` 필드** 안 `plugins` 배열(각 항목은 `paths`+`capabilities` 객체 또는 경로 문자열). `cline.plugins` 없으면 `.ts`/`.js` 자동 발견(`node_modules`·`.git` 제외). capabilities 예: `"tools"`, `"hooks"` | 같은 문서 **강** |
| C3 | 설치 | `cline plugin install <source>` — File URL(GitHub blob/raw, `https://` 필수) / Git 저장소(`@ref` 로 핀) / npm(`npm:@scope/my-plugin` 또는 `--npm`) / 로컬 경로. 플래그 `--force`, `--json`, `--cwd <path>`. 설치 경로: 전역 `~/.cline/plugins/_installed/{npm,git,remote,local}/`, 프로젝트 `.cline/plugins/`. 확인은 `cline config` 의 plugin 탭, 실패분은 `cline config tools` 의 **"Failed plugins"**, 상태는 `cline hub plugins` | 같은 문서 **강** |
| C3 | 마켓플레이스 | 플러그인 문서는 마켓플레이스를 서술하지 않으나, **확장 소스에는 `"mcp" \| "skill" \| "plugin"` 마켓플레이스가 구현되어 있다**(§A1) | 소스 **강** |
| C4 | 명령과 skill의 통합 | **부분 통합.** `/` 메뉴 하나에 내장 명령 + 워크플로(`section: "custom"`) + skill + MCP 프롬프트(`section: "mcp"`) 가 **모두 모인다**. 그러나 **저장 위치와 형식은 분리** — 워크플로는 `workflows/` 의 자유 마크다운, skill은 `skills/` 의 `SKILL.md`+frontmatter. 통합 마이그레이션 명령(Grok Build의 `/migrate-to-skills` 같은 것)은 **없다** | 소스 + 문서 **강** |

---

## 5. Roo Code (Cline 포크)

출처: `https://roocodeinc.github.io/Roo-Code/` + 저장소 `RooCodeInc/Roo-Code` `v3.54.0` (`27001b2b5aa47b65e8a6ba1914e0f4216be0ebb0`)

### 5.0 먼저 — 이 제품은 원팀 기준 마지막 릴리스 상태이고, 공식 문서가 코드와 어긋나 있다 (강)

`CHANGELOG.md` 의 `## 3.54.0` 항목이 이 릴리스의 성격을 그대로 적는다.

- "**Remove: The MCP marketplace**, marketplace services, webview marketplace UI, package contributions, and related localized copy (PR #12326)"
- "Remove: Roo Code Cloud and eval infrastructure ... so the release is focused on the standalone extension (PR #12328)"
- "Remove: All telemetry collection and analytics plumbing (PR #12324)"
- "Remove: MDM and organization membership enforcement (PR #12323)"
- "Update: Extension-facing support, diagnostics, and announcement content **for the final Roo Code release** ... and links to Roomote, ZooCode, and Cline (PR #12341)"
- "Add: A cleaned docs app with **GitHub Pages** deployment support (PR #12344)"

직전 `## 3.53.0` 은 배경을 설명한다 — 원팀이 Roomote로 이동했고, "a community team has stepped up to carry Roo Code forward, and we're working with them on an official handoff".

**문서·코드 불일치 (발표 시 주의)**: 라이브 문서에는 **`/features/marketplace`** 페이지가 그대로 살아 있고 MCP·Modes 설치 UI를 상세히 서술한다. 그러나 v3.54.0 코드에서 마켓플레이스는 **사라졌다**.

```
$ find src webview-ui/src packages -iname '*marketplace*'      # → 결과 없음
$ find apps -ipath '*docs*' -iname '*marketplace*'
apps/docs/docs/features/marketplace.mdx                        # 문서만 남음
```

따라서 아래 A1의 마켓플레이스 항목은 **문서에만 있고 v3.54.0 제품에는 없는 기능**으로 읽어야 한다.

### A. MCP

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| A1 | 패널 | Roo Code 창 **상단 내비게이션의 아이콘**(문서가 아이콘 이름을 적지 않음). MCP 설정 화면 **맨 아래**에 편집 버튼 | [using-mcp-in-roo](https://roocodeinc.github.io/Roo-Code/features/mcp/using-mcp-in-roo) **강**(아이콘명 **중**) |
| A1 | 편집 버튼 | **"Edit Global MCP"** / **"Edit Project MCP"** | 같은 문서 **강** |
| A1 | **마켓플레이스** | **v3.54.0에서 제거됨**(§5.0). 문서의 `/features/marketplace` 는 **stale**. MCP 개요 문서도 "Roo Code ships with no pre-installed MCP servers"라고 적는다 | CHANGELOG + 소스 **강** |
| A2 | 설정 파일 | 전역 **`mcp_settings.json`** (`src/shared/globalFileNames.ts:4` 의 `mcpSettings: "mcp_settings.json"`; 확장 전역 설정 디렉터리 안. **구 이름 `cline_mcp_settings.json` 에서 마이그레이션** — `src/utils/migrateSettings.ts:26`) / 프로젝트 **`.roo/mcp.json`**(루트, 없으면 생성) | 문서 + 소스 **강** |
| A2 | 우선순위 | 같은 서버 이름이 양쪽에 있으면 **프로젝트 우선** | 문서 **강** |
| A2 | 최상위 키 | **`mcpServers`** | 문서 + `ClineProvider.spec.ts:2069` **강** |
| A2 | STDIO 키 | `command`(필수), `args`, `cwd`, `env`. **`type` 기본값이 `"stdio"`** 이므로 생략 가능 | 문서 **강** |
| A2 | Streamable HTTP | **`"type": "streamable-http"`**(하이픈 표기 — Cline의 `streamableHttp` 와 다름), `url`(필수), `headers` | 문서 **강** |
| A2 | SSE(레거시) | `"type": "sse"`, `url`, `headers`. **URL 기반 설정에서 `type` 을 생략하면 즉시 에러** | 문서 **강** |
| A1 | 전체 on/off | MCP 설정의 **"Enable MCP Servers"** 체크박스. 끄면 **`use_mcp_tool` 과 `access_mcp_resource` 도구가 사라짐** | 문서 **강** |
| A1 | 서버 작성 안내 | **"Enable MCP Server Creation"** 토글 — Roo가 MCP 서버 작성 지침을 받을지 제어 | 문서 **강** |
| A1 | 개별 서버 | 서버 옆 토글 또는 JSON의 `"disabled": true` | 문서 **강** |
| A1 | 타임아웃 | 서버 설정 박스의 **"Network Timeout"** 풀다운. 기본 **60초**, 범위 **1–3600초**. JSON 키는 **`timeout`** | 문서 **강** |
| A3 | 인증 | `headers` 로 전달. **OAuth 전용 UI·흐름은 자료에 없음** | 문서 **중** |
| A4 | 도구 자동 승인 | **2단 구조.** ① 전역 **"Always approve MCP tools"**(auto-approve 설정) 가 켜져야 하고 ② 그 다음 MCP Servers 화면에서 도구별 **"Always allow"** 체크 → JSON의 **`alwaysAllow`** 배열. 전역 설정이 도구별 설정보다 **우선**. **`access_mcp_resource` 는 전역 설정만 따름**(도구별 체크 불가) | [auto-approving-actions](https://roocodeinc.github.io/Roo-Code/features/auto-approving-actions) **강** |
| A4 | 자동 승인 UI | 채팅 입력 **옆의 드롭다운**. 우하단 **Enabled**(일시정지/재개 마스터 토글), 좌하단 **All / None**(Enabled는 건드리지 않고 일괄 선택/해제), 우상단에서 **"Auto-Approve Settings"** 패널 | 같은 문서 **강** |
| A4 | 권한 타일(위험도) | **"Read files and directories"**(Medium) · **"Edit files"**(High) · **"Execute approved commands"**(High) · **"Use the browser"**(Medium) · **"Use MCP servers"**(Medium-High) · **"Switch modes"**(Low) · **"Create & complete subtasks"**(Low) · **"Answer follow-up questions"**(Low) | 같은 문서 **강** |
| A4 | 설정 패널 라벨 | "Always approve read-only operations"(하위 "Include files outside workspace") · "Always approve write operations"(하위 "Include files outside workspace", "Include protected files") · **"Always approve MCP tools"** · "Always approve mode switching" · "Always approve creation & completion of subtasks" · "Always approve allowed execute operations" · "Always default answer for follow-up questions" | 같은 문서 **강** |
| A4 | 명령 allow/deny | 설정 키 **`roo-cline.allowedCommands`** / **`roo-cline.deniedCommands`**, UI 라벨 **"Allowed Commands"** / **"Denied Commands"**. **접두사 매칭이고 더 긴(구체적인) 접두사가 이김** — 동등하거나 더 구체적이면 deny 승 | 같은 문서 **강** |
| A4 | 토글 단축키 | 명령 **`roo-cline.toggleAutoApprove`**, 기본 **`Cmd+Alt+A`** / **`Ctrl+Alt+A`** | 같은 문서 **강** |
| A4 | 도구 개수 상한 | **자료에 없음** | **강**(없음 확인) |
| A5 | **MCP resources** | **도구로만 접근.** `access_mcp_resource` 도구가 존재(`packages/types/src/tool.ts:38`)하고 전용 문서 페이지도 있다. 그러나 **`@` 멘션 UI는 없다** — context-mentions 문서의 멘션 목록은 `@/path/to/file.ts`, `@/path/to/folder/`, `@problems`, `@terminal`, `@a1b2c3d`(Git Commit), `@git-changes`, `@https://example.com` 이고 **MCP 항목이 없다**. 문서도 "The page doesn't mention `@mcp` or MCP resources"라고 확인 | 소스 + 문서 **강** |
| A6 | **MCP prompts** | **지원하지 않는 것으로 보인다.** `src/services/mcp/McpHub.ts` 에 prompts 관련 MCP 요청 스키마(`ListPromptsRequestSchema`·`GetPromptRequestSchema`)나 `McpPrompt` 타입이 **없다**(해당 파일의 `Prompt` 매칭은 `enabledForPrompt`·`toggleToolEnabledForPrompt` 두 곳뿐이며 **도구를 시스템 프롬프트에 넣을지 여부**를 뜻한다). 문서에도 MCP prompts 서술이 없다. **Cline과 갈라진 지점**(Cline은 `/mcp:server:prompt` 지원) | 소스 **강**(부재 확인) |

### B. Skills — 있음, 단 `.claude/skills` 는 읽지 않는다

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| B1 | 목록 보기 | **전용 UI 서술 없음.** 문서가 발견은 자동이고 "don't need to register or configure skills—just create the directory structure"라고 적는다 | [skills](https://roocodeinc.github.io/Roo-Code/features/skills) **강** |
| B2 | 호출 방식 | **문서와 소스가 어긋난다.** 문서는 자동 매칭만 서술하고 "The page does not describe a 'skill' tool or a slash-command syntax for skills"라고 한다. 그러나 소스에는 **`skill` 도구가 존재**(`packages/types/src/tool.ts:46`)하고, **`src/core/tools/runSlashCommandTool.ts` 가 슬래시 명령을 skill로 해석**한다 — `getSkillsManager()` 와 `resolveSkillContentForMode(skillsManager, commandName, currentMode)` 를 호출(`src/services/skills/skillInvocation`). 즉 **슬래시 명령으로도 호출된다** | 소스 **강** / 문서 **불완전** |
| B3 | 설치·공유 | 디렉터리·파일 직접 생성. 팀 공유는 **`.roo/skills/` 를 버전 관리에 커밋**. **심볼릭 링크 지원** — 예 `ln -s /shared/company-skills ~/.roo/skills/company-standards`. 마켓플레이스 설치 경로 없음 | 문서 **강** |
| B4 | 프로젝트 경로 | **`.roo/skills/{skill-name}/SKILL.md`**(Roo 전용, 우선순위 높음) / **`.agents/skills/{skill-name}/SKILL.md`**(cross-agent) | 문서 + `SkillsManager.ts:601,615` **강** |
| B4 | 전역 경로 | `~/.roo/skills/{skill-name}/SKILL.md`, `~/.agents/skills/{skill-name}/SKILL.md` (Windows `%USERPROFILE%\.roo\skills\{skill-name}\SKILL.md`) | 문서 + `SkillsManager.ts:594,608` **강** |
| B4 | **모드별 경로 — 고유 기능** | **`skills-{modeSlug}/`** 디렉터리. 예 `~/.roo/skills-code/`, `.roo/skills-architect/`, `.agents/skills-{modeSlug}/`. 현재 모드에 해당하는 skill만 사용 가능. 소스: `SkillsManager.ts:488` `const sourceDirName = currentMode ? \`skills-${currentMode}\` : "skills"` | 문서 + 소스 **강** |
| B4 | **`.claude/skills` 읽는가** | **읽지 않는다.** 문서에 Claude 경로 언급이 없고, `SkillsManager.ts` 의 탐색 디렉터리 구성(594–617행)이 **`globalAgentsDir`/`projectAgentsDir`(`.agents`) 와 `globalRooDir`/`projectRooDir`(`.roo`) 네 뿌리만** 넣는다. 파일 감시도 같은 네 곳(664–673행). **네 제품 중 유일하게 `.claude/skills` 미지원** | 소스 **강**(부재 확인) |
| B4 | 우선순위 | 높은 쪽부터: 프로젝트 `.roo` 모드별 → 프로젝트 `.roo` 일반 → 프로젝트 `.agents` 모드별 → 프로젝트 `.agents` 일반 → (같은 네 단계의 전역). **프로젝트가 전역을 이김**(Cline과 반대) | 문서 **강** |
| B5 | agentskills.io 스펙 | **명시적으로 따른다.** "Roo Code skills follow the [Agent Skills](https://agentskills.io/) format for skill packaging and metadata." 또한 skill은 "don't register new executable tools" | 문서 **강** |
| B5 | frontmatter | 필수 **`name`**(디렉터리 또는 심링크 이름과 일치; **1–64자**, 소문자·숫자·하이픈, 선두·말미·연속 하이픈 불가), 필수 **`description`**(**1–1024자**, trim 후). 그 외 키는 문서화되지 않음 | 문서 **강** |
| B5 | 로딩 | 시작 시 인덱싱, `SKILL.md` 변경을 파일 와처가 감지. 점진적 공개 — 매칭에는 name·description만, 매칭 시 본문 로드, 번들 리소스는 본문이 참조할 때 | 문서 **강** |

### C. 커스텀 슬래시 명령 · 규칙 파일 · 확장

| # | 항목 | 내용 | 근거 |
|---|---|---|---|
| C1 | 내장 슬래시 명령 | **`/init`** — 코드베이스를 분석해 **`.roo/rules-*` 디렉터리에 모드별 `AGENTS.md` 생성**. 모드 전환 명령 **`/code`**, **`/ask`** 등이 메뉴에 나타나며, **커스텀 모드도 명령이 된다**(slug `reviewer` → `/reviewer`). **모드 명령은 커스텀 워크플로 명령으로 덮어쓸 수 없음** | [slash-commands](https://roocodeinc.github.io/Roo-Code/features/slash-commands) **강** |
| C1 | 커스텀 명령 경로 | 프로젝트 **`.roo/commands/`** / 전역 **`~/.roo/commands/`** | 문서 + `src/services/command/commands.ts:137,141` **강** |
| C1 | 파일 형식 | **파일명이 명령 이름** — `review.md` → `/review`. **`.md` 확장자는 자동 부가·제거**. 이름은 slugify — 예 `"My Cool Command!"` → `my-cool-command` | 문서 **강** |
| C1 | frontmatter | **`description`**(명령 메뉴에 표시) · **`argument-hint`**(선택, 예 `<endpoint-name> <http-method>`) · **`mode`**(선택, 실행 전 전환할 모드 slug) | 문서 **강** |
| C1 | **인자 전달 — 주의** | 인자 치환 문법이 **없다.** `/` 메뉴는 **선택 전용**이고, 선택하면 명령 뒤에 공백 하나가 삽입된다. **`argument-hint` 는 시각적 안내일 뿐 삽입되지 않으므로 사용자가 직접 타이핑해야 하고, 플레이스홀더 텍스트를 그대로 두면 거의 실패한다**(문서 경고) | 문서 **강** |
| C1 | 우선순위·기타 | 프로젝트 명령이 전역 동명 명령을 덮어씀. 내장 명령은 덮어쓸 수 없음. UI 중복 생성 시 번호 부가(`new-command-1`). 심링크로 프로젝트 간 공유 가능 | 문서 **강** |
| C1 | 생성 UI | 기어 아이콘 → Settings → **Slash Commands** 탭 → **"New Command"** → 이름 입력 → **Project** 또는 **Global** 선택 → 템플릿이 담긴 파일이 열림 | 문서 **강** |
| C2 | 규칙 — 프로젝트 | **권장: `.roo/rules/`** 디렉터리(재귀 탐색, **파일명 알파벳 순**), 모드별 **`.roo/rules-{modeSlug}/`** / **폴백: 루트의 단일 `.roorules` 파일** — `.roo/rules/` 가 없거나 빈 경우에만 사용. 모드별 폴백 **`.roorules-{modeSlug}`**(예 `.roorules-code`) | [custom-instructions](https://roocodeinc.github.io/Roo-Code/features/custom-instructions) **강** |
| C2 | 규칙 — 전역 | `~/.roo/rules/`, `~/.roo/rules-{modeSlug}/` (Windows `%USERPROFILE%\.roo\rules\`). **전역 디렉터리 위치는 고정이며 변경 불가** | 문서 **강** |
| C2 | **AGENTS.md** | **지원.** 워크스페이스 루트에 있어야 하고 **`AGENTS.md` 우선, `AGENT.md` 폴백**. 기본 활성이며, 끄려면 VS Code 설정 **`"roo-cline.useAgentRules": false`**. 빈/공백 파일은 무시, 심링크는 해석 후 읽음 | 문서 **강** |
| C2 | 로드 순서 | 시스템 프롬프트의 **"USER'S CUSTOM INSTRUCTIONS"** 헤더 아래 순서: 언어 설정 → Prompts 탭 전역 지시 → Prompts 탭 모드별 지시 → 모드별 규칙 디렉터리 → `.roorules-{modeSlug}` 폴백 → `.rooignore` 규칙 → **AGENTS.md** → 일반 규칙 디렉터리 → `.roorules` 폴백. **전역이 먼저 로드되고 충돌 시 워크스페이스 승**. 해당하는 **모든** 디렉터리를 읽음(첫 번째만이 아님) | 문서 **강** |
| C2 | 형식 | 평문 또는 마크다운(`.md`, `.txt`). 캐시·임시 파일 제외(`.DS_Store`, `*.log`, `*.tmp`), 빈 파일 스킵. basename 대소문자 무시 정렬. 디렉터리 규칙은 **절대 경로 헤더**, 파일 규칙은 **파일명 헤더**. 심링크 **최대 깊이 5** | 문서 **강** |
| C2 | 설정 UI | 상단 메뉴바 아이콘 → **Prompts** 탭. 전역은 **"Custom Instructions for All Modes"**, 모드별은 Modes에서 모드 선택 후 **"Mode-specific Custom Instructions (optional)"**, 이후 **"Done"** | 문서 **강** |
| C3 | 확장 체계 | **없다 (v3.54.0).** 플러그인 체계가 없고, 있던 **MCP 마켓플레이스는 제거**되었다(§5.0). 대신 쓰는 것은 **custom modes**(`.roomodes` 프로젝트 / `custom_modes.yaml` 전역)와 규칙 파일 | CHANGELOG + 소스 **강** |
| C4 | 명령과 skill의 통합 | **코드 수준에서는 합쳐졌다.** `runSlashCommandTool.ts` 하나가 `.roo/commands/` 의 커스텀 명령과 `skills/`·`skills-{mode}/` 의 skill을 **같은 슬래시 명령 경로로** 해석한다. 다만 **문서는 둘을 별개로 서술**하고(skill은 "Automatic", 명령은 "On-demand") 저장 위치·형식도 분리되어 있다 | 소스 **강** / 문서 **불완전** |

---

## 6. 네 제품 비교 요약

### 6.1 한눈에 보는 표

| 항목 | Grok Build (구 Cursor) | Copilot (VS Code) | Cline | Roo Code |
|---|---|---|---|---|
| **MCP 설정 — 프로젝트** | `.cursor/mcp.json` | `.mcp.json`(Copilot) / `.vscode/mcp.json`(Local, deprecated) | `.cline/` 체계 + `cline_mcp_settings.json` | `.roo/mcp.json` |
| **MCP 설정 — 전역** | `~/.cursor/mcp.json` | `~/.copilot/mcp-config.json` | `~/.cline/data/settings/cline_mcp_settings.json` | `mcp_settings.json`(확장 전역 디렉터리) |
| **최상위 키** | `mcpServers` | **`mcpServers`**(Copilot) / **`servers`**(Local) | `mcpServers` | `mcpServers` |
| **HTTP type 값** | 원격에 `type` 예시 없음 | `"http"` / `"sse"` | **`"streamableHttp"`** | **`"streamable-http"`** |
| **MCP 서버 디렉터리/마켓** | ✅ `cursor.com/marketplace` + team + `cursor.directory` | ✅ GitHub Feed(실험) + 플러그인 마켓플레이스 | ⚠️ 코드엔 있음(mcp/skill/plugin), 문서 미반영 | ❌ **v3.54.0에서 제거** |
| **원클릭 설치** | ✅ "Add to Grok Build"(OAuth까지) | ✅ Install 버튼 | ⚠️ 문서 미반영 | ❌ |
| **MCP OAuth** | ✅ 가장 상세(PKCE·RFC 9728·동적 등록·리다이렉트 URL 공개) | ⚠️ 필드만(`oauth.clientId`), 흐름 서술 없음 | ⚠️ CLI 위저드만 문서화 | ❌ 자료에 없음 |
| **비밀값 입력 프롬프트** | ❌(env/headers 참조) | ✅ `inputs` + `password: true` (**Local 전용**) | ❌(env/headers 참조) | ❌(headers 참조) |
| **MCP resources** | 목록상 지원, UI 없음 | ❌ 자료에 없음 | 도구(`access_mcp_resource`), @ 멘션 ❌ | 도구(`access_mcp_resource`), @ 멘션 ❌ |
| **MCP prompts → 슬래시** | 목록상 지원, 표기 미공개 | ❌ 자료에 없음 | ✅ **`/mcp:<server>:<prompt>`** | ❌ 미지원 |
| **도구 개수 상한** | 자료에 없음 | **128(Local만)** + virtual tools 그룹화 | 자료에 없음 | 자료에 없음 |
| **Skills** | ✅ | ✅ | ✅ | ✅ |
| **`.claude/skills` 읽음** | ✅ (+ `.codex/skills`) | ✅ **Local harness만**(Copilot harness는 자료에 없음) | ✅ | ❌ **유일한 미지원** |
| **skill 사용자 호출** | ✅ `/` + 이름(1메시지) · Custom Mode로 세션 전체 | ✅ `/` 메뉴 (플러그인은 `/plugin:skill`) | ✅ `/skill-name` | ✅ (소스 확인, 문서 누락) |
| **agentskills.io 명시** | ✅ | ✅ | ❌ 형태만 동일 | ✅ |
| **skill 배포 경로** | 플러그인 + 마켓플레이스 + 클라우드 동기화 | 플러그인 + 확장(`chatSkills`) | git 커밋(+ 코드상 마켓플레이스) | git 커밋 / 심링크 |
| **커스텀 명령 경로** | `~/.cursor/commands/`(프로젝트 경로 미공개) | `.github/prompts/*.prompt.md` (**Local 전용**) | `.cline/workflows/` · `.clinerules/workflows/` | `.roo/commands/` · `~/.roo/commands/` |
| **명령 인자 문법** | 자료에 없음 | ✅ `${input:...}` + 이름 뒤 텍스트 | ❌ 자료에 없음 | ❌ 없음(수동 타이핑, 문서가 경고) |
| **규칙 파일** | `.cursor/rules/*.mdc`(`.md` 무시) | harness별(`copilot-instructions.md` / `CLAUDE.md` / `AGENTS.md`) + `.instructions.md` | `.clinerules/` · `.cline/rules/` (+`.cursorrules`·`.windsurfrules` 수용) | `.roo/rules/` · `.roorules` (+모드별) |
| **AGENTS.md** | ✅ (중첩 지원) | ✅ (harness별 기본) | ✅ (+`~/.agents/AGENTS.md`) | ✅ (`roo-cline.useAgentRules` 로 끔) |
| **플러그인 체계** | ✅ (rules·skills·subagents·commands·MCP·hooks 묶음) | ✅ `plugin.json`, Agent Plugins 1.0 + Claude·OpenPlugin 포맷 호환 | ⚠️ **SDK·CLI·Kanban만, IDE 확장은 없음** | ❌ 없음 |
| **명령→skill 통합 마이그레이션** | ✅ **`/migrate-to-skills`** | ✅ 문서 권고(prompt file → skill) | ❌ | ❌ |

### 6.2 제품별 한 줄 성격

- **Grok Build (구 Cursor)**: 네 제품 중 **커스터마이즈 표면이 가장 넓고 가장 통합**되어 있다. Customize 한 화면에서 plugins·skills·MCPs·subagents·rules·commands·hooks를 모두 관리하고, 플러그인이 그 전부를 묶어 배포하며, `/migrate-to-skills` 로 구세대 자산을 skill로 모은다. `.claude/skills`·`.codex/skills` 까지 읽어 **타사 자산 수용 범위도 가장 넓다**. MCP OAuth 문서가 가장 구체적이다(리다이렉트 URL까지 공개). 반면 MCP resources/prompts의 **사용자 UI는 서술이 없다**.
- **Copilot (VS Code)**: **harness 추상화가 모든 항목을 둘로 쪼갠다**. 같은 UI에서 Copilot / Local / Claude / Codex를 고르고, 그에 따라 MCP 최상위 키(`mcpServers` vs `servers`), skill 경로, 승인 설정이 달라진다. Local harness(2027-02 제거)에 붙어 있던 `inputs` 비밀값 프롬프트와 128 도구 상한 같은 **구체적 장치들이 신형에는 아직 문서화되지 않았다**. prompt file → skill 전환을 문서가 직접 권고한다. cloud agent는 IDE와 전혀 다른 축 — **GitHub.com 저장소 Settings에서 구성하고 승인 UI가 없으며 resources·prompts를 아예 지원하지 않는다**.
- **Cline**: `.cline/` 로 설정을 재편하면서 `.clinerules/`·`~/Documents/Cline/`·`.cursorrules`·`.windsurfrules`·`AGENTS.md`·`.claude/skills` 를 **전부 호환**한다. **MCP prompts를 슬래시 명령으로 노출하는 유일한 제품**(`/mcp:server:prompt`). 다만 **문서가 코드보다 뒤처져 있다** — 마켓플레이스가 구현되어 있는데 MCP 문서에 없고, 워크플로 인자 문법은 어느 쪽에도 없다. IDE 사용자에게 **플러그인은 해당 없는 기능**이다.
- **Roo Code**: **v3.54.0이 원팀 기준 마지막 릴리스**이고 마켓플레이스·클라우드·텔레메트리가 걷혔다. 남은 기능은 로컬 파일 기반으로 정돈되어 있고, **`skills-{modeSlug}/` 모드별 skill 과 2단 MCP 자동 승인(전역 + 도구별 `alwaysAllow`)** 은 네 제품 중 고유하다. 반면 `.claude/skills` 미지원, MCP prompts 미지원, 플러그인 없음, 그리고 **라이브 문서가 제거된 마켓플레이스를 아직 설명하는 불일치**가 있다.

### 6.3 CLI 하니스와 비교해 IDE 제품에서 두드러지는 점 (해석)

아래는 조사 결과에 대한 **필자의 해석**이며, 문서가 직접 주장하는 내용이 아니다.

1. **"설정 파일을 손으로 고친다"가 더 이상 기본 경로가 아니다.** 네 제품 모두 MCP 서버를 **버튼으로** 추가한다 — Grok Build의 "Add to Grok Build"(설치+OAuth 한 번에), Copilot의 "MCP: Add Server" 가이드 흐름(npm/pip/Docker 중 고르면 **모델이 설정 JSON을 써 준다**), Cline의 Remote Servers 탭 폼, Roo의 "Edit Project MCP" 버튼. CLI에서는 설정 파일이 1차 인터페이스지만, IDE에서는 **설정 파일이 버튼의 결과물**이 되었다. 그래서 같은 기능을 비교할 때 CLI는 키 이름으로, IDE는 화면 경로로 설명해야 한다.

2. **마켓플레이스·리더보드 같은 "발견" UI가 고유 표면이다.** `cursor.com/marketplace`, GitHub Feed(`@type:mcp`), Cline의 mcp/skill/plugin 카탈로그가 그 예다. Customize 화면이 인기 플러그인·skill·MCP **리더보드**를 띄우는 것은 CLI에 대응물이 없다. 거꾸로 이 표면은 **제품 전략에 따라 사라질 수도 있다** — Roo Code가 3.54.0에서 마켓플레이스를 통째로 걷어낸 것이 실례다.

3. **승인 UI의 "범위" 어휘가 IDE에서 훨씬 세분화된다.** Copilot은 `Allow Once` / `In this Session` / `Always Allow` 를 구분하고 세션·워크스페이스·사용자 프로필 저장을 나누며, **Workspace Trust** 라는 에디터 고유 개념을 MCP 서버 시작 가능 여부에 연결한다(Restricted mode면 시작 불가). Grok Build는 run mode를 세 개로 나눈 뒤 **자연어 지시문**(`allow_instructions` / `block_instructions`)으로 분류기를 조종한다. Roo는 전역 토글과 도구별 `alwaysAllow` 를 2단으로 겹친다. "묻는다 / 안 묻는다"의 이분법으로 끝나는 CLI보다 상태 공간이 넓고, **그래서 사용자가 자기 설정을 오해하기도 쉽다**.

4. **GUI 덕분에 오히려 비밀값 처리가 깔끔해질 수 있지만, 실제로는 한 제품만 쓴다.** 비밀값을 입력 프롬프트로 받고 화면에서 가리는 장치(`inputs` + `password: true`)는 GUI에서만 자연스러운데, 네 제품 중 **Copilot의 Local harness에만** 있다. 나머지는 모두 환경변수·헤더 참조로 미룬다. 더구나 그 Local harness는 2027-02 제거 예정이고 portable 형식은 inputs를 지원하지 않는다. **GUI가 줄 수 있는 이점이 아직 회수되지 않은 영역**으로 읽힌다.

5. **skill이 커스텀 슬래시 명령을 흡수하는 방향이 IDE 쪽에서 더 분명하다.** Grok Build는 `/migrate-to-skills` 를 제공하고, Copilot 문서는 "새 재사용 워크플로는 skill로 만들라"고 직접 권고하며 prompt file을 레거시 구역으로 옮겼다. Cline과 Roo는 **UI(`/` 메뉴)와 코드 경로에서는 이미 합쳐졌지만 저장 형식은 분리**된 중간 상태다. 즉 네 제품 모두 같은 방향으로 가는데 진행도가 다르다. 발표에서 "커스텀 명령"과 "skill"을 별개 기능으로 나열하면 2026년 말 현재 상태를 과장하게 된다.

6. **`AGENTS.md` 는 네 제품 전부가 읽는, 사실상 유일한 공통 분모다.** 규칙 파일의 제품 전용 형식(`.mdc`, `.instructions.md`, `.clinerules`, `.roorules`)은 서로 호환되지 않지만 `AGENTS.md` 는 모두 지원한다. skill 쪽도 `SKILL.md` + `name`/`description` frontmatter가 네 제품에서 동일하고 **세 제품이 agentskills.io를 명시**한다. 포터빌리티를 말하려면 이 두 축(`AGENTS.md`, `SKILL.md`)이 근거가 된다.

7. **IDE 제품의 "같은 제품 안의 다른 실행 위치"가 기능 차이를 만든다.** Grok Build에서 Hosted Cloud Agents는 `~/.cursor/mcp.json`·`~/.cursor/commands/`·홈 skill을 **읽지 않는다**. Copilot의 cloud agent는 승인 UI가 없고 resources·prompts를 지원하지 않는다. Copilot의 원격 세션은 도구 선택이 호스트별로 따로 저장된다. "이 제품은 X를 지원한다"는 문장이 **로컬/클라우드 중 어디서인지에 따라 참·거짓이 갈린다** — CLI 하니스에서는 덜 두드러지는 함정이다.

### 6.4 발표 시 주의할 점 (자료 신뢰도)

- **문서가 코드보다 뒤처진 사례 2건**: Cline의 마켓플레이스(코드엔 있고 MCP 문서엔 없음), Roo Code의 마켓플레이스(코드에서 제거됐는데 라이브 문서에 남음). 둘 다 오픈소스라 태그 고정 소스로 판정했다. **Grok Build와 Copilot은 비공개 소스라 같은 교차 검증이 불가능하므로**, 그쪽 "자료에 없음" 항목은 "기능이 없다"가 아니라 "문서에서 확인하지 못했다"로 읽어야 한다.
- **Roo Code 문서에 명시되지 않은 동작 2건**을 소스로 확인했다(skill의 슬래시 명령 호출, MCP prompts 부재). 문서만 인용하면 틀린 설명이 된다.
- **버전·날짜 표기**: Grok Build는 "3.23+"(Read Access), "3.5"(Ask Every Time deprecated) 외 전역 버전 표기가 없다. VS Code Copilot은 **Local harness 제거 = 2027년 2월**이 유일한 확정 날짜다. Cline `v4.1.28`(2026-11-26), Roo Code `v3.54.0`(2026-05-15).
- **Roo Code의 릴리스 간격**이 Cline(2026-11-26)과 6개월 이상 벌어져 있다. 포크 비교를 할 때 **같은 시점의 제품이 아니다**.
