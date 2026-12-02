# opencode / Pi — 사용자 관점 기능 조사 (MCP · Skills · 커스텀 명령/플러그인)

조사일: 2026-12-02

## 머리말 (조사 대상 고정)

| 항목 | opencode | Pi |
| --- | --- | --- |
| 저장소 | `anomalyco/opencode` (구 `sst/opencode`) | `earendil-works/pi` (구 `badlogic/pi-mono`, `earendil-works/pi-mono`) |
| 최신 릴리스 태그 | `v1.19.6` (2026-11-17 공개) | `v1.7.0` (2026-11-27 공개) |
| 커밋 SHA | `f4e363c8295fa90a03dddc451882fffe8fbce357` | `fb0fe823539f6d04850f6e34748c01f01f212e1f` |
| 공식 문서 | https://opencode.ai/docs (원본: `packages/web/src/content/docs/*.mdx`) | 저장소 `packages/coding-agent/docs/*.md` (루트 `README.md`) |
| 배포 이름 | npm `opencode-ai`, 바이너리 `opencode` | 바이너리 `pi`, npm `@earendil-works/pi-*` |

링크 규칙: 태그 고정 링크는
`https://github.com/anomalyco/opencode/blob/v1.19.6/<경로>`,
`https://github.com/earendil-works/pi/blob/v1.7.0/<경로>` 형태로 적었다.

근거 강도: **강** = 공식 문서나 태그 고정 소스에서 직접 확인 / **중** = 간접적으로만 확인 / **약** = 추론.

> 출발점 문서(2026-11-18 무렵의 이전 조사)와 비교해 **가장 크게 달라진 점**:
> Pi에는 이제 **1차(first-party) MCP 지원이 코어 번들 확장으로 들어와 있다.** 출발점 문서의
> "MCP는 없다. 필요하면 extension으로 만들어라"는 서술은 v1.7.0에서는 더 이상 맞지 않는다.

---

# 1. opencode (v1.19.6)

## A. MCP

### A-1. 서버 추가 · 목록 · 상태 확인

| 수단 | 실제 표기 | 무엇을 보여 주는가 | 근거 |
| --- | --- | --- | --- |
| TUI 슬래시 명령 | **`/mcps`** (명령 ID `mcp.list`, 팔레트 제목 "Toggle MCPs", 카테고리 "Agent") | "MCPs" 제목의 선택 다이얼로그. 서버 이름 + 상태 문자열(`connected`/`failed`/…) + `✓ Enabled` / `○ Disabled` / `⋯ Loading` 뱃지 | **강** — [`packages/tui/src/app.tsx` L673-681](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/tui/src/app.tsx), [`packages/tui/src/component/dialog-mcp.tsx`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/tui/src/component/dialog-mcp.tsx) |
| 다이얼로그 내 키 | `space` (`dialog.mcp.toggle`, "Toggle MCP in MCP dialog") → 해당 서버 켜기/끄기 후 서버 상태 재조회 | — | **강** — [`packages/tui/src/config/keybind.ts` L210](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/tui/src/config/keybind.ts) |
| TUI 사이드바 패널 | 내장 TUI 플러그인 `internal:sidebar-mcp` — **"MCP"** 섹션 | 서버별 색 점 + 이름 + `Connected` / `Disabled` / `Needs auth` / `Needs client ID` / 실패 시 오류 문구(이탤릭). 접었을 때 `(N active, M errors)` 요약 | **강** — [`packages/tui/src/feature-plugins/sidebar/mcp.tsx`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/tui/src/feature-plugins/sidebar/mcp.tsx) |
| `/status` 다이얼로그 | 서버 수(`N MCP Servers`)와 목록. 인증 필요 시 `Needs authentication (run: opencode mcp auth <name>)` 문구 | — | **강** — [`packages/tui/src/component/dialog-status.tsx` L54-84](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/tui/src/component/dialog-status.tsx) |
| CLI | `opencode mcp` — describe: "manage MCP (Model Context Protocol) servers". 하위 명령: **`add`, `list`, `auth`, `logout`, `debug`** (그리고 `auth list`) | — | **강** — [`packages/opencode/src/cli/cmd/mcp.ts` L96-104, L110, L171-179, L307, L337, L430, L660](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/cli/cmd/mcp.ts) |

CLI 상세:

- `opencode mcp add [name] [--url <url>] [--env KEY=VALUE ...] [--header KEY=VALUE ...] -- <command...>`
  - `name`을 생략하면 **대화형 위저드**: "Location"(`Current project` / `Global`, 각 config 경로를 힌트로 표시) → 서버 이름 → `Local`(명령 실행) / `Remote`(URL) → (Remote일 때) "Does this server require OAuth authentication?" 확인.
  - 비대화형 제약: `--url`과 `-- <command>` 중 하나만, `--env`는 local 전용, `--header`는 remote 전용.
  - **강** — [`mcp.ts` L428-600](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/cli/cmd/mcp.ts). (공식 문서 `mcp-servers.mdx`에는 `add`가 안 나온다 → 문서 누락)
- `opencode mcp list` — "list MCP servers and their status" (**강**, 문서+소스)
- `opencode mcp auth <name>` / `opencode mcp auth list` / `opencode mcp logout <name>` / `opencode mcp debug <name>` (**강**, 문서+소스)

### A-2. 설정 파일 (경로 · 범위 · 전송 방식 키)

- 설정 키는 **`mcp`** 아래 서버 이름별 객체. 파일 형식은 **JSON / JSONC** 둘 다.
- 경로와 범위 (**강** — [`config.mdx` L27-130](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/web/src/content/docs/config.mdx)):
  1. 원격(조직) 기본값: `.well-known/opencode`
  2. 사용자 전역: `~/.config/opencode/opencode.json`
  3. `OPENCODE_CONFIG` 환경변수 경로
  4. 프로젝트: 프로젝트 루트의 `opencode.json`(현재 디렉터리에서 git 루트까지 거슬러 탐색)
  5. `.opencode/` 디렉터리(agents/commands/plugins 등)
  6. `OPENCODE_CONFIG_CONTENT` 환경변수(인라인)
  7. 관리형 파일 (macOS: `/Library/Application Support/opencode/`)
  8. macOS 관리형 설정(`.mobileconfig`, MDM) — 최우선, 사용자 변경 불가
  설정은 **병합**된다(덮어쓰기 아님). TUI 전용 설정은 `tui.json`.
- 전송 방식별 키 (**강** — [`mcp-servers.mdx`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/web/src/content/docs/mcp-servers.mdx)):

| 전송 | `type` | 키 |
| --- | --- | --- |
| stdio (로컬 프로세스) | `"local"` | `command`(배열, 필수), `cwd`, `environment`(객체), `enabled`, `timeout`(ms, 기본 5000) |
| Streamable HTTP / SSE (원격) | `"remote"` | `url`(필수), `headers`(객체), `oauth`(객체 또는 `false`), `enabled`, `timeout` |

- **SSE 전용 키는 없다.** 원격은 `StreamableHTTPClientTransport`로 먼저 붙고 실패하면 `SSEClientTransport`로 **자동 폴백**한다(사용자가 고를 수 없음). **강** — [`packages/opencode/src/mcp/index.ts` L269-284](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/mcp/index.ts)
- 값 안에서 `{env:NAME}` 치환이 쓰인다(예: `"Authorization": "Bearer {env:MY_API_KEY}"`). **강** — `mcp-servers.mdx`
- 상태 enum: `connected | disabled | failed | needs_auth | needs_client_registration`. **강** — [`mcp/index.ts` L83-96](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/mcp/index.ts)

### A-3. 인증

- **OAuth 자동 처리**: 401 감지 → RFC 7591 동적 클라이언트 등록(Dynamic Client Registration) 시도 → 토큰 저장. 설정 없이도 첫 사용 시 인증을 안내한다. **강** — `mcp-servers.mdx`
- 로그인 명령: **`opencode mcp auth <server-name>`** (브라우저를 띄움). 로그아웃: `opencode mcp logout <server-name>`. 상태: `opencode mcp auth list`. 진단: `opencode mcp debug <server-name>`. **강** — 문서 + `cli/cmd/mcp.ts`
- 토큰 저장 위치: **`~/.local/share/opencode/mcp-auth.json`** (소스상 `Global.Path.data`/`mcp-auth.json`). **강** — 문서 + [`packages/opencode/src/mcp/auth.ts` L37](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/mcp/auth.ts)
- 사전 등록 클라이언트: `oauth: { clientId, clientSecret, scope }`. `oauth: false`로 자동 OAuth 비활성화. **강** — `mcp-servers.mdx`
- Bearer 토큰·헤더: `headers: { "Authorization": "Bearer {env:MY_API_KEY}" }` 또는 임의 헤더(`"CONTEXT7_API_KEY": "{env:...}"`). **강**

### A-4. 도구 승인

- MCP 도구는 **도구 이름 단위로 `permission` 규칙을 거친다.** 호출 시 `ctx.ask({ permission: <도구키>, patterns: ["*"], always: ["*"] })`가 돈다. **강** — [`packages/opencode/src/session/tools.ts` L389-410](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/session/tools.ts)
- 도구 키(=권한 키) 표기: **`<서버이름>_<도구이름>`** (영숫자/`_`/`-` 외 문자는 `_`로 치환). **강** — [`packages/opencode/src/mcp/catalog.ts` `toolName`/`sanitize`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/mcp/catalog.ts)
- **기본값은 `"*": "allow"`** 이므로 **매번 묻지 않는다**. 사용자가 명시해야 묻는다. 기본 규칙에서 `ask`인 것은 `doom_loop`, `external_directory`, `*.env` 읽기뿐. **강** — [`packages/opencode/src/agent/agent.ts` L119-136](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/agent/agent.ts), [`permissions.mdx`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/web/src/content/docs/permissions.mdx)
- 묻게 만드는 설정 예: `{"permission": {"mymcp_*": "ask"}}` / 끄기: `{"tools": {"my-mcp*": false}}`(글롭). 에이전트별로도 `agent.<name>.tools` / `agent.<name>.permission`으로 덮어쓴다. **강** — `mcp-servers.mdx` "Manage / Global / Per agent", `permissions.mdx`
- `ask` 시 UI 선택지: `once` / `always`(현 세션 동안 제시된 패턴 승인) / `reject`. **강** — `permissions.mdx`
- 전체 자동 승인: `opencode --auto`(또는 `opencode run --auto`), TUI 팔레트의 **Enable auto-approve permissions**. `deny`는 여전히 강제. **강** — `permissions.mdx`
- 설정 키 이름: 최상위 **`permission`** (구 `tools` boolean은 v1.1.1부터 deprecated, 호환 유지).

### A-5. MCP resources (사용자 UI)

- **있다.** 프롬프트 입력창에서 **`@`** 를 누르면 자동완성 목록에 파일/에이전트와 함께 **MCP 리소스**가 섞여 나온다. 리소스 **이름**으로 매칭되고, 선택하면 `source.type: "resource"`인 파트(서버 이름 + URI + mime)로 프롬프트에 첨부된다. **강** — [`packages/tui/src/component/prompt/autocomplete.tsx` L366-398, L492](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/tui/src/component/prompt/autocomplete.tsx)
- 모델이 쓰는 도구도 함께 제공: **`list_mcp_resources`, `list_mcp_resource_templates`, `read_mcp_resource`** (권한 평가상 `read`로 취급). **강** — [`session/tools.ts` L27-31](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/session/tools.ts), [`permission/index.ts` L206](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/permission/index.ts)
- 리소스 키 표기(내부): `<서버이름>:<uri>` (`%`→`%25`, `:`→`%3A` 이스케이프). **강** — `mcp/catalog.ts`

### A-6. MCP prompts

- **슬래시 명령으로 노출된다.** 각 MCP 서버의 `listPrompts` 결과가 `Command` 레지스트리에 `source: "mcp"`로 들어간다. **강** — [`packages/opencode/src/command/index.ts` L104-131](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/command/index.ts)
- 표기 형식: **`/<서버이름>:<프롬프트이름>`** (둘 다 영숫자/`_`/`-` 외 문자를 `_`로 치환). **강** — `mcp/catalog.ts` `fetch()`의 키 생성 `sanitizedClient + ":" + sanitize(item.name)`
- 인자: 프롬프트가 선언한 인자 수만큼 `$1, $2, …` 힌트가 자동 생성되고, 입력한 위치 인자가 그 자리에 들어간다. **강** — `command/index.ts` L125-130

---

## B. Skills (opencode)

| 항목 | 내용 | 근거 |
| --- | --- | --- |
| **B-1. 목록 보기** | TUI 슬래시 명령 **`/skills`** (명령 ID `prompt.skills`, 제목 "Skills"). "Skills" 다이얼로그에 이름 + 설명(검색창 `Search skills…`) | **강** — [`packages/tui/src/component/prompt/index.tsx` L515-530](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/tui/src/component/prompt/index.tsx), [`packages/tui/src/component/dialog-skill.tsx`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/tui/src/component/dialog-skill.tsx) |
| | 전용 CLI 목록 명령은 **자료에 없음** (CLI 명령 목록에 skill 관련 항목 없음) | **중** — [`packages/opencode/src/index.ts` L81-103](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/index.ts) |
| **B-2. 직접 호출** | **둘 다 된다.** ① 모델 자동 호출: `skill` 도구 설명에 `<available_skills>` 목록이 들어가고 모델이 `skill({ name: "..." })`로 적재. ② 사용자 직접 호출: skill 하나하나가 **슬래시 명령**이 된다(`Command` 레지스트리에 `source: "skill"`로 병합, 템플릿 = SKILL.md 본문 + "Base directory for this skill: …" 안내). `/skills` 다이얼로그에서 고르면 입력창에 `/<skill이름> `가 들어간다 | **강** — [`command/index.ts` L133-150](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/command/index.ts), `skills.mdx`, `dialog-skill.tsx` |
| **B-3. 설치·공유** | 디렉터리에 폴더를 두는 방식이 기본. 추가로 설정 키 **`skills.paths`**(로컬 경로 배열)와 **`skills.urls`**(원격 URL 배열 — `<url>/index.json`을 받아 파일을 `~/.cache/opencode/skills`로 내려받음). skill 전용 패키지 매니저나 마켓플레이스는 **자료에 없음** | **강** — [`packages/core/src/v1/config/skills.ts`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/core/src/v1/config/skills.ts), [`packages/opencode/src/skill/discovery.ts`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/skill/discovery.ts), [`skill/index.ts` L205-228](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/skill/index.ts) |
| **B-4. 설치 경로 전체** | 문서 기준 6곳: `.opencode/skills/<name>/SKILL.md`, `~/.config/opencode/skills/<name>/SKILL.md`, `.claude/skills/<name>/SKILL.md`, `~/.claude/skills/<name>/SKILL.md`, `.agents/skills/<name>/SKILL.md`, `~/.agents/skills/<name>/SKILL.md`. 프로젝트 경로는 **cwd에서 git worktree 루트까지 거슬러 올라가며** 탐색. 소스상 패턴은 opencode 설정 디렉터리는 `{skill,skills}/**/SKILL.md`, 외부 호환 디렉터리(`.claude`/`.agents`)는 `skills/**/SKILL.md`, `skills.paths`/`skills.urls`는 `**/SKILL.md`. 추가로 내장 skill **`customize-opencode`** 가 항상 하나 있다. 끄기: `OPENCODE_DISABLE_EXTERNAL_SKILLS`, `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS`(또는 `OPENCODE_DISABLE_CLAUDE_CODE`) | **강** — `skills.mdx`, [`skill/index.ts` L21-24, L173-203, L278](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/skill/index.ts), [`packages/opencode/src/effect/runtime-flags.ts` L21-29](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/effect/runtime-flags.ts) |
| **B-5. agentskills.io 스펙** | 형식은 따른다: 디렉터리 + `SKILL.md` + YAML frontmatter `name`(필수)·`description`(필수). 이름 규칙 `^[a-z0-9]+(-[a-z0-9]+)*$`, 1–64자, `description` 1–1024자. 문서는 `license`/`compatibility`/`metadata`도 "인식"된다고 적지만, v1.19.6 로더가 실제로 읽어 쓰는 필드는 `name`·`description`뿐이고 나머지는 무시된다. `disable-model-invocation`·`allowed-tools`는 **자료에 없음**(지원 안 함). "디렉터리 이름과 `name` 일치" 요구가 문서에 있으나 로더 코드에서 검사 호출은 찾지 못했다(`SkillNameMismatchError` 타입만 정의돼 있음) | **강**(name/description, 이름 규칙) / **중**(디렉터리명 일치 미검사) — `skills.mdx`, [`skill/index.ts` L37-58, L104-138](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/skill/index.ts) |
| 권한 | skill 적재는 `permission.skill` 패턴으로 `allow`/`ask`/`deny` 제어. `deny`면 모델에게 **숨겨진다**. 에이전트별 덮어쓰기, `tools: { skill: false }`로 완전 비활성(그러면 `<available_skills>` 섹션 자체가 빠짐) | **강** — `skills.mdx` |

---

## C. 커스텀 슬래시 명령 · 플러그인 · 확장 (opencode)

### C-1. 파일로 명령 정의

- 경로: **`.opencode/commands/<name>.md`**(프로젝트), **`~/.config/opencode/commands/<name>.md`**(전역). 파일 이름이 명령 이름. (단수형 `command/`도 하위 호환 지원) **강** — [`commands.mdx`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/web/src/content/docs/commands.mdx), `config.mdx` L58
- 형식: **Markdown + YAML frontmatter**. frontmatter 키: `description`, `agent`, `model`, `subtask`. 본문이 프롬프트 템플릿. **강**
- JSON으로도 정의 가능: 설정의 **`command.<name>`** = `{ template(필수), description, agent, model, subtask }`. **강**
- 인자 문법: **`$ARGUMENTS`**(전체), **`$1 $2 $3 …`**(위치). **강**
- 셸 출력 주입: **`` !`command` ``** — 프로젝트 루트에서 실행되고 출력이 프롬프트에 들어간다. **강**
- 파일 참조: **`@<경로>`** — 파일 내용이 프롬프트에 자동 포함. **강**
- 내장 명령 덮어쓰기 가능(같은 이름이면 커스텀이 이긴다). **강**
- 내장 명령(서버측): `/init`("guided AGENTS.md setup"), `/review`("review changes [commit|branch|pr], defaults to uncommitted", `subtask: true`). **강** — [`command/index.ts` L45-88](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/command/index.ts)
- TUI 내장 슬래시 명령 중 `packages/tui/src`의 `slashName:` 리터럴로 고정된 이름(22개 정의 중 동적 이름 2개 제외): `agents`, `connect`, `debug`, `diff`, `editor`, `exit`, `help`, **`mcps`**, `models`, `move`, `new`, `org`, `sessions`, **`skills`**, `status`, `themes`, `update`, `variants`, `warp`, `workspaces`. **강** — `grep -rn "slashName:" packages/tui/src`.
  - 공식 문서 `tui.mdx`는 이와 별도로 `/compact`(별칭 `/summarize`), `/details`, `/export`, `/init`, `/redo`, `/share`, `/thinking`, `/undo`, `/unshare`도 나열한다(이 중 일부는 위 `slashName` 리터럴 목록에 없다 — 다른 경로로 등록되는 것으로 보인다. **약**).
  - 반대로 `tui.mdx`의 목록에는 `/mcps`·`/skills`가 **없다** → 문서가 최신이 아니다. **강**

### C-2. 플러그인 체계

- 형식: **JavaScript / TypeScript 모듈**. 기여 가능한 것:
  - 이벤트 훅(`event`), 설정 변형(`config`), **커스텀 도구**(`tool: { [id]: ToolDefinition }`), 프로바이더 인증(`auth`)·모델 목록(`provider`), 메시지/파라미터/헤더 가공(`chat.message`, `chat.params`, `chat.headers`), **권한 선응답(`permission.ask`)**, 명령 실행 전 가공(`command.execute.before`), 도구 실행 전/후 및 선언 변형(`tool.execute.before/after`, `tool.definition`), 셸 환경(`shell.env`), 실험적 메시지/시스템프롬프트/압축 훅.
  - **강** — 이전 조사 문서 및 [`packages/plugin/src/index.ts`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/plugin/src/index.ts)
- 구독 가능한 이벤트(문서 목록): `command.executed`, `file.edited`, `file.watcher.updated`, `installation.updated`, `lsp.client.diagnostics`, `lsp.updated`, `message.*`, `permission.asked`, `permission.replied`, `server.connected`, `session.*`, `todo.updated`, `shell.env`, `tool.execute.before/after`, `tui.prompt.append`, `tui.command.execute`, `tui.toast.show`. **강** — [`plugins.mdx` L142-209](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/web/src/content/docs/plugins.mdx)
- 배포·설치 (**강** — `plugins.mdx`):
  - 로컬 파일: `.opencode/plugins/`(프로젝트), `~/.config/opencode/plugins/`(전역) — 시작 시 자동 로드.
  - npm: 설정의 **`plugin: ["pkg", ...]`**. 시작 시 Bun으로 자동 설치, `~/.cache/opencode/node_modules/`에 캐시.
  - CLI 설치 명령: **`opencode plugin <module>`** (별칭 `opencode plug`), `--global`/`-g`, `--force`/`-f`. 끝나면 `Scope: global (…)` / `Scope: local (…)` 를 출력. **강** — [`packages/opencode/src/cli/cmd/plug.ts` L178-199](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/cli/cmd/plug.ts)
  - 로드 순서: 전역 설정 → 프로젝트 설정 → 전역 plugin 디렉터리 → 프로젝트 plugin 디렉터리.
  - 로컬 플러그인이 외부 npm 패키지를 쓰려면 `.opencode/package.json`에 의존성을 적는다(시작 시 `bun install`).
  - 공식 **마켓플레이스는 없다.** 문서의 `/docs/ecosystem#plugins` 표와 커뮤니티 `awesome-opencode`·`opencode.cafe`가 사실상의 목록. **강** — [`ecosystem.mdx`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/web/src/content/docs/ecosystem.mdx)
- 커스텀 도구는 플러그인과 별개 경로로도 가능: `.opencode/tools/*.ts`, `~/.config/opencode/tools/*.ts`. 파일 이름이 도구 이름, 복수 export는 `<파일>_<export>`. 같은 이름이면 내장 도구를 **대체**한다. **강** — [`custom-tools.mdx`](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/web/src/content/docs/custom-tools.mdx)

### C-3. 커스텀 명령과 skill은 합쳐졌는가

- **정의는 따로, 사용자에게는 한 목록.** `Command` 레지스트리가 네 출처를 합친다: 내장(`source: "command"`) / 설정·마크다운 사용자 명령(`"command"`) / **MCP 프롬프트(`"mcp"`)** / **skill(`"skill"`)**. 이름이 겹치면 먼저 등록된 쪽(= skill보다 명령)이 남는다(`if (commands[item.name]) continue`). **강** — [`command/index.ts` L22-150](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/command/index.ts)
- 즉 사용자는 `/` 하나로 내장 명령, 자기 명령, MCP 프롬프트, skill을 모두 부른다.

---

# 2. Pi (v1.7.0)

## A. MCP

> **출발점 문서 대비 변경**: v1.7.0에는 1차 MCP 클라이언트 패키지 `@earendil-works/pi-mcp`
> (공식 MCP SDK에 의존하지 않는 자체 구현)와, 그것을 코어에 붙이는 **번들 내장 확장
> `builtin:mcp`** 가 있다. 전용 문서도 있다: `packages/coding-agent/docs/mcp.md`.
> **강** — [`packages/mcp/package.json`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/mcp/package.json),
> [`packages/coding-agent/src/extensions/mcp/`](https://github.com/earendil-works/pi/tree/v1.7.0/packages/coding-agent/src/extensions/mcp),
> [`docs/mcp.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/mcp.md)

### A-1. 서버 추가 · 목록 · 상태 확인

| 수단 | 실제 표기 | 무엇을 보여 주는가 | 근거 |
| --- | --- | --- | --- |
| 슬래시 명령 | **`/mcp`** — description: "Manage MCP servers: sign in, reconnect, enable or disable, and change exposure" | TUI에서는 **관리 화면**: 설정된 서버를 상태·도구 수·exposure·설정 출처와 함께 목록화하고, **조치가 필요한 서버를 맨 위로** 정렬. 서버를 고르면 도구 목록과 연결 상세를 보고 **Reconnect / Sign in / Sign out / exposure 변경 / enable·disable**. 실패한 stdio 서버의 전체 오류와 **stderr 꼬리**까지 보여 준다 | **강** — [`docs/mcp.md` "Inspect or change a server"](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/mcp.md), [`src/extensions/mcp/index.ts` L1258-1262](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/extensions/mcp/index.ts), [`src/extensions/mcp/ui.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/extensions/mcp/ui.ts) |
| `/mcp` 하위 인자 | **`/mcp login <server>`**, **`/mcp logout <server>`**, **`/mcp reconnect <server>`** — 인자 자동완성 제공(서버 이름 + 현재 상태 설명) | TUI가 아닌 모드에서는 `/mcp`가 **상태 텍스트만 출력** | **강** — [`src/extensions/mcp/index.ts` L1258-1340](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/extensions/mcp/index.ts), `docs/mcp.md` |
| CLI | `pi mcp <add\|remove\|list\|login\|logout> [options]` — 세션 없이 동작(에이전트가 `bash`로 실행 가능). **CLI는 확장을 로드하지 않으므로 파일에 적힌 서버만 본다** | — | **강** — [`docs/cli.md` "MCP commands"](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/cli.md), `docs/mcp.md` |
| 세션 중 재적재 | **`/reload`** — 세션 밖에서 서버를 추가·변경한 뒤 실행 | — | **강** — `docs/mcp.md`, `docs/slash-commands.md` |

CLI 상세 (**강** — `docs/cli.md`):

- `pi mcp add <server> [options] -- <command> [args...]` — stdio 서버 추가/교체. `--env KEY=VALUE`(반복 가능), `--cwd <dir>`.
- `pi mcp add <server> [options] --url <url>` — Streamable HTTP 서버 추가/교체. `--header KEY=VALUE`(반복), `--bearer-token-env-var <NAME>`(→ `Authorization: Bearer ${NAME}`), `--oauth-client-id`, `--oauth-client-secret`, `--oauth-callback-port`, `--oauth-client-name`, `--oauth-client-registration <auto|cimd|dcr>`.
- 공통: `--exposure <mode>`, `--description <text>`, `--local`/`-l`(프로젝트 `.pi/mcp.json`에 쓰기). `add`는 연결하지 않으므로 `pi mcp list`로 확인.
- `pi mcp remove <server>` — 항목 삭제(저장된 OAuth 자격증명은 유지).
- `pi mcp list [--json]` — **활성 서버 전부에 실제로 접속해서** 상태·도구·오류를 출력. 설정 항목이 잘못됐거나 활성 서버가 연결되지 않으면 **exit 1**. 서버와 exposure가 다른 도구에 표시를 붙인다.
- `pi mcp login <server> [-l] [--timeout <seconds>]`(기본 300초) / `pi mcp logout <server> [-l]`.
- 로그: 서버의 logging notification이 **`~/.pi/agent/mcp.log`** 에 `<time> [<server>] <level> <logger>: <message>` 형식으로 쌓이고 5MB 넘으면 `mcp.log.1`로 회전.

### A-2. 설정 파일

- 경로와 범위 (**강** — `docs/mcp.md`, [`docs/configuration.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/configuration.md)):
  - 사용자 전역: **`~/.pi/agent/mcp.json`** (에이전트 디렉터리는 `PI_CODING_AGENT_DIR`로 변경 가능)
  - 프로젝트: **`.pi/mcp.json`** — **프로젝트 신뢰(project trust)가 허용된 뒤에만** 읽는다
  - 같은 이름이면 프로젝트 항목이 사용자 항목을 **대체**한다. 단 `command`/`url`/`type`이 없는 프로젝트 항목은 **`enabled`·`exposure`·`toolExposure`만 덮어쓰는 오버라이드**로 동작하고 `env`/`headers`/`auth`는 유지한다.
- 형식: **JSON, 최상위 키 `mcpServers`** (Claude Desktop/Claude Code/Cursor와 같은 모양).
- 전송 방식별 키 (**강** — `docs/mcp.md`):

| 전송 | 선택 방법 | 키 |
| --- | --- | --- |
| stdio | `command`가 있으면 stdio (`type`은 선택, `"stdio"`) | `command`(실행 파일 **하나**, 셸 문자열 아님), `args`(배열), `env`, `cwd`(상대경로는 세션 디렉터리 기준, `~/` 지원) |
| Streamable HTTP | `url`이 있으면 HTTP (`type`은 `"http"` 또는 `"streamable-http"`) | `url`, `headers`, `oauth` |
| SSE | **지원하지 않음** — `"sse"`는 거부된다. 문서는 SSE 엔드포인트를 안내하는 서버도 보통 `/sse` 대신 `/mcp`에서 streamable HTTP를 함께 제공한다고 덧붙인다 | — |

- 공통 키: `timeout`(**초**, 기본 60 — progress notification이 오면 리셋), `enabled: false`, `exposure`, `toolExposure`, `description`(한 문장. 시스템 프롬프트의 서버 목록, tool search 랭킹, codemode `describeNamespace()`에 쓰인다. 없으면 연결 후 서버 instructions 첫 줄 사용).
- 값 치환: `${GITHUB_TOKEN}` 환경변수, 그리고 **값 전체가 명령일 때** `!command` (예: `"Authorization": "!echo Bearer $(gh auth token)"`). **강**
- 이름 규칙: 영숫자·`_`·`-`만. 도구 이름은 **`mcp__<server>__<tool>`**. `-`와 `_`만 다른 이름은 같은 서버로 취급되어 두 번째는 거부된다.
- 잘못된 항목은 보고하고 건너뛰며 다른 서버 연결을 막지 않는다.
- **다른 클라이언트에서 이주하는 표**가 문서에 있다(Claude Desktop/Code/Cursor는 그대로 복사, VS Code는 `servers`에서 옮기고 `${input:...}`→`${NAME}`, Codex는 TOML→JSON, **OpenCode는 `"type":"local"`→stdio로 바꾸고 `command` 배열을 `command`+`args`로 쪼개고 `environment`→`env`, `{env:NAME}`→`${NAME}`**). **강** — `docs/mcp.md`

### A-3. 인증

- **OAuth 지원.** 인증이 필요하면 `/mcp`가 "needs sign-in"을 표시하고, **"Sign in"** 선택 / **`/mcp login <server>`** / **`pi mcp login <server>`** 로 로그인. 브라우저가 다른 기계에 있으면(SSH 등) **리다이렉트된 URL을 붙여넣는 화면**이 있다. 실행 중 세션은 다음 턴부터 새 자격증명을 쓴다. **강** — `docs/mcp.md`, `src/extensions/mcp/ui.ts`(`redirectUrl(...)`)
- 토큰 저장: **`~/.pi/agent/mcp-auth.json`**. 만료/거부 시 자동 갱신. 서버가 추가 scope를 요구하면 다시 로그인을 요청. 자격증명은 **서버 이름 + URL** 쌍에 귀속(같은 URL이라도 이름이 다르면 각각 로그인). **강**
- 클라이언트 식별: 기본은 **Client ID Metadata Document (CIMD)** — `https://pi.dev/oauth/client.json`, redirect `http://127.0.0.1:<port>/callback`. RFC 9207 `iss`를 안 보내는 서버에는 서버별 문서 `https://pi.dev/oauth/<id>/client.json`과 `/callback/<id>` 사용. 아니면 **동적 등록(DCR)**. 선택 키 **`oauth.clientRegistration`**: `auto`(기본) / `dcr` / `cimd`. **강**
- `oauth` 하위 키: `clientId`, `clientSecret`(환경변수·명령 가능), `callbackPort`(→ `http://127.0.0.1:<port>/callback`), `callbackUrl`(localhost/127.0.0.1/[::1] HTTP만), `scope`(공백 구분), `clientName`(등록 시 보내는 이름 — 기본 `pi`. 예: `{"oauth": {"clientName": "Claude Code"}}`), `authServerMetadataUrl`(권한 서버 메타데이터를 직접 지정). RFC 9728 보호 리소스 메타데이터 + RFC 8414 발급자 확인을 거친다. **강**
- Bearer 토큰·헤더: `headers: { "Authorization": "Bearer ${DOCS_TOKEN}" }`, CLI로는 `pi mcp add ... --bearer-token-env-var DOCS_TOKEN` 또는 `--header KEY=VALUE`. **`Authorization` 헤더가 있으면 OAuth는 적용되지 않는다.** **강**
- 참고: `pi auth login radius`는 (해당 로그인을 쓰는 전역 서버가 없을 때) Radius MCP 서버를 `~/.pi/agent/mcp.json`에 자동으로 추가한다. **강** — `docs/cli.md` "Credential commands"

### A-4. 도구 승인

- **코어에는 도구 호출 승인 UI가 없다.** 문서가 "모든 도구 호출 전에 승인을 묻지 않는다"고 명시한다. MCP 호출도 일반 도구 파이프라인을 지나므로, **확장의 `tool_call`/`tool_result` 핸들러(= 권한 게이트)** 가 승인을 담당한다. **강** — [`docs/security.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/security.md), `docs/mcp.md` "Permissions"
- 권한 확장이 쓸 수 있는 재료: `pi.getAllTools()`가 서버가 선언한 **`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`** 를 그대로 보고한다. 리소스 도구는 read-only로 표시. codemode 스크립트에서 난 호출은 codemode 호출 ID를 `parentToolCallId`로 갖는다. **강** — `docs/mcp.md`
- 번들 예제: `examples/extensions/permission-gate.ts`(위험한 bash 확인), `confirm-destructive.ts`, `protected-paths.ts`. **강** — [`examples/extensions/README.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/README.md)
- 대신 **노출 제어(exposure)** 가 사용자 조절의 핵심이다. 설정 키 **`exposure`**(서버 단위)와 **`toolExposure`**(도구 단위, 정확한 이름 또는 `*` 패턴):

| 값 | 동작 |
| --- | --- |
| `codemode` (**기본값**, 별칭 `codemode-deferred`) | 모델에 선언되지 않고 codemode 스크립트에서만 호출 가능(`searchTools()`, `describeTool()`, `ALL_TOOLS`) |
| `deferred` | `tool_search`가 일치하는 도구를 다음 호출용으로 선언할 때까지 숨김 |
| `direct` | 내장 도구처럼 모델에 선언 + codemode에서도 호출 가능 |
| `hidden` | 등록되지만 도달 불가 |

  **강** — `docs/mcp.md` "Control tool exposure". `pi mcp list`와 `/mcp`의 Tools 화면이 유효 exposure를 표시한다.
- CLI 필터: `--tools`는 **항목이 `mcp__`로 시작할 때만** MCP 도구까지 건드린다(예: `pi --tools read,codemode,'mcp__radius__*'`). `--exclude-tools 'mcp__*'`, **`--no-mcp`**(그 실행에서 내장 MCP 전체 비활성: 서버 연결 없음, MCP 도구 없음, `/mcp` 없음). 관련 설정: `"defaultTools": ["+codemode"]`, `"autoEnableCodemode": false`. **강** — `docs/cli.md`, `docs/mcp.md`
- 결과 크기: 텍스트 결과가 20KB를 넘으면 가운데를 `…N chars truncated…`로 잘라 모델에 주고 전문은 임시 파일로 저장(경로를 결과에 적음). **강**

### A-5. MCP resources (사용자 UI)

- **`@`멘션 같은 사용자 첨부 UI는 자료에 없음.** Pi의 `@path`는 로컬 파일/이미지 전용이고(`docs/cli.md` "Invocation and output"), 대화형 자동완성 제공자는 슬래시 명령 + 작업 디렉터리 파일 경로(`fd`)만 합성한다. **중** — [`docs/cli.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/cli.md), [`src/modes/interactive/interactive-mode.ts` L851-949](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/modes/interactive/interactive-mode.ts)
- 대신 **모델용 도구 3개**를 준다(문서가 "Codex와 OpenCode가 쓰는 리소스 도구"라고 밝힌다): **`list_mcp_resources`**, **`list_mcp_resource_templates`**, **`read_mcp_resource`**(`server` + `uri`). 텍스트는 텍스트로, 이미지는 이미지로, 그 외 바이너리는 임시 파일 경로로 전달. 이 세 도구의 exposure는 리소스를 가진 서버들 중 **가장 넓은 exposure**를 따른다. `ui://` 또는 `text/html;profile=mcp-app` (MCP Apps) 리소스는 렌더링하지 않으므로 **제외**되고 리소스 아이콘도 생략. **강** — `docs/mcp.md` "Use resources", [`src/extensions/mcp/resources.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/extensions/mcp/resources.ts)

### A-6. MCP prompts

- **지원하지 않는다.** `docs/mcp.md`에 prompts 절이 없고, `@earendil-works/pi-mcp` 클라이언트 소스에 `prompts/list`·`prompts/get` 구현이 없다(프로토콜 타입에 서버 capability `prompts?: { listChanged? }` 필드만 존재). 슬래시 명령 노출도 없다. **중** — [`packages/mcp/src/`](https://github.com/earendil-works/pi/tree/v1.7.0/packages/mcp/src) 전체 grep, [`packages/mcp/src/protocol/types.ts` L33](https://github.com/earendil-works/pi/blob/v1.7.0/packages/mcp/src/protocol/types.ts)

### A-7. (추가) MCP를 끄거나 바꾸기 — 사용자 관점

- `/mcp`를 등록하는 확장을 설치하면(예: `pi-mcp-adapter`) **내장 MCP 지원이 대체된다**: Pi는 `mcp.json`을 읽지 않고 서버도 연결하지 않으며 `/mcp`는 그 확장 것이 된다.
- 대체 없이 끄려면: `pi config`의 **Built-in** 항목에서 `mcp` 비활성, 또는 설정에 `"extensions": ["-builtin:mcp"]`, 또는 한 번만 `--no-mcp`.
- **강** — `docs/mcp.md` "Replace the built-in MCP support", [`docs/settings.md` "Resources"](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/settings.md)

---

## B. Skills (Pi)

| 항목 | 내용 | 근거 |
| --- | --- | --- |
| **B-1. 목록 보기** | 전용 `/skills` 같은 목록 명령은 **자료에 없음**. 실제 확인 경로는 ① 편집기에서 **`/`** 를 눌러 명령 검색 — skill은 `/skill:<name>`으로 설명과 함께 뜬다(명령 메뉴가 "세션에 적재된 리소스의 정확한 기준"이라고 문서가 안내), ② **시작 진단(startup diagnostics)** 출력, ③ **`pi config`** 로 발견된 리소스를 켜고 끄며 확인 | **강** — [`docs/slash-commands.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/slash-commands.md), [`docs/skills.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/skills.md), [`docs/packages.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/packages.md) |
| **B-2. 직접 호출** | **둘 다 된다.** ① 모델 자동 호출: 시스템 프롬프트에 skill의 `name`·`description`·경로만 넣고 모델이 `read`로 `SKILL.md`를 읽는다. ② 사용자 직접 호출: **`/skill:<name>`**. `/skill:<name>` 뒤의 인자는 적재된 지시 뒤에 **사용자 요청으로 덧붙는다**(예: `/skill:pdf-tools extract report.pdf`). frontmatter `disable-model-invocation: true`면 **명시 호출만** 가능. 설정 **`enableSkillCommands`**(기본 `true`)는 **명령 탐색 목록에 뜨는지**만 바꾸고, 직접 입력한 `/skill:name`은 계속 동작 | **강** — `docs/skills.md`, `docs/settings.md`, [`src/modes/interactive/interactive-mode.ts` L930-945](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/modes/interactive/interactive-mode.ts) |
| **B-3. 설치·공유** | 디렉터리에 두는 것이 기본. 공유는 **Pi 패키지**로: `pi install npm:@example/pi-tools@1.0.0` / `git:github.com/example/pi-tools@v1` / `https://…` / `./local-package`. `pi list`, `pi remove <source>`, `pi update --extensions`, `pi config`. `--local`/`-l`이면 `.pi/settings.json`에 기록(기본은 `~/.pi/agent/settings.json`). 설치 없이 한 번만: `pi -e npm:@example/pi-tools`(`~/.pi/agent/tmp/extensions/`에 캐시). **갤러리**: `package.json`에 `"keywords": ["pi-package"]`를 넣으면 **https://pi.dev/packages** 에 노출 자격이 생긴다(`pi.image`/`pi.video`로 미리보기) | **강** — `docs/packages.md`, `docs/cli.md` |
| **B-4. 설치 경로 전체** | ① 사용자: **`~/.pi/agent/skills/`** ② 프로젝트: **`.pi/skills/`** (프로젝트 신뢰 필요) ③ Agent Skills 공용 사용자: **`~/.agents/skills/`** ④ Agent Skills 공용 프로젝트: **`.agents/skills/`** — 작업 디렉터리에서 **상위 디렉터리로 거슬러 올라가며** 탐색, **저장소 루트에서 멈춤**(프로젝트 신뢰 필요). ⑤ 설정 `skills` 배열의 임의 경로, ⑥ Pi 패키지의 `skills/`, ⑦ CLI `--skill <path>`(반복 가능). **`.claude/skills` 는 읽지 않는다** — 소스에서 `.claude/skills` 탐색 경로를 찾지 못했다(참고로 `CLAUDE.md` 컨텍스트 파일은 읽는다). 끄기: `-ns`/`--no-skills` | **강**(①~⑦, 경로·상위탐색) / **중**(`.claude/skills` 미지원) — `docs/skills.md`, `docs/configuration.md`, [`src/core/package-manager.ts` L2690-2800](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/package-manager.ts), [`src/core/trust-manager.ts` L188-210](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/trust-manager.ts), `docs/cli.md` |
| **B-5. agentskills.io 스펙** | **명시적으로 구현한다** — 문서가 [Agent Skills specification](https://agentskills.io/specification)을 구현한다고 적는다. 디렉터리 + `SKILL.md` + frontmatter. 지원 필드: **`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`(실험적 사전 승인 도구 목록), `disable-model-invocation`**. 이름은 소문자·숫자·하이픈, 선·후·연속 하이픈 불가, 최대 64자, `description` 최대 1024자. **`name`이 부모 디렉터리와 달라도 요구하거나 경고하지 않는다**(다른 구현은 강제할 수 있으니 맞추는 게 이식성 있다고 안내). 깨진 `SKILL.md`와 `description` 없는 skill은 적재되지 않고, 이름 충돌은 **먼저 발견된 것**을 남기고 경고. 대부분의 잘못된 필드는 시작을 막지 않고 경고만 | **강** — `docs/skills.md` |
| 기타 | 번들 파일 참조는 skill 디렉터리 기준 상대 경로. `/reload`로 세션 중 재적재. 예시 모음으로 **anthropics/skills**와 **badlogic/pi-skills**를 안내 | **강** — `docs/skills.md` |

---

## C. 커스텀 슬래시 명령 · 확장 (Pi)

Pi는 **세 가지를 분리**한다: **Prompt Templates**(마크다운 = 재사용 프롬프트), **Skills**(마크다운 + 번들 파일 = 모델 지시), **Extensions**(TypeScript = 호스트 확장).

### C-1. 파일로 명령 정의 — Prompt Templates

- 경로: **`~/.pi/agent/prompts/<name>.md`**(사용자), **`.pi/prompts/<name>.md`**(프로젝트, 신뢰 필요). 관례 디렉터리는 **직계 `.md` 자식만** 읽는다. 중첩 파일은 설정 `prompts` 배열이나 패키지 매니페스트 글롭으로 지정. CLI `--prompt-template <path>`(반복), `-np`/`--no-prompt-templates`. **강** — [`docs/prompt-templates.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/prompt-templates.md), `docs/configuration.md`, `docs/cli.md`
- **파일 이름이 명령 이름** → `/review`.
- frontmatter: **`description`**(없으면 첫 비어 있지 않은 줄), **`argument-hint`**(`<필수>` / `[선택]` 표기 관례).
- 인자 치환 (**강** — `docs/prompt-templates.md`):

| 문법 | 결과 |
| --- | --- |
| `$1`, `$2`, … | 위치 인자 하나 |
| `$@` 또는 **`$ARGUMENTS`** | 모든 인자를 공백으로 이어붙임 |
| `${1:-default}` | 첫 인자 또는 기본값 |
| `${@:-default}` | 전체 인자 또는 기본값 |
| `${@:N}` | N번째부터 |
| `${@:N:L}` | N번째부터 L개 |

  인자는 셸 유사 따옴표 처리(`/review "API compatibility"` = 인자 1개). 단어 중간의 `'`는 그냥 글자, 닫히지 않은 따옴표도 글자로 남는다.
- **셸 출력 주입 문법은 코어에 없다.** 프롬프트 안에 `!{command}`를 펼치는 것은 **번들 예제 확장** `examples/extensions/inline-bash.ts`(`input` 이벤트 변환)다. 코어에 있는 것은 **편집기에서 `!cmd`** 로 명령을 돌려 출력을 대화에 넣기(출력을 모델에 안 보내려면 `!!cmd`)다. **강** — `examples/extensions/README.md`, [`docs/usage.md` "Run a terminal command"](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/usage.md)
- 템플릿은 에이전트에 들어가기 **전에** 펼쳐진다. 같은 이름의 확장 명령이 있으면 그쪽이 먼저 처리한다.

### C-2. 확장(Extensions) 체계

- 형식: **TypeScript / JavaScript 모듈**(`jiti`로 시작 시 적재), **default export 팩토리** `(pi: ExtensionAPI) => void | Promise<void>`. **샌드박스가 아니다** — 문서가 Pi 패키지는 전체 시스템 권한으로 실행된다고 경고한다. **강** — [`docs/extensions.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md), `docs/packages.md`
- 기여할 수 있는 것(사용자가 체감하는 것 위주): **도구**(`pi.registerTool`), **슬래시 명령**(`pi.registerCommand(name, { description, handler, getArgumentCompletions })`), **키 단축키**(`registerShortcut`), **CLI 플래그**(`registerFlag`), **프로바이더/가상 모델**(`registerProvider`·`registerVirtualModel`, OAuth 포함), **MCP 서버**(`pi.registerMcpServer(name, config)` — 그 세션에만 적용, `/mcp`에 "출처=확장"으로 뜬다), **메시지/엔트리 렌더러**, 그리고 TUI 거의 전부(`ctx.ui.select/confirm/input/notify/custom`, `setWidget`(편집기 위/아래), `setHeader`, `setFooter`, `setEditorComponent`, `setWorkingIndicator`, `setTitle`, `setHiddenThinkingLabel`). 이벤트 훅은 `session_*`·`agent_*`·`turn_*`·`message_*`·`tool_*`·`model_select`·`user_bash`·`input`·`before_provider_request`·`project_trust` 등 20종 이상이고 **반환값으로 차단/변형/대체**할 수 있다. **강** — `docs/extensions.md` 목차(L1567-2780), `docs/mcp.md` "Add servers from extensions"
- 경로: **`~/.pi/agent/extensions/`**, **`.pi/extensions/`**(신뢰 필요), 설정 `extensions` 배열, CLI `-e`/`--extension <path>`(반복), `-ne`/`--no-extensions`. **강** — `docs/configuration.md`, `docs/cli.md`
- 배포·설치 = **Pi 패키지** (B-3과 동일). 관례 디렉터리(`extensions/ skills/ prompts/ themes/`) 또는 `package.json`의 `pi` 매니페스트(글롭·제외 패턴 가능). `pi.changelogPath`로 업데이트 후 "Extension Updates" 변경 내역 표시. 호스트 제공 패키지(`@earendil-works/pi-ai`, `pi-agent-core`, `pi-coding-agent`, `pi-tui`, `typebox`)는 `peerDependencies`에 `"*"`로. **강** — `docs/packages.md`
- 리소스 선택: 설정 `packages` 항목의 객체 형태로 패키지별로 `extensions`/`skills`/`prompts`를 글롭·`!제외`·`+경로`·`-경로`로 걸러낸다. `pi config`(`--local`)로 GUI 토글. **강** — `docs/packages.md`
- `/reload`로 확장·skill·프롬프트 템플릿·컨텍스트 파일 재적재. 테마는 파일 변경 시 자동 핫리로드. **강** — `docs/slash-commands.md`

### C-3. 커스텀 명령과 skill은 합쳐졌는가

- **따로다.** 대화형 자동완성이 네 출처를 **한 `/` 목록으로 합성**하지만 각각 별개 개념이다:
  1. `BUILTIN_SLASH_COMMANDS` (내장)
  2. `promptTemplates` (파일 이름 그대로 `/<name>`)
  3. `extensionRunner.getRegisteredCommands()` (확장 명령 — 내장 이름과 겹치면 제외)
  4. `skill:<name>` (설정 `enableSkillCommands`가 켜져 있을 때)
  **강** — [`src/modes/interactive/interactive-mode.ts` L851-949](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/modes/interactive/interactive-mode.ts)
- 즉 **skill은 `/skill:` 접두어로 네임스페이스가 분리**돼 있어 사용자가 보기에도 "명령"과 "skill"이 구분된다(opencode는 skill이 `/스킬이름`으로 명령과 같은 평면에 들어간다).
- 문서화된 내장 슬래시 명령 (**강** — `docs/slash-commands.md`):
  - 모델·설정: `/settings`, `/model [provider/model]`, `/thinking [level]`, `/scoped-models`, `/login [provider]`, `/logout`, `/llama`
  - 세션·컨텍스트: `/new`, `/resume`, `/name [name]`, `/session`, `/tree`, `/fork`, `/clone`, `/compact [instructions]`, `/import <path>`
  - 내보내기·공유: `/copy`, `/export [path]`, `/share`, `/bug [description]`
  - 런타임·프로젝트: `/trust`, **`/mcp`**, `/reload`, `/hotkeys`, `/changelog`, `/quit`

### C-4. Pi: "기본으로 되는 것" vs "extension을 깔아야 되는 것"

**번들로 함께 설치되고 기본 활성인 내장 확장(4개)** — 설정 `extensions`에서 `builtin:` 이름으로 참조한다
(**강** — `docs/settings.md` "Resources", [`src/extensions/`](https://github.com/earendil-works/pi/tree/v1.7.0/packages/coding-agent/src/extensions)):

| 이름 | 사용자에게 보이는 것 |
| --- | --- |
| **`builtin:mcp`** | `/mcp` 명령, `mcp.json` 읽기, 서버 연결, MCP 도구·리소스 도구, `pi mcp` CLI |
| **`builtin:codemode`** | `codemode` 도구(기본 비활성. **codemode exposure 서버가 연결되면 MCP 확장이 켜 준다**) |
| **`builtin:tool-search`** | `tool_search` 도구(기본 비활성. **deferred exposure 서버가 있으면 켜 준다**) |
| **`builtin:llama.cpp`** | `/llama` 명령(llama.cpp 라우터의 모델 관리) |

`pi config`가 이들을 **Built-in** 항목으로 보여 준다. 끄기: `-builtin:<name>`(프로젝트 설정의 `+`/`-`가 사용자 설정을 덮어씀), `--no-extensions`, 개별 적재는 `-e builtin:<name>`.

**코어 기본 도구** (**강** — `docs/cli.md` "Tools"):

- 존재하는 내장 도구: `read`, `bash`, `powershell`(Windows), `edit`, `write`, `grep`, `find`, `ls`
- **기본 활성은 `read`, `bash`, `edit`, `write` 4개뿐** (`defaultTools` 설정으로 변경). `--tools`(평이한 이름이면 전체 대체, `+name`/`-name`이면 기본 선택에 가감), `--exclude-tools`, `-nbt`/`--no-builtin-tools`, `-nt`/`--no-tools`

**코어에 없고 번들 예제 확장으로 제공되는 것** (`examples/extensions/`, `pi --extension <path>`로 쓰거나 `~/.pi/agent/extensions/`에 복사)
(**강** — [`examples/extensions/README.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/README.md)):

| 사용자 기능 | 예제 확장 |
| --- | --- |
| 도구 호출 승인/차단 프롬프트 | `permission-gate.ts`, `confirm-destructive.ts`, `protected-paths.ts`, `dirty-repo-guard.ts` |
| **Todo 목록**(`/todos` 명령 + 도구) | `todo.ts` |
| **서브에이전트 위임**(별도 컨텍스트) | `subagent/` |
| **Claude Code 스타일 plan mode**(`/plan`, 단계 추적) | `plan-mode/` |
| 도구 켜고 끄기 UI(`/tools`) | `tools.ts` |
| 프리셋(`--preset`, `/preset`) | `preset.ts` |
| 프롬프트 안 `!{command}` 펼치기 | `inline-bash.ts` |
| git 체크포인트 / 종료 시 자동 커밋 | `git-checkpoint.ts`, `auto-commit-on-exit.ts` |
| 데스크톱 알림, 커스텀 푸터/헤더, vim 모달 편집기, 상태줄 | `notify.ts`, `custom-footer.ts`, `custom-header.ts`, `modal-editor.ts`, `status-line.ts` |
| 컨테이너/마이크로VM 격리 실행(`gondolin`) | `gondolin/` |
| 커스텀 프로바이더(Anthropic OAuth, GitLab Duo) | `custom-provider-anthropic/`, `custom-provider-gitlab-duo/` |
| 커스텀 압축 | `custom-compaction.ts`, `trigger-compact.ts` |
| `.claude/rules/` 읽어 시스템 프롬프트에 나열 | `claude-rules.ts` |

**코어에 있는 것** (확장 없이 됨): 세션 트리/포크/클론/재개, 압축(`/compact`), 프로젝트 신뢰(`/trust`), HTML·JSONL 내보내기와 `/share`, 테마, 키바인딩 커스터마이즈(`~/.pi/agent/keybindings.json`), `!cmd`/`!!cmd` 터미널 실행, `AGENTS.md`/`CLAUDE.md` 컨텍스트 파일(상위 디렉터리까지), `SYSTEM.md`/`APPEND_SYSTEM.md` 교체·추가, `/reload`, `/hotkeys`, `/bug`, `/changelog`. **강** — `docs/slash-commands.md`, `docs/configuration.md`, `docs/usage.md`

---

# 3. 두 하니스 차이 요약 (해석 — 사실 확인된 항목에서 끌어낸 정리)

> 아래는 **필자의 해석**이다. 위 표의 개별 사실은 근거가 붙어 있지만, 이 절의 묶음·평가는 추론이다.

### 3-1. MCP

| 축 | opencode | Pi |
| --- | --- | --- |
| 설정 형식 | `opencode.json`의 `mcp` 키, `type: local/remote` (독자 스키마) | `mcp.json`의 `mcpServers` 키 (**Claude Desktop/Code/Cursor 호환 스키마**). 문서에 **opencode→Pi 변환 표**까지 있다 |
| 범위 | 전역/프로젝트 + 원격 조직 기본값(`.well-known/opencode`) + MDM 관리형까지 **8단 우선순위** | 전역/프로젝트 2단. 프로젝트는 **project trust 통과 후**에만 |
| 전송 | Streamable HTTP → SSE **자동 폴백** | Streamable HTTP만. **SSE는 명시적으로 거부** |
| 타임아웃 단위 | `timeout` = **밀리초**, 기본 5000 | `timeout` = **초**, 기본 60 |
| 서버 추가 CLI | `opencode mcp add`(대화형 위저드 있음) | `pi mcp add`(플래그 중심, 비대화형). `pi mcp list`는 **실제로 접속해 보고 exit code로 알려 준다**(CI 친화) |
| TUI 화면 | `/mcps` 토글 다이얼로그 + **상시 사이드바 패널** + `/status` 요약 → "보이지만 할 수 있는 조작은 on/off" | `/mcp` **관리 화면** → 상태·도구·exposure·출처, 재연결·로그인/아웃·exposure 변경·enable/disable, **stderr 꼬리**까지. 조치 필요 서버 우선 정렬 |
| OAuth | 자동 감지 + RFC 7591 DCR, `opencode mcp auth/logout/auth list/debug`, 토큰 `~/.local/share/opencode/mcp-auth.json` | 자동 감지 + **CIMD(`pi.dev/oauth/client.json`) 우선, DCR 폴백**, `clientRegistration: auto\|cimd\|dcr`, `clientName`·`authServerMetadataUrl` 같은 **우회 손잡이**, SSH용 리다이렉트 URL 붙여넣기, 토큰 `~/.pi/agent/mcp-auth.json` |
| 컨텍스트 비용 관리 | 문서가 "MCP는 컨텍스트를 먹으니 조심하라"고 경고하고, **글롭으로 도구를 끄는 것**(`tools: {"my-mcp*": false}`)과 에이전트별 활성화를 권한다 | **구조로 해결한다**: 기본 exposure가 `codemode`여서 MCP 도구가 애초에 모델에 선언되지 않고 codemode 스크립트/`tool_search`로만 닿는다. `direct`/`deferred`/`hidden`과 도구 단위 `toolExposure`로 단계 조절 |
| 도구 승인 | **내장 권한 시스템**: `permission` 키, 도구 이름 단위, `allow/ask/deny`, 글롭, 에이전트별, `once/always/reject` UI, `--auto`. **기본은 모두 allow(안 물음)** | **코어에 승인 UI 없음.** 확장(`tool_call` 훅)이 담당. 대신 서버가 준 `readOnlyHint`/`destructiveHint` 등을 확장에 넘겨 준다 |
| MCP resources | **`@`멘션으로 사용자가 직접 첨부 가능** + 모델용 도구 3종 | 모델용 도구 3종만(이름은 opencode와 동일). **사용자 멘션 UI 없음** |
| MCP prompts | **`/<서버>:<프롬프트>` 슬래시 명령으로 노출**(인자 `$1,$2…`) | **미지원** |
| 도구 이름 | `<서버>_<도구>` | `mcp__<서버>__<도구>` |
| 대체 가능성 | — | **내장 MCP 자체를 확장으로 교체 가능**(`/mcp`를 등록하는 확장이 이기고 `mcp.json`도 안 읽는다), `--no-mcp`로 한 번만 끄기 |

### 3-2. Skills

- **거의 같은 자리에 수렴했다**: 둘 다 `SKILL.md` + frontmatter `name`/`description`, 이름 규칙(소문자-하이픈, ≤64자), `description` ≤1024자, 설명만 시스템 프롬프트에 넣고 본문은 필요할 때 적재.
- **스펙 충실도**: Pi가 더 넓다(`license`, `compatibility`, `metadata`, `allowed-tools`, **`disable-model-invocation`** 까지). opencode는 실제로 `name`/`description`만 쓴다.
- **호환 경로**: opencode는 **`.claude/skills`까지 읽는다**(Claude Code 상호운용 적극). Pi는 `.agents/skills`만 읽고 `.claude/skills`는 읽지 않는다 — 다만 `pi-skills` 쪽 안내처럼 심볼릭 링크로 양쪽을 쓰는 관행이 있다.
- **호출 표기**: opencode는 skill이 `/스킬이름`으로 **명령과 같은 평면**에 들어간다(이름 충돌 가능, 먼저 등록된 명령이 이김). Pi는 **`/skill:이름`** 으로 분리.
- **공유 수단**: opencode는 파일 복사 + `skills.urls`(원격 `index.json` 당겨오기) — **패키지 매니저 없음**. Pi는 **Pi 패키지(npm/git/로컬)와 pi.dev 갤러리**로 skill·프롬프트·테마·확장을 한 단위로 배포.
- **접근 제어**: opencode는 `permission.skill` 패턴으로 `allow/ask/deny`(deny면 모델에 숨김), `tools: { skill: false }`로 전면 차단 — **Pi에는 이에 대응하는 코어 기능이 없다**(대신 `pi config`로 리소스 자체를 끄거나 패키지 필터로 거른다).

### 3-3. 커스텀 명령 · 확장

- **명령 문법은 사실상 호환**: 둘 다 마크다운 파일 이름 = 명령 이름, frontmatter `description`, `$ARGUMENTS`/`$1 $2`. Pi는 여기에 셸류 기본값 문법(`${1:-default}`, `${@:N:L}`)과 `argument-hint`를 더했고, opencode는 **frontmatter로 `agent`/`model`/`subtask`를 지정해 명령 단위로 모델·에이전트를 바꾸고 서브에이전트로 돌릴 수 있다**(Pi 코어에는 서브에이전트가 없다 — 예제 확장 `subagent/`).
- **셸 출력 주입**: opencode는 `` !`cmd` `` 가 **코어 기능**. Pi는 코어에 없고 예제 확장(`inline-bash.ts`) — 대신 `!cmd` 터미널 실행이 코어.
- **확장 모델의 성격 차이**가 가장 크다:
  - opencode 플러그인은 **서버 측 에이전트 파이프라인 훅**이 중심이다(인증/프로바이더/도구/권한/메시지 변형). TUI 손잡이는 `tui.*` 이벤트 3개 정도로 제한적이고, 사용자 UI는 opencode가 소유한다.
  - Pi 확장은 **TUI 자체를 바꾸는 것까지 포함**한다(푸터·헤더·위젯·편집기 컴포넌트·오버레이 교체, DOOM을 오버레이로 띄우는 예제까지). 그리고 **MCP·codemode·tool_search 같은 "내장" 기능조차 같은 확장 API로 구현돼 있어 사용자가 교체·비활성할 수 있다.**
- **"코어에 뭐가 들어 있나"의 철학 차이**: opencode는 에이전트(build/plan/general/explore), 권한 시스템, todo, 서브에이전트(`task` 도구), LSP, 포매터, 세션 공유 등을 **코어에 넣고 설정으로 조절**한다. Pi는 **코어를 얇게 두고(도구 8개, 기본 4개)** 승인·todo·plan mode·서브에이전트까지 예제 확장으로 내보냈다. 사용자 체감으로는 **opencode = 설정 파일로 조이는 하니스**, **Pi = 코드로 조립하는 하니스**다.
- **설치·배포**: opencode는 플러그인만 npm(`opencode plugin <module>`), skill·명령·도구는 파일 복사. Pi는 **확장·skill·프롬프트·테마를 Pi 패키지 하나로 묶어** `pi install`/`pi list`/`pi remove`/`pi update`/`pi config`로 관리하고 pi.dev 갤러리까지 있다 — **패키지 매니저형 생태계는 Pi가 앞서 있다.**
- **마켓플레이스**: 둘 다 중앙 심사형 마켓플레이스는 없다. opencode는 문서 `ecosystem` 표 + `awesome-opencode`/`opencode.cafe`, Pi는 `pi-package` 키워드 기반 pi.dev 갤러리.

---

## 부록: 확인하지 못한 항목 ("자료에 없음")

- opencode: skill 목록을 보는 **CLI** 명령 (TUI `/skills`만 확인)
- opencode: skill 전용 패키지 매니저·마켓플레이스
- opencode: skill frontmatter의 `disable-model-invocation` / `allowed-tools` 대응 기능
- Pi: MCP **prompts** 지원
- Pi: MCP **resources**의 사용자 첨부(`@`멘션) UI
- Pi: skill 전용 목록 슬래시 명령(`/skills` 같은 것)
- Pi: `.claude/skills` 탐색
- 양쪽: 공식 중앙 마켓플레이스

## 조사 방법 메모

- 태그 고정 얕은 clone:
  `(로컬 작업 디렉터리)` (v1.19.6),
  `(로컬 작업 디렉터리)` (v1.7.0). 읽기만 했고 실행·설치·빌드는 하지 않았다.
- 슬래시 명령 목록은 문서가 아니라 명령 정의 소스에서 뽑았다
  (opencode: `packages/tui/src/app.tsx`의 `slashName` + `packages/opencode/src/command/index.ts`,
  Pi: `docs/slash-commands.md` + `src/modes/interactive/interactive-mode.ts`의 `createBaseAutocompleteProvider`).
  그 결과 opencode 공식 문서 `tui.mdx`의 명령 목록에 `/mcps`·`/skills`가 빠져 있고,
  `mcp-servers.mdx`에 `opencode mcp add`가 빠져 있다는 것을 확인했다.
