# Hermes Agent / OpenClaw — 사용자 관점 기능 조사 (MCP · Skills · 커스텀 명령/플러그인)

조사일: **2026-12-02**

## 머리말 (조사 대상과 근거 기준)

| 항목 | Hermes Agent | OpenClaw |
|---|---|---|
| 저장소 | `NousResearch/hermes-agent` (`gh api`로 확인, fork 아님) | `openclaw/openclaw` (`gh api`로 확인, fork 아님. `steipete/openclaw`는 `vercel-labs/openclaw`의 fork라서 정본 아님) |
| 최신 릴리스 태그 | `v0.23.5` ("Hermes Agent v0.23.5", 2026-11-28 공개) | `v2026.11.13` ("openclaw 2026.11.13", 2026-12-01 공개) |
| clone 커밋 SHA | `a428f5344f777ccafe389c79d5b09384abef1437` | `4325eea797d92cc7782964e0c4a6f1c48a9b0ab0` |
| 공식 문서 | https://hermes-agent.nousresearch.com/docs/ (저장소 `website/docs/`에 동일 소스) | https://docs.openclaw.ai/ (저장소 `docs/`에 동일 소스) |
| 로컬 clone | `…/scratchpad/harnessui/src/hermes-agent` | `…/scratchpad/harnessui/src/openclaw` |

근거 강도 표기: **강** = 태그 고정 소스/공식 문서에서 직접 확인, **중** = 간접적으로만 확인, **약** = 추론.

### 출발점 문서(2026-11-18 기준)와 달라진 점 — 먼저 적어 둘 것

1. **OpenClaw MCP는 더 이상 `mcporter` 브리지가 아니다.** 출발점 문서는 VISION.md를 인용해 "MCP는 mcporter 스킬로만 지원, 코어에 MCP 런타임을 넣지 않는다"라고 적었다. v2026.11.13에서는 **코어에 자체 MCP 클라이언트가 들어 있고**(`mcp.servers` 설정, `openclaw mcp` 서브커맨드 13개, Control UI **Settings → MCP** 페이지, OAuth 로그인, MCP Apps 호스트), `mcporter`는 `config/mcporter.json`의 별개 레지스트리로 남아 있다(`openclaw mcp list`는 mcporter 서버를 포함하지 않는다고 문서가 명시). 근거: `docs/tools/mcp.md`, `docs/cli/mcp.md` — **강**
2. OpenClaw 문서 용어는 "extension"보다 **"plugin"**이 정본이다. 저장소 디렉터리는 여전히 `extensions/`이고 설치 경로도 `~/.openclaw/extensions`지만, 사용자 문서·CLI·슬래시 명령은 모두 `plugins`를 쓴다. 또 extension(39개)이 아니라 **200개 이상**으로 늘었다. 근거: `ls extensions`, `docs/cli/plugins.md` — **강**
3. Hermes의 `hermes claw migrate` / `hermes import-agent`는 코어에서 빠져 공식 플러그인 `agent-importers`로 이동했다. 근거: `website/docs/reference/cli-commands.md` — **강**

---

# 1. Hermes Agent (v0.23.5)

## A. MCP

### A-1. 서버 추가·목록·상태 확인 (실제 명령 이름과 플래그)

**CLI: `hermes mcp <subcommand>`** — 근거: [`website/docs/reference/cli-commands.md`](https://github.com/NousResearch/hermes-agent/blob/v0.23.5/website/docs/reference/cli-commands.md) (`## hermes mcp`) — **강**

| 명령 | 하는 일 |
|---|---|
| `hermes mcp` (또는 `hermes mcp picker`) | **대화형 카탈로그 피커** (기본 동작) |
| `hermes mcp catalog` | Nous 승인 MCP 목록을 평문으로 (스크립트용) |
| `hermes mcp install <name>` | 카탈로그 엔트리 설치 (예: `hermes mcp install deepwiki`) |
| `hermes mcp add <name> [--url URL] [--command CMD] [--auth oauth\|header] [--args ...]` | 커스텀 서버 추가 + 자동 도구 탐색. `--args`는 나머지 argv를 stdio 명령에 넘기므로 맨 뒤에 둬야 함 |
| `hermes mcp remove <name>` (alias `rm`) | 설정에서 서버 제거 |
| `hermes mcp list` (alias `ls`) | 설정된 MCP 서버 목록 |
| `hermes mcp test <name>` | 연결 테스트 (서버가 실제로 응답한 HTTP 상태·URL·본문 앞부분까지 출력) |
| `hermes mcp configure <name>` (alias `config`) | 서버별 도구 선택 체크리스트 재오픈 |
| `hermes mcp login <name>` | OAuth 서버 재인증 강제. `--flow device` 로 device-code 흐름 |
| `hermes mcp add <name> --preset codex` | 프리셋. 현재 프리셋은 `codex` 하나뿐 (`codex mcp-server` stdio) |

**슬래시 명령**: `/mcp` 는 **없다**. MCP 관련 슬래시 명령은 `/reload-mcp` (alias `/reload_mcp`) 하나로, "config.yaml에서 MCP 서버를 다시 읽고 도구 가용성을 재프로브"한다. CLI와 메시징 게이트웨이 양쪽에서 동작. 근거: [`website/docs/reference/slash-commands.md`](https://github.com/NousResearch/hermes-agent/blob/v0.23.5/website/docs/reference/slash-commands.md) L121, L304, L323 — **강**

**대화형 피커 화면**은 각 엔트리를 상태와 함께 보여준다 — **강** (`website/docs/user-guide/features/mcp.md`):

```
deepwiki     available              Ask questions about public GitHub repositories
linear       enabled                Linear issue/project management (remote OAuth)
github       installed (disabled)   GitHub repo + PR tools
```
행에서 Enter를 누르면 설치(필요 자격증명 입력 포함)/활성/비활성/제거. 더 새로운 `manifest_version`을 요구하는 엔트리는 `⚠ '<name>' requires a newer Hermes` 경고로 표시된다.

**설치 시 도구 선택 체크리스트** (SPACE 토글, ENTER 확정):
```
Select tools for 'linear' (SPACE toggle, ENTER confirm)
  [x] find_issues       Find issues matching a query
  [ ] delete_workspace  Delete a Linear workspace
```
체크된 것만 `mcp_servers.<name>.tools.include`에 기록된다. 전부 선택하면 필터를 쓰지 않는다. `cloudflare`처럼 도구가 ~3,300개인 엔트리는 체크리스트를 건너뛰고 `tools.exclude`(차단 목록)를 쓴다. — **강**

**그 밖의 사용자 화면** — **강**
- **채팅에서 자연어로**: "add the Linear MCP"라고 하면 에이전트가 `manage_connections`를 `mcp: true` 타깃으로 호출하고 **설정 카드**가 뜬다. 데스크톱=다이얼로그, TUI(`hermes --tui`)=컴포저 위 콜아웃, 클래식 CLI=패널. 카드는 필드 입력 → Connect/Cancel → Authorization(브라우저 링크, Hermes가 자동으로 브라우저를 열지 않음) → Save → 도구 목록 등록 순서. 메시징 앱에는 카드가 없고 에이전트가 CLI 명령을 중계한다.
- **웹 대시보드 MCP 페이지**: 카탈로그 엔트리별 transport, auth 종류, 엔드포인트 URL(HTTP) 또는 command+args(stdio), git 설치 source/ref와 bootstrap 명령, 설정 노트를 보여주고 `source:`는 클릭 가능한 링크로 렌더. Install 전에 무엇을 실행하는지 확인하라는 용도.
- **데스크톱 컴포저 pill**: 매니페스트의 `suggest:`(`keywords:`, `hosts:`)에 걸리면 초안에 "Add &lt;server&gt;" 원클릭 pill을 제안.
- **배너/TUI 세션 패널**: `lazy` 서버를 `3 tool(s) (lazy, starts on first use)`로 표시.
- **`/context` / `/context all`**: 컨텍스트 분해 표에 `MCP` 카테고리 토큰 비용이 따로 나온다.
- 시작 요약(`agent.log`): `MCP: registered 116 tool(s) from 4 server(s) (2 failed: github (Connection closed); …)`

### A-2. 설정 파일 (경로·범위·형식·전송별 키)

- 경로/형식: **`~/.hermes/config.yaml`** (YAML), 최상위 블록 `mcp_servers:`. 비밀값은 `~/.hermes/.env`. 프로필을 쓰면 `~/.hermes/profiles/<name>/`. 근거: `website/docs/user-guide/configuration.md`, `website/docs/reference/mcp-config-reference.md` — **강**
- **범위: 사용자(프로필) 전역만**. MCP 서버를 프로젝트 단위로 선언하는 경로는 문서·코드 어디에도 없다. 프로젝트 단위로 쓰는 것은 skills(`<project>/.hermes/skills/`, `<project>/.agents/skills/`)와 plugins(`./.hermes/plugins/`)뿐. — **중** (부재 확인)
- Claude Code 사용자용 안내: "`~/.claude.json`의 `mcpServers` 블록이 Hermes `config.yaml`의 `mcp_servers`에 대응하고, `hermes import-agent claude-code`가 MCP 서버·skills·instructions를 옮겨 준다." — **강**

**전송별 키 이름** — 근거: [`website/docs/reference/mcp-config-reference.md`](https://github.com/NousResearch/hermes-agent/blob/v0.23.5/website/docs/reference/mcp-config-reference.md) — **강**

| 전송 | 키 |
|---|---|
| stdio | `command`, `args`, `env`, `cwd` |
| Streamable HTTP (기본) | `url`, `headers`, `ssl_verify`, `client_cert`, `client_key`, `identity_header`, `skip_preflight` |
| 레거시 SSE | 위 HTTP 키 + **`transport: sse`** (명시 지정. 미지정이면 Streamable HTTP, 실패 시 SSE 자동 폴백) |
| 공통 | `enabled`, `timeout`(기본 300s), `connect_timeout`(기본 60s), `keepalive_interval`, `lazy`, `idle_timeout_seconds`, `max_lifetime_seconds`, `single_instance`, `supports_parallel_tool_calls`, `protocol`(`auto`\|`stateless`\|`legacy`), `events`, `trust`, `tool_costs`, `spend_limit`, `cost_unit`, `tools`, `auth`, `oauth`, `sampling`, `elicitation` |

예:
```yaml
mcp_servers:
  filesystem:                       # stdio
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/home/user/projects"]
  remote_api:                       # Streamable HTTP
    url: "https://mcp.example.com/mcp"
    headers:
      Authorization: "Bearer ***"
  linear:                           # 원격 OAuth
    url: "https://mcp.linear.app/mcp"
    auth: oauth
```

변수 치환(사용자가 알아야 하는 부분) — **강**: 문자열 어디서나 `${VAR}` 또는 Cursor식 `${env:VAR}` 사용 가능(둘이 같은 변수로 해석되어서 Cursor/Claude 설정 스니펫을 그대로 붙여도 동작). Cursor식 컨텍스트 변수 `${userHome}`, `${workspaceFolder}`, `${workspaceFolderBasename}`, `${pathSeparator}` / `${/}`도 치환된다(대소문자 구분). 원격 서버의 `url`/`headers`에서 변수가 비어 있으면 401 대신 **연결 실패로 닫고** 상태 메시지에 변수명을 적는다.

도구 이름 규칙 — **강** (코드 확인): `tools/mcp_tool_schema.py`에 `MCP_TOOL_NAME_PREFIX = "mcp__"`, 주석에 "Claude Code, Codex, OpenCode가 공유하는 규약"이라고 적혀 있다. 즉 **`mcp__<server>__<tool>`** (예: `mcp__github__create_issue`), 64자 초과 시 클램프. 글자·숫자·`_` 외 문자는 `_`로 치환. 유틸리티 도구도 같은 접두사(`mcp__<server>__read_resource` 등).
> 주의: 같은 저장소의 `website/docs/user-guide/features/mcp.md`에는 구형 표기 `mcp_<server_name>_<tool_name>`이 남아 있다. 코드와 `reference/mcp-config-reference.md`가 이중 밑줄이므로 **현재 표기는 `mcp__…__…`**로 보는 것이 맞다. — 코드 **강**, 문서 불일치 지적은 **강**

서버별 런타임 toolset 이름: `mcp-<server>` (`/toolsets`에서 보임). — **강**

### A-3. 인증

- **OAuth 2.1 + PKCE 지원**: 서버 엔트리에 `auth: oauth` 한 줄. 메타데이터 디스커버리·클라이언트 식별·PKCE·토큰 교환·리프레시·step-up auth를 MCP Python SDK가 처리. 클라이언트 식별은 **CIMD**(Client ID Metadata Document) 우선, 미지원 서버에는 **DCR**(동적 클라이언트 등록) 폴백 — 둘 다 자동, 설정할 것 없음. — **강**
- **로그인 명령**: `hermes mcp login <server>`. 옵션 `--flow device`(RFC 8628 device-code), 서버 엔트리에 `oauth.flow: device`로 기본값 지정 가능. 대시보드/데스크톱의 **Authorize** 버튼도 같은 일을 한다. — **강**
- 토큰 저장: `~/.hermes/mcp-tokens/<server>.json` (0o600). 명명 프로필은 `~/.hermes/profiles/<name>/mcp-tokens/`. — **강**
- **Bearer 토큰·헤더 방식**: `headers:` 매핑에 직접 넣는다(`Authorization: "Bearer ***"`), 또는 `hermes mcp add <name> --auth header`. 비밀값은 `${VAR}`로 참조하고 실제 값은 `~/.hermes/.env`. — **강**
- 자체 OAuth 앱이 필요한 서버(DCR 미지원): `oauth.client_id` / `oauth.client_secret` / `redirect_host` / `redirect_port` / `redirect_uri` / `oauth.scope` / `oauth.timeout`을 엔트리에 적는다. 예시로 Asana V2(`https://mcp.asana.com/v2/mcp`), Google Drive(`https://drivemcp.googleapis.com/mcp/v1`)가 문서에 나온다. — **강**
- 원격/헤드리스 호스트용 사용자 동선 4가지: 데스크톱 앱이 콜백을 내 기기에서 받아 중계 / 터미널에 "Or paste the redirect URL here…" 붙여넣기 / device-code / SSH 포트포워딩 / 공개 HTTPS 콜백(`oauth.redirect_uri`). — **강**
- mTLS: `client_cert`(단일 결합 PEM, 또는 `[cert, key]`, `[cert, key, password]`), `client_key`, `ssl_verify`(bool 또는 CA 번들 경로). — **강**
- 사용자 식별 헤더: `identity_header: {name, value_from: static|profile, value}`. — **강**

### A-4. 도구 승인

핵심 설정 키는 **`mcp_servers.<name>.trust`** — 값 `full`(기본) 또는 `untrusted`. 근거: `website/docs/reference/mcp-config-reference.md` `trust` 행 — **강**

- `trust: full` → 묻지 않는다.
- `trust: untrusted` → `readOnlyHint: true` 애노테이션이 없는 **모든 쓰기 가능 도구 호출마다** 표준 승인 화면이 뜬다. 프롬프트 선택지는 **Allow Once / Session(이 채팅 남은 동안 그 도구) / Always**.
  - **Always**는 `command_allowlist`에 **`mcp:<server>/<tool>`** 형식으로 기록된다(엔트리를 지우면 다른 채팅에서 즉시 취소됨, 답한 그 채팅은 끝날 때까지 유지). 각 선택은 도구 하나만 커버하고 서버 전체로 번지지 않는다.
  - 인식 불가한 `trust` 값은 `untrusted`로 간주(fail-closed).
- 승인을 건너뛰는 스위치: `/yolo`(해당 채팅), `--yolo`(해당 프로세스), `approvals.mode: off`(해당 프로필).
- **비용·예산 승인**: `tool_costs`(도구별 비용, 숫자/`[min,max]`/`{credits, note}`), `spend_limit`(채팅당 예산), `cost_unit`(기본 `credits`). 프롬프트에 `Costs about 20 credits.` + `This chat has used about 40 credits on 'renders' (limit 100).`가 함께 뜬다. 한도를 넘기는 호출은 `trust: full` 서버에서도, YOLO/`approvals.mode: off`에서도 묻는다(그 프롬프트는 Allow Once/Deny만 제공). 답할 사람이 없는 환경(cron, `hermes chat -q`)에서는 실행 없이 거부. — **강**
- 도구 노출 자체를 줄이는 설정(승인과 별개의 방어선): `tools.include` / `tools.exclude`(둘 다 fnmatch 글롭 허용, 동시 지정 시 `include` 우선), `tools.resources: false`, `tools.prompts: false`, `enabled: false`. — **강**
- 세션별 도구 on/off: 슬래시 명령 `/tools [list|disable|enable] [name...]` (도구를 끄면 세션 리셋). `hermes tools`는 플랫폼별 도구 설정 curses UI. — **강**

### A-5. MCP resources — `@`멘션 UI 있나?

**없다.** Resources는 서버가 그 capability를 실제로 advertise할 때만 **유틸리티 도구**로 등록되어 모델이 호출한다: `list_resources`, `read_resource` (등록명 `mcp__<server>__read_resource`). `tools.resources: false`로 끌 수 있다. — **강**

Hermes의 `@` 자동완성은 **MCP와 무관한 자체 "context references"** 체계다: `@diff`, `@staged`, `@file:path`(`@file:main.py:10-25` 줄 범위 지원), `@folder:`, `@git:`, `@url:`. 대화형 CLI에서 `@` 입력 시 자동완성이 뜨고, 메시지 전송 전에 내용이 `--- Attached Context ---` 아래로 인라인 확장된다. 메시징 플랫폼에서는 확장되지 않는다. 자격증명 노출 방지용으로 차단 경로 목록이 있다. 근거: `website/docs/user-guide/features/context-references.md` — **강**

### A-6. MCP prompts — 슬래시 명령으로 노출되나?

**안 된다.** prompts도 서버가 capability를 advertise할 때만 유틸리티 **도구**로 등록된다: `list_prompts`, `get_prompt` (등록명 `mcp__<server>__get_prompt`). `tools.prompts: false`로 끌 수 있다. 슬래시 명령으로 자동 노출하는 경로는 문서·코드에 없다. — **강** (존재 확인) / 슬래시 미노출은 **중** (부재 확인)

참고로 실험적 **MCP events**(`events: true`)는 유틸리티 도구 3개를 추가한다: `list_event_types`, `subscribe_event`, `unsubscribe_event`. 구독은 **사용자 승인 필수**(무인 에이전트 실행을 시작시키므로, 승인 화면이 instructions와 전달 대상을 전문 그대로 보여 준다). `platforms.webhook.extra.public_url`(HTTPS)과 실행 중인 게이트웨이가 필요. — **강**

---

## B. Skills (Hermes)

### B-1. 목록 보기

| 방법 | 표면 |
|---|---|
| `hermes skills list` (`--source hub` 등) | CLI |
| `hermes skills browse` / `search` / `inspect` | CLI (레지스트리 탐색) |
| `/skills list`, `/skills browse`, `/skills search …`, `/skills inspect …` | 채팅(검색·설치는 CLI 전용, 아래 주의) |
| `/help skills` | 전체 skill 명령 목록 (기본 `/help`은 한 줄 카운트로 접어 둠) |
| `/palette` (= **Ctrl+P**) | 퍼지 커맨드 팔레트 — 모든 명령 + skill을 필터, Enter는 컴포저에 삽입만 하고 자동 실행하지 않음 |
| `/context all` | skill별 비용(인덱스 비용 vs SKILL.md 로드 비용) 목록 |
| `skills_list` 도구 | 모델용(name/description만 반환, progressive disclosure) |
| 대시보드 Skills 페이지 | 웹 |

근거: `website/docs/reference/slash-commands.md`, `website/docs/reference/cli-commands.md`, `website/docs/user-guide/features/skills.md` — **강**

주의: `/skills`의 **search/browse/install은 CLI 전용**이다. 메시징 플랫폼에서는 쓰기-승인 게이트 리뷰 서브커맨드(`pending`, `approve`, `reject`, `diff`, `approval`)만 동작한다. — **강**

### B-2. 사용자가 직접 부를 수 있나

**된다. 둘 다 가능하다 (모델 자동 호출 + 사용자 직접 호출).**
- 설치된 모든 skill이 **동적 슬래시 명령 `/<skill-name>`**으로 노출된다(예: `/youtube-content`, `/github-pr-workflow`, `/excalidraw`). CLI와 메시징 게이트웨이 양쪽. — **강**
- 내장 명령과 이름이 겹치는 skill은 `/<name>`을 못 얻고 내장이 이긴다. 그 skill은 **`/skill <name>`**으로 로드하며, `/skills list`·`/help skills`·커맨드 팔레트에 `slash command /<name> unavailable — name taken by built-in; use /skill <name>`로 표시된다. — **강**
- `hermes -s <skill>`로 세션 시작 시 미리 로드. cron job도 skill 지정 가능. — **강**
- **Skill Bundles**: 여러 skill을 한 번에 로드하는 `/<bundle-name>` 별칭. `hermes bundles list|show|create|delete|reload`, 저장 위치 `~/.hermes/skill-bundles/<slug>.yaml`, 채팅에서 `/bundles`로 목록. — **강**
- 모델 자동 호출: 시스템 프롬프트의 skill 인덱스(name+description)로 모델이 고르고 `skill_view`로 본문을 읽는다. — **강**

### B-3. 설치·공유 방식

- **Skills Hub** (`hermes skills` / `/skills`). 지원 소스: `official`(Hermes 동봉 optional skills, 예 `official/security/1password`, `official/mcp/fastmcp`), `skills-sh`(skills.sh 디렉터리), `well-known`(사이트의 `/.well-known/skills/index.json`), `url`(SKILL.md 직접 URL), `github`(repo/path 및 커스텀 tap), `clawhub`, `lobehub`, `browse-sh`. — **강**
- 커스텀 소스 추가: `hermes skills tap add <owner>/<repo>`. 발행: `hermes skills publish skills/my-skill --to github --repo owner/repo`. 설정 내보내기/가져오기: `hermes skills snapshot export setup.json`. — **강**
- 보안: 설치 시 자체 스캐너가 정책을 집행하고(`dangerous` 판정은 `--force`로도 통과 못 함), 추가로 **NVIDIA SkillEvaluator Tier 1 + SkillSpector** 자문 스캔(권고용, `skills.tier1_advisory: false`로 끔). 격리/감사 상태는 `~/.hermes/skills/.hub/`(`lock.json`, `quarantine/`, `audit.log`). — **강**
- 프로젝트 skill은 레포 신뢰가 먼저 필요: `hermes skills trust` / `hermes skills untrust`, 신뢰 목록은 `skills.trusted_project_dirs`, 기능 자체를 끄려면 `skills.project_discovery: false`. 신뢰한 레포라도 `git pull` 이후 내용이 바뀌면 스캔해서 `dangerous` 판정은 격리(인덱스·`skills_list`·슬래시 명령에서 제외). — **강**
- 에이전트가 직접 만드는 skill: `skill_manage` 도구 + `/learn <what to learn from>` 슬래시 명령(CLI·게이트웨이·TUI·대시보드). 쓰기 게이트는 `skills.write_approval`, 리뷰는 `/skills pending|diff|approve|reject|approval on|off`. 배경 유지관리는 `/curator`(`status`, `run`, `pin`, `archive`) — 자동 삭제는 없고 최대 `~/.hermes/skills/.archive/`로 보관. — **강**
- 동봉 skill 업데이트/복구: `hermes skills reset <name> [--restore] [--yes]`, 동봉 시딩 거부/복귀 `hermes skills opt-out [--remove]` / `opt-in [--sync]`. — **강**

### B-4. 설치 경로 전체 목록 (우선순위 순)

근거: `website/docs/user-guide/features/skills.md` — **강**

| 우선순위 | 경로 | 비고 |
|---|---|---|
| 1 (최상) | `<project-root>/.hermes/skills/` | 프로젝트 로컬 (Hermes 고유 경로). project root = `.git`을 가진 최근접 조상 |
| 1 | `<project-root>/.agents/skills/` | 프로젝트 로컬 (**타 도구 공용 관례**) |
| 2 | `~/.hermes/skills/` | 사용자(프로필) 전역, "single source of truth". 동봉 skill도 여기로 시딩됨(`.bundled_manifest`) |
| 3 | `skills.create_dir` (설정값) | 에이전트가 새로 만든 skill의 목적지를 돌릴 때 |
| 4 (최하) | `skills.external_dirs` 목록 | 예: `~/.agents/skills`, `/home/shared/team-skills`, `${SKILLS_REPO}/skills`. `~`와 `${VAR}` 확장 지원, 없는 경로는 조용히 무시 |
| — | `<repo>/skills/`, `<repo>/optional-skills/` | 저장소 동봉분(설치 시 `~/.hermes/skills/`로 복사) |
| — | 플러그인 제공 skill | `ctx.register_skill(name, path)` → **`plugin:skill`** 네임스페이스. 다른 skill 이름과 절대 충돌하지 않음 |

- **`.claude/skills` 같은 다른 하니스 경로를 직접 읽지는 않는다.** 대신 `~/.agents/skills`(cross-tool 관례)를 `external_dirs`로 넣는 방식과, `hermes import-agent claude-code|codex|cursor|openclaw`로 **복사해 오는** 방식을 쓴다. Claude Code `skills/<name>/` → `~/.hermes/skills/claude-code-imports/<name>/`, Codex → `codex-imports/`, Cursor → `cursor-imports/`. 근거: `website/docs/user-guide/import-from-other-agents.md` 매핑 표 — **강**
- 같은 이름이 여러 디렉터리에 있으면 상위 우선순위가 모든 표면(인덱스, `skills_list`, `hermes skills list`, `skill_view`, 슬래시 명령, `-s` 프리로드, cron)에서 이긴다. 한 디렉터리 안에 다른 skill이 같은 이름이면 추측하지 않고 `Ambiguous skill name dup-demo: use one of a/one, b/two`로 실패. — **강**

### B-5. agentskills.io 스펙 준수와 Hermes 자체 확장 필드

**준수한다.** README·개요 문서가 "Compatible with the [agentskills.io](https://agentskills.io/specification) open standard"라고 명시. 구조는 `SKILL.md`(YAML frontmatter + 본문) + 선택적 `references/`, `templates/`, `scripts/`, `examples/`, `assets/`. 메타데이터 한도는 `name` ≤64자, `description` ≤1024자. — **강**

frontmatter 최상위 키 (표준 + Hermes가 읽는 것):

| 키 | 설명 |
|---|---|
| `name` / `description` | 필수 (표준) |
| `version`, `author`, `license` | 선택 |
| `platforms: [macos\|linux\|windows]` | OS 게이팅. 비호환 플랫폼에서는 시스템 프롬프트·`skills_list`·슬래시 명령에서 **자동으로 숨는다** |
| `prerequisites: {env_vars: [...], commands: [...]}` | 전제 조건 |
| `required_environment_variables: [{name: …, description: …}]` | 로드 시 CLI 보안 프롬프트로 물어서 `~/.hermes/.env`에 저장(대화에 주입되지 않음). 로드된 뒤에는 `execute_code`/`terminal` 샌드박스(Docker·Modal 포함)로 자동 전달 |
| `required_credential_files` | OAuth 토큰 파일·서비스 어카운트 JSON·인증서 등 **파일** 형태 자격증명 |
| `environments` | 관측됨(예: 번들 skill `sdlc-review`에 `environments: [kanban]`) |

**`metadata.hermes.*` — Hermes 고유 확장 블록** — 근거: `tools/skills_tool.py` 도크스트링, `CONTRIBUTING.md`, `website/docs/developer-guide/creating-skills.md`, 실제 번들 `SKILL.md` — **강**

| 키 | 의미 |
|---|---|
| `tags: [...]` | 태그 |
| `category: <name>` | 카테고리 |
| `related_skills: [...]` | 연관 skill |
| `requires_toolsets: [terminal]` | **그 toolset들이 사용 가능할 때만** skill을 보여준다 |
| `fallback_for_toolsets: [web]` | **그 toolset들이 없을 때만** 보여준다 (예: 유료 Firecrawl `web` toolset이 없을 때만 뜨는 DuckDuckGo 검색 skill) |
| `config: [{key, description, default, prompt}]` | `config.yaml`에 저장할 비민감 설정값(경로·선호 설정). 로드 시 셋업 프롬프트로 물어봄 |

필터링은 `agent/prompt_builder.py::build_skills_system_prompt()`의 `_skill_should_show()`에서 일어난다. 출력 전달 제어용 본문 마커 `[[as_document]]`도 있다. — **강**

---

## C. 커스텀 슬래시 명령 · 플러그인 (Hermes)

### C-1. 사용자가 파일로 명령을 정의하는 방법

**마크다운 파일로 슬래시 명령을 정의하는 체계는 없다.** 사용자가 쓸 수 있는 것은 세 가지다 — **강**

1. **Quick Commands** — `~/.hermes/config.yaml`의 `quick_commands:` 블록. 짧은 슬래시 명령을 **쉘 명령** 또는 **다른 슬래시 명령**에 매핑:
   ```yaml
   quick_commands:
     status:
       type: exec
       command: systemctl status hermes-agent
     deploy:
       type: exec
       command: scripts/deploy.sh
     inbox:
       type: alias
       target: /gmail unread
   ```
   그 뒤 CLI/메시징에서 `/status`, `/deploy`, `/inbox`. 디스패치 시점에 해석되므로 일부 내장 자동완성/도움말 표에는 안 나올 수 있다. **"문자열 프롬프트 숏컷"은 지원하지 않는다** — 긴 재사용 프롬프트는 skill로 만들고, 아니면 `type: alias`로 기존 슬래시 명령을 가리켜라(문서가 명시).
2. **Skills** = `/<skill-name>` (B-2 참조). 인자는 슬래시 뒤 자유 텍스트로 전달되고, 명령 본문은 사용자 메시지로 합쳐져 모델에게 간다.
3. **Skill Bundles** = `/<bundle-name>` (`~/.hermes/skill-bundles/<slug>.yaml`).

인자 전달 문법: 명령은 접두 매칭을 지원한다(`/h`→`/help`, `/mod`→`/model`). 애매하면 레지스트리 순서상 첫 매치가 이기고, 정식 이름·등록 별칭이 접두 매칭보다 우선. `$ARGUMENTS` 같은 템플릿 치환 문법은 **없다**. — **강**

> Claude Code에서 가져올 때도 **`commands/*.md`는 건너뛰고 "skill로 변환하라"는 노트만 남긴다**(공식 매핑 표에 명시). 즉 Hermes의 설계 선택은 "커스텀 명령 = skill". — **강**

### C-2. 플러그인 체계

**형식**: Python 플러그인. 매니페스트 `plugin.yaml` + `register(ctx)` 함수. 네이티브가 아닌 "portable agent plugins (v1 packages)"는 `plugin.json`을 쓴다. — **강**

**탐색 경로** — 근거: `website/docs/user-guide/features/plugins.md` — **강**

| 소스 | 경로 |
|---|---|
| Bundled | `<repo>/plugins/` |
| User | `~/.hermes/plugins/` |
| Project | `./.hermes/plugins/` (**세션을 돌리는 게이트웨이는 로드하지 않음**) |
| pip | `hermes_agent.plugins` entry_points |
| Nix | `services.hermes-agent.extraPlugins` / `extraPythonPackages` |

나중 소스가 먼저 소스를 이름 충돌 시 덮어쓴다(사용자 플러그인이 동봉분을 대체). 하위 카테고리 디렉터리가 전용 디스커버리로 라우팅된다: `plugins/platforms/<name>/`, `plugins/image_gen/<name>/`, `plugins/delegation/<name>/`, `plugins/memory/<name>/`, `plugins/context_engine/<name>/`, `plugins/model-providers/<name>/`.

**기여할 수 있는 것** (`ctx.*` API) — **강**

| 기여 | API |
|---|---|
| 도구 | `ctx.register_tool(name=, toolset=, schema=, handler=)` |
| 훅 | `ctx.register_hook("post_tool_call", cb)` — `pre_tool_call`/`post_tool_call`/`pre_llm_call`/`post_llm_call`/`on_session_start`/`on_session_end` 등 |
| **슬래시 명령** | `ctx.register_command(name, handler, description)` → CLI·게이트웨이 세션에 `/name` 추가 |
| CLI 서브커맨드 | `ctx.register_cli_command(...)` → `hermes <plugin> <subcommand>` |
| **skill 동봉** | `ctx.register_skill(name, path)` → `plugin:skill` 네임스페이스 |
| 메시지 주입/상태 메시지/카드 | `ctx.inject_message`, `ctx.post_message(...).edit(...)`, `ctx.post_card` |
| 게이트웨이 플랫폼(채널) | `ctx.register_platform(...)` |
| 메모리 제공자 | `plugins/memory/<name>/__init__.py`에서 `MemoryProvider` 서브클래싱 (단일 활성, **전용 로더**) |
| 컨텍스트 압축 엔진 | `ctx.register_context_engine(...)` (단일 활성) |
| 모델 제공자 | `plugins/model-providers/<name>/`에서 `register_provider(ProviderProfile(...))` |
| 이미지/비디오 생성, 위임 전략, 터미널 환경(클라우드 샌드박스), computer-use 드라이버, TTS/STT 백엔드, 승인 전송 | 각각 `ctx.register_*_provider` / `ctx.register_approval_transport` |
| **MCP 서버 호출** | `ctx.call_mcp(server, tool, arguments, timeout=30)` — **capability 게이트, 기본 off, 서버별 allowlist** |
| 호스트 소유 LLM 호출 | `ctx.llm.complete(...)` / `complete_structured(...)` |
| 환경변수 게이트 | `plugin.yaml`의 `requires_env: [API_KEY]` → 설치 시 프롬프트 |

**MCP 서버 자체는 플러그인이 아니라 설정 기반**이다(문서 표의 "External tools via MCP → Config-driven: `mcp_servers.<name>`"). 반대로 플러그인은 `ctx.call_mcp`로 MCP 서버를 **호출**할 수 있다(기본 off + 서버별 allowlist). 또 portable plugin package는 자기 MCP 서버의 `tool_costs`/`spend_limit`/`cost_unit`을 선언할 수 있다. — **강**

**모든 것이 Python 플러그인은 아니다** (문서가 명시) — **강**
- TTS/STT: `tts.providers.<name>` / `stt.providers.<name>`에 `type: command`로 **쉘 명령 선언**
- Shell hooks: `config.yaml`의 `hooks:` 블록
- Gateway event hooks: `~/.hermes/hooks/<name>/`에 **`HOOK.yaml` + `handler.py`** 드롭인 (`gateway:startup`, `session:start`, `agent:end`, `command:*`)
- 추가 skill 소스: `hermes skills tap add <repo>`

**배포·설치** — `hermes plugins` — **강**

| 명령 | 하는 일 |
|---|---|
| `hermes plugins` (인수 없음) | 복합 대화형 화면: **General Plugins** 체크박스 다중선택 + **Provider Plugins**(Memory Provider / Context Engine) 라디오 단일선택 |
| `install <identifier> [--force] [--ref SHA] [--allow-removed]` | 카탈로그 엔트리명 / Git URL / `owner/repo`. 카탈로그 이름은 리뷰된 40-hex 커밋 SHA로 고정되고 선언 capability를 보여준다. 원시 URL은 "custom (unreviewed)"로 표시 |
| `search [term] [--json]` | 사내 큐레이션 카탈로그(`plugin-catalog/`) 검색, 6시간 캐시, 오프라인 시 in-tree 사본 폴백. "Cataloged ≠ audited" |
| `update [name] [--yes]` | 이름 없이 쓰면 업데이트 가능 목록 + `Update all N? [Y/n]` |
| `remove`/`rm`/`uninstall`, `enable`, `disable` | — |
| `config <name>` (`configure`, `settings`) | 플러그인이 선언한 설정 대화형 편집기. `config_schema` 키는 `plugins.entries.<id>.settings`에, `requires_env` 변수는 프로필 `.env`에. 비밀값은 마스킹 입력, `config.yaml`에 기록되지 않음 |
| `list`/`ls` | 설치된 플러그인 + enabled/disabled |
| `idle-tasks [name] [--pause T\|--resume T]` | 플러그인이 등록한 유휴 작업 |
| `doctor [path-or-id] [--ci]` | 실제 매니페스트 파서·로더·등록 경로로 검증 |
| `pack install/export/show` | **plugin pack** (`hermes-pack.yaml`) — 각 플러그인을 정확한 40자 커밋 SHA로 고정한 선언적 세트. 필수 리뷰 화면(플러그인·소스·핀·선언 capability 전부) → 팩 내용 1회 확인 → 개별 핀 설치. capability 동의는 플러그인별로 따로 받으며 팩이 일괄 부여하지 않음. 대화형 전용(`--yes` 없음) |

- 슬래시 명령: `/plugins [update|auto-update [on|off]]`.
- 비활성 목록은 `config.yaml`의 `plugins.disabled`. 제공자 선택은 `memory.provider`, `context.engine`.
- 격리 실행: `plugins.isolation`으로 플러그인을 프로세스 밖에서 돌릴 수 있다.
- 정책(서명·날짜 포함, `AGENTS.md`): *"플러그인은 코어 파일(`run_agent.py`, `cli.py`, `gateway/run.py`, `hermes_cli/main.py` 등)을 수정해서는 안 된다. 프레임워크가 노출하지 않는 기능이 필요하면 범용 플러그인 표면(새 훅, 새 ctx 메서드)을 확장하고, 플러그인 전용 로직을 코어에 하드코딩하지 마라."* — **강**
- 플러그인이 등록한 `/command` 핸들러는 **세션을 소유한 게이트웨이 프로세스에서** 실행된다(클래식 `hermes chat` CLI에서 입력한 명령도 포함). 그래서 `print()` 대신 텍스트를 반환해야 하고, `os.getcwd()` 대신 `agent.runtime_cwd.resolve_agent_cwd()`를 써야 한다. — **강**

### C-3. 커스텀 명령과 skill은 합쳐졌나?

**실질적으로 합쳐져 있다.** 설치된 모든 skill이 자동으로 `/<skill-name>`이 되고, Claude Code의 `commands/*.md`를 가져올 때도 "skill로 변환하라"고 안내한다. 파일 기반 커스텀 명령 체계가 따로 없고, 남은 별도 축은 (a) 쉘/별칭용 `quick_commands`, (b) Python 플러그인의 `ctx.register_command()`, (c) skill 묶음용 `bundles` 세 가지다. 다만 **이름 공간은 공유**한다: 내장 명령 이름과 겹치는 skill은 `/<name>`을 못 받고 `/skill <name>`으로 밀린다. — **강**

---

# 2. OpenClaw (v2026.11.13)

전제: OpenClaw는 **Gateway 1개(데몬) + 클라이언트들**(CLI `openclaw`, 브라우저 Control UI, macOS 앱, iOS/Android 노드, 메시징 채널) 구조다. 설정은 Gateway가 소유하고 모든 클라이언트가 그걸 본다. 설정 파일은 **`~/.openclaw/openclaw.json`** (**JSON5** — 주석·trailing comma 허용), 없으면 기본값. 경로 재지정은 `OPENCLAW_CONFIG_PATH`. 근거: `docs/gateway/configuration.md` — **강**

## A. MCP

### A-1. 서버 추가·목록·상태 확인

**CLI: `openclaw mcp <subcommand>`** — 근거: [`docs/cli/mcp/registry.md`](https://github.com/openclaw/openclaw/blob/v2026.11.13/docs/cli/mcp/registry.md), `docs/cli/mcp.md` — **강**

```
openclaw mcp list [--json]
openclaw mcp show [name] [--json]
openclaw mcp status [--verbose] [--json]
openclaw mcp doctor [name] [--probe] [--json]
openclaw mcp probe [name] [--json]
openclaw mcp add <name> [flags]
openclaw mcp set <name> <json>
openclaw mcp configure <name> [flags]
openclaw mcp tools <name> [--include csv] [--exclude csv] [--clear]
openclaw mcp login <name> [--code code]
openclaw mcp logout <name>
openclaw mcp reload
openclaw mcp unset <name>
openclaw mcp serve            # 반대 방향: OpenClaw 자신을 MCP 서버로 노출
```

`add` 플래그: stdio는 `--command`, `--arg`(반복), `--env`, `--cwd`; HTTP는 `--url`, `--transport`, `--header`, `--auth oauth`, TLS(`--client-cert`, `--client-key`), 타임아웃(`--timeout`, `--connect-timeout`), 도구 선택(`--include`, `--exclude`), Codex 승인 모드(`--approval auto|prompt|approve`), 프로브 생략(`--no-probe`). `--env`/`--header`에서 `__proto__`, `constructor`, `prototype` 키는 거부. — **강**

각 명령이 **네트워크를 쓰는지**가 사용자에게 중요하게 구분돼 있다 — **강**
- 연결하지 않음: `status`, `list`, `show`, `doctor`(`--probe` 없이), `set`, `configure`, `tools`, `logout`, `reload`, `unset`
- 연결함: `probe`, `doctor --probe`, `add`의 기본 프로브, `configure --probe`, `login`
- **프로브류는 오프라인 전용**이다: Gateway가 돌고 있으면 `add`는 `--no-probe` 없이는 거부한다. 프로브하려면 Gateway를 멈춰야 한다. `openclaw mcp login`도 오프라인 전용이라 문서가 `openclaw gateway stop` → `openclaw mcp login <name>` → 재시작을 안내한다.
- `list --json`과 `show`는 민감 헤더·env 값·자격증명성 stdio 인자를 **`__OPENCLAW_REDACTED__`**로 가린다. 가려진 상태로 `set`에 되돌려 넣어도 기존 자격증명이 보존된다.

**슬래시 명령 `/mcp`** — **owner 전용, 기본 비활성**. `commands.mcp: true`로 켠다(기본값 `false`). — **강**
```
/mcp show
/mcp show context7
/mcp set context7={"command":"uvx","args":["context7-mcp"]}
/mcp unset context7
```
`/mcp show`는 자격증명성 필드·플래그 값·비밀 모양 인자를 가린다. 그룹 채팅에서 실행하면 설정이 **owner에게 비공개로 라우팅**되고, 그룹에는 confirmed/pending/suppressed를 구분한 알림만 남는다. 비공개 경로가 없으면 DM에서 다시 시도하라고 답한다. — **강**

**Control UI 화면** — **강**
- **Settings → MCP** (`/settings/mcp`, 별칭 `/mcp`): **Configured servers** 목록 + **Add server**(이름 + transport 선택: **Streamable HTTP / SSE / Stdio** → HTTP는 URL, stdio는 command + args) → Add server. 서버 행에서 enable/disable/remove. 그 밖의 것(헤더, env, OAuth 메타, TLS, 타임아웃, 병렬 호출 힌트, 도구 필터)은 같은 페이지의 **스코프 설정 편집기**로. 인벤토리·활성 상태·OAuth/필터 요약·명령 힌트를 보여준다.
- **활성화된 HTTP OAuth 서버의 **Sign in** 버튼** (관리자). 브라우저에서 승인 후 Settings로 복귀. 새 탭이 막히면 다이얼로그의 로그인 링크 사용.
- **컴포저에서 추가**: 채팅에서 **+ → Plugins → Add MCP server…** (관리자 권한 필요). Settings와 같은 필드. 범위는 **This session**(세션 한정) 또는 **Everywhere**(전역) — 어느 쪽이든 전역 서버 정의를 저장하고, 세션 정책은 그 위의 per-session 레이어다.
- **+ → Plugins → Tool access**: 그 세션에 대해 개별 도구를 확인/거부. 세션의 실제 런타임 소유자를 따라간다(내장 OpenClaw 세션은 in-process MCP 카탈로그, 네이티브 하니스는 자기 thread-owned 카탈로그). 세션 단위 서버·도구 거부는 다음 턴 시작 전에 적용된다.
- 플러그인이 선언한 서버는 **플러그인 페이지의 Accounts → Sign in / Sign out**에서 다룬다(`mcp.servers`의 서버와 경로가 다름). 플러그인을 제거하면 그 서버들의 저장된 로그인도 지워진다.

**진단 표면**: `openclaw mcp status --verbose`(연결 없이 해석된 transport/auth/타임아웃/필터/병렬 힌트, 저장된 OAuth 토큰이 추가 인증을 요구하는 경우도 표시), `openclaw mcp doctor`(정적 점검: stdio command 누락, 잘못된 cwd, TLS 파일 누락, 비활성 서버, **헤더/env에 리터럴 비밀값**, 불완전한 OAuth), `openclaw mcp probe`(도구 수, resources/prompts 지원, list-change 지원, 진단). 유효 도구 인벤토리에는 서버별 unavailable 알림 1개가 남고 다음 재시도 시각과 reachability 점검 안내가 붙는다. — **강**

### A-2. 설정 파일 (경로·범위·형식·전송별 키)

- 경로/형식: **`~/.openclaw/openclaw.json`** (JSON5), 블록 `mcp.servers.<name>`. — **강**
- **범위: 호스트(Gateway) 전역 하나.** 프로젝트별 `mcp.servers`는 없다. 다만 **에이전트 단위 스코핑**과 **세션 단위 정책**이 있다: `mcp.servers.<name>.codex.agents`로 특정 에이전트 id에만 투영, 컴포저의 This session/Everywhere 범위, `tools.allow`/`tools.deny`의 9단 정책 파이프라인, `agents.list[].tools`, `channels.*.groups.*.tools`. 또 번들(플러그인)이 자기 MCP 설정을 기여할 수 있고 **프로젝트 로컬 embedded agent 설정이 번들 기본값 뒤에 적용**된다. — **강**
- 비밀값은 설정 리터럴에 넣지 말라고 문서가 명시. 헤더 값은 `${ENV_VAR}` 보간 지원. 네이티브 MCP OAuth 세션은 소유자 전용 SQLite `<state-dir>/state/openclaw.sqlite`의 `mcp_oauth_stores`에 저장(액세스·리프레시 토큰, DCR 시크릿, 디스커버리 메타, 임시 PKCE verifier). 은퇴한 `<state-dir>/mcp-oauth/*.json` 저장소는 `openclaw doctor --fix`만 승격 처리한다. — **강**

**전송별 키 이름** — 근거: [`docs/cli/mcp/transports.md`](https://github.com/openclaw/openclaw/blob/v2026.11.13/docs/cli/mcp/transports.md), `docs/gateway/config-extensions.md` — **강**

| 전송 | 키 |
|---|---|
| **stdio** | `command`(필수), `args`, `env`, `cwd` / `workingDirectory` |
| **Streamable HTTP** | `url`(필수) + **`transport: "streamable-http"`** |
| **레거시 SSE** | `url` + **`transport: "sse"`** |
| HTTP 공통 | `headers`, `auth: "oauth"`, `oauth`(`identity`, `scope`, `redirect`, `clientMetadataUrl`, `authProfileId`), `sslVerify`, `clientCert`, `clientKey` |
| 공통 | `enabled`, `requestTimeoutMs`(기본 60s; 미설정 시 세션 시작 도구 목록은 10s), `connectionTimeoutMs`, `supportsParallelToolCalls`, `toolFilter.include`/`exclude`, `codex.{agents, defaultToolsApprovalMode}` |
| 전역 | `mcp.sessionIdleTtlMs`, `mcp.apps.{enabled, sandboxOrigin, sandboxPort}` |

- `type: "http"`는 **CLI-native 별칭**이고, `openclaw mcp set`과 `openclaw doctor --fix`가 현재 포맷 `transport`로 정규화한다. — **강**
- **활성화된 서버는 command(stdio)와 url(HTTP) 중 정확히 하나만** 가져야 한다. 둘 다 있는 정의는 설정 검증이 거부하고, 신규/수정 쓰기도 거부한다(기존 혼합 정의는 경고와 함께 종전 런타임 동작 유지). 서버 이름 `__proto__`는 예약어. — **강**
- 예 (`docs/gateway/config-extensions.md`):
```json5
{ mcp: { servers: {
  docs:   { command: "uvx", args: ["mcp-server-fetch"] },
  remote: { url: "https://example.com/mcp",
            transport: "streamable-http",
            requestTimeoutMs: 20000, connectionTimeoutMs: 5000,
            supportsParallelToolCalls: true,
            headers: { Authorization: "Bearer ${MCP_REMOTE_TOKEN}" },
            auth: "oauth",
            oauth: { identity: "per-requester", scope: "docs.read" },
            sslVerify: true, clientCert: "…", clientKey: "…",
            toolFilter: { include: ["search_*"], exclude: ["admin_*"] },
            codex: { agents: ["main"], defaultToolsApprovalMode: "approve" } },
} } }
```

**도구 이름 규칙**: **`<server>__<tool>`** (이중 밑줄). 예: `"vigil-harbor"` 서버의 `memory_search` → `vigil-harbor__memory_search`. `A-Za-z0-9_-` 밖 문자는 `-`로, 숫자로 시작하는 조각엔 글자 접두사, 서버 접두사 30자·전체 64자 상한, 충돌은 숫자 접미사(`-2`)로 구분, 노출 순서는 safe name 정렬(프롬프트 캐시 안정화용). — **강**

**stdio env 안전 필터** (사용자가 당황할 수 있는 지점): 인터프리터 시작 훅(`NODE_OPTIONS`, `PYTHONSTARTUP`, `PERL5OPT`, `RUBYOPT`, `BASHOPTS`, `KSH_ENV`), 로더 하이재킹(`DYLD_*`, `LD_*`, `BASH_FUNC_*`) 등은 서버 `env` 블록에 적어도 **조용히 제거되고 경고만 로그**된다. 반대로 흔한 MCP 자격증명 env는 명시 allowlist로 통과(`GITHUB_TOKEN`, `GH_TOKEN`, `GITLAB_TOKEN`, `NPM_TOKEN`, `NODE_AUTH_TOKEN`, `DATABASE_URL`, `MONGODB_URI`, `REDIS_URL`, `AMQP_URL`, `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY`/`AWS_SESSION_TOKEN`, `AZURE_CLIENT_ID`/`AZURE_CLIENT_SECRET`, `HTTP_PROXY`, 커스텀 `*_API_KEY` 등). 막힌 변수가 꼭 필요하면 Gateway 호스트 프로세스에 설정하라고 안내. — **강**

### A-3. 인증

- **OAuth 지원**: `auth: "oauth"` + 필요 시 `oauth` 메타데이터. `auth: "oauth"`가 켜져 있는 동안 **정적 `Authorization` 헤더는 무시**된다. 기본적으로 자격증명은 **공유(operator-managed)**. — **강**
- **로그인 명령**: `openclaw mcp login <name>`, 콜백 불가 환경용 폴백 `openclaw mcp login <name> --code <code>`. 로그아웃 `openclaw mcp logout <name>`(서버 정의는 남김). **오프라인 전용**이라 Gateway를 먼저 멈춰야 한다. — **강**
- **브라우저 사인인**(Settings → MCP의 **Sign in**)은 Gateway 자신의 HTTPS 주소(운영자 관리 리버스 프록시나 Tailscale Serve 경로 포함), 로컬 루프백 주소, 또는 공개된 Tailscale 주소에서만 가능하다. **별도 호스팅된 UI는 Gateway의 콜백을 받을 수 없다.** "Authentication saved"는 사인인을 시작한 Gateway에 자격증명이 저장됐다는 뜻일 뿐, 서버가 도달 가능하거나 도구가 동작한다는 증명은 아니다. — **강**
- **per-requester OAuth**: `oauth.identity: "per-requester"`로 인증된 발신자마다 별도 계정 연결. HTTP URL 필수, `oauth.authProfileId`와 함께 쓸 수 없고, `gateway.publicOrigin`(외부 도달 가능 HTTPS origin; 루프백 호스트에서만 HTTP 허용)이 필요. 제공자는 `<gateway.publicOrigin>/oauth/mcp/callback`으로 리다이렉트. — **강**
- `oauth.authProfileId`로 기존 OpenClaw refresh 가능 auth profile을 재사용할 수 있다. `insufficient_scope` 거부 시 요청 scope를 유지하고 재로그인을 안내한다(새 자격증명 저장 전까지 기존 토큰 유지). — **강**
- **Bearer/헤더 방식**: `headers: { Authorization: "Bearer ${MCP_TOKEN}" }`. `openclaw mcp doctor`는 헤더·env에 **리터럴 값**이 보이면 경고한다(`${MCP_TOKEN}`이나 `Bearer ${MCP_TOKEN}`은 변수가 설정돼 있으면 경고 없음; `${MCP_TOKEN:-literal-token}` 같은 비어있지 않은 리터럴 폴백·이스케이프 플레이스홀더·참조 주변 리터럴 텍스트는 여전히 경고. `Bearer`/`Basic` 스킴 접두사는 허용). URL userinfo와 헤더 값은 로그·상태 출력에서 가려진다. — **강**
- mTLS: `clientCert` / `clientKey`, `sslVerify`(사설 HTTPS 엔드포인트에만 false). — **강**
- 네이티브 OAuth 인증 실패는 **타이머가 아니라 자격증명 변경을 기다린다**: Gateway가 세션을 넘어 실패를 기억하고 1회만 로그하며, 그 서버의 도구를 숨기되 카탈로그 진단에는 사인인 안내를 남긴다. 사인인/자격증명 변경/서버 설정 변경/명시적 MCP reload가 재탐색을 허용한다. 다른 사용자의 자격증명 변경으로는 해제되지 않는다. — **강**

### A-4. 도구 승인

OpenClaw는 **세션 permission posture 기반 + 서버별 override** 구조다 — 근거: `docs/tools/mcp.md`, `docs/cli/mcp/registry.md` — **강**

- posture 기반 기본값(Codex 하니스 기준): 기본 full-permission posture는 **묻지 않는다**(MCP safety annotation 없는 도구까지). `workspace`는 자동 리뷰 가능, `guarded`/`read-only`는 애노테이션 없는 도구에 대해 **운영자에게 물을 수 있다**.
- 서버별 override 설정 키: **`mcp.servers.<name>.codex.defaultToolsApprovalMode`** — 값 **`auto` | `prompt` | `approve`**. CLI는 `openclaw mcp configure <server> --approval approve|prompt|auto` (또는 `add … --approval …`). `approve`=호출별 승인 우회, `prompt`=매 호출 질문, `auto`=도구의 safety annotation을 따름. 명시 모드가 posture 기반 기본값을 이긴다.
- **Allow Always**: 지속 저장이 제공될 때 **에이전트별 server/tool grant**를 저장한다(인자가 바뀌어도 유효). Gateway 호스팅 Codex 런에서 승인이 라이브 Gateway 소유 도구 호출 하나와 명확히 매칭될 때만. Codex apps, 네이티브 플러그인 서버, computer-use 서버는 제외. 재시작을 넘어 살아남고 다음 thread 구성/훅 등록(새 세션·재시작)에서 적용된다. 저장된 grant는 `auto`이거나 서버 모드 미지정일 때만 적용되고, 명시 `prompt`는 계속 묻는다.
- grant 조회·취소: `openclaw approvals get --gateway` / `openclaw approvals set --gateway --file <file>`로 `agents.<agentId>.mcpTools` 편집. Control UI의 **MCP tool grants** 화면도 있다.
- `mcp probe` / `mcp doctor --probe`는 서버가 `auto`인데 어느 도구에도 safety annotation이 없으면 경고한다.
- 거부 시 Codex는 모델에게 "user rejected MCP tool call" 일반 문구만 전달하고, 복구 안내는 운영자 카드에만 표시한다.
- **Slack 네이티브 버튼**으로 승인 전달 가능(`docs/channels/slack/rich-messages.md`).
- **노출 자체를 막는 축**: `toolFilter.include`/`exclude`(원시 MCP 도구명, `openclaw mcp probe`가 보여주는 비중복 unsuffixed 이름, 간단한 `*` 글롭), `tools.deny: ["bundle-mcp"]`(서버군 전체 비활성), `tools.deny: ["docs__*"]`(서버 단위 거부 — **연결 전에** 제외됨), `enabled: false`, 그리고 tool profile(`minimal`은 MCP 도구를 숨김; `coding`/`messaging`은 노출).
- MCP Apps 쪽은 별도 승인 UI: **Allow once / Allow while this App is open / Deny**. "Allow while this App is open" grant는 view의 **10분 in-memory 리스**에만 살고, 설정이나 영구 allowlist를 바꾸지 않으며 모델 주도 호출을 승인하지 않는다. — **강**

### A-5. MCP resources — `@`멘션 UI 있나?

**표준적인 `@`멘션 resource 붙이기 UI는 없다.** 대신 두 가지가 있다 — **강**

1. **유틸리티 도구**: resources나 prompts를 advertise하는 서버는 **`resources_list`, `resources_read`, `prompts_list`, `prompts_get`** 이름의 생성 유틸리티 도구를 함께 노출하고, 이들도 같은 `toolFilter.include`/`exclude`를 받는다.
2. **Composer resources** (MCP Apps / OpenAI MCP Plugin Extensions 경로): `mcp.apps.enabled: true`로 Apps 호스트 브리지를 켜면 Control UI가 플러그인 확장을 인식하고, **"플러그인의 파일과 그 밖의 resource를 검색해서 선택한 참조를 대화에 첨부"**할 수 있다. 문서가 "이것은 사람 멘션과는 별개"라고 명시. 같은 확장으로 **Model context**(현재 app 선택에서 텍스트·이미지·resource 첨부, 컴포저 칩으로 표시되고 다음 턴에 소비되며 소비 후 칩이 사라짐)도 가능하다. 근거: [`docs/cli/mcp/apps.md`](https://github.com/openclaw/openclaw/blob/v2026.11.13/docs/cli/mcp/apps.md) — **강**

OpenClaw 컴포저의 `$` 자동완성은 **skill 참조**용이고 MCP resource와 무관하다(B 참조). — **강**

### A-6. MCP prompts — 슬래시 명령으로 노출되나?

**안 된다.** prompts는 `prompts_list` / `prompts_get` 유틸리티 **도구**로 노출된다. 가져온 prompt는 **description과 role 라벨이 붙은 메시지들**로 에이전트에게 제시되며, 비전 가능한 모델에는 네이티브 이미지 블록까지 포함된다. Code Mode는 원본 prompt JSON 모양을 유지한다. 슬래시 명령 매핑은 없다. 근거: `docs/cli/mcp/registry.md`, `docs/gateway/config-extensions.md` — 도구 노출 **강**, 슬래시 미노출 **중**(부재 확인)

또, 서버가 초기화 중에 **usage instructions**를 발행하면 내장 에이전트가 도구 목록과 함께 그것을 받는다. 직접 도구는 시스템 프롬프트에 포함, Tool Search / Code Mode 뒤로 미뤄진 도구는 discovery로 제공한다. discovery에 `instructionsHint`가 보이면 `tool_describe`나 Code Mode 핸들의 `describe()`로 서버 가이던스를 로드하라고 안내한다. 임베드 프롬프트 비용 제한으로 **서버당 앞 2,000자**만 유지하고 잘릴 때 truncation 마커를 붙인다. — **강**

---

## B. Skills (OpenClaw)

### B-1. 목록 보기

| 방법 | 표면 |
|---|---|
| `openclaw skills` (서브커맨드 없이), `openclaw skills list [--eligible] [--json] [--verbose] [--agent <id>]` | CLI. 선택한 Gateway의 **권위 있는 skill 인벤토리**를 요청 |
| `openclaw skills info <name> [--json] [--agent <id>]` | 개별 skill 상세 |
| `openclaw skills check [--agent <id>] [--json]` | **누락된 binary/env/config 디버깅** — inventory / readiness / visibility를 구분해 보여준다 |
| `openclaw skills workshop list` / `changes --limit 20` / `show <name>` | 에이전트가 스스로 만든 skill |
| `/commands` | 모든 슬래시 명령(= skill 명령 포함) 목록 |
| `/tools [compact\|verbose]` | **지금 에이전트가 쓸 수 있는 런타임 도구** 목록 |
| Control UI / macOS **Dashboard → Skills** | 모든 skill + eligibility + 누락 요구사항(번들 skill의 allowlist 차단 포함). 데이터 출처는 Gateway의 `skills.status` |
| 컴포저 `$` | 현재 에이전트가 쓸 수 있는 skill 검색 |

근거: [`docs/cli/skills.md`](https://github.com/openclaw/openclaw/blob/v2026.11.13/docs/cli/skills.md), `docs/tools/slash-commands.md`, `docs/platforms/mac/skills.md` — **강**

읽기 전용 탐색(`skills`, `skills list`, `skills check`, `skills info`)은 **무관한 설정이 깨져 있어도 동작**한다(고치는 동안 들여다볼 수 있게). 설치 같은 변경은 유효한 설정을 요구한다. 원격 Gateway나 명시적 `OPENCLAW_GATEWAY_URL`은 절대 클라이언트 로컬 skill로 폴백하지 않는다. — **강**

채팅 안에 `/skills` **목록 명령은 없다**(내장 명령 목록을 소스에서 뽑아 확인: `/skill`만 있음). — **중**

### B-2. 사용자가 직접 부를 수 있나

**된다. 그리고 "사용자 호출"과 "모델 자동 호출"이 frontmatter로 분리돼 있다** — 근거: `docs/tools/skills.md` — **강**

- `/skill <name> [input]` — 범용 진입점, 항상 동작.
- skill은 선언된 이름으로 **직접 명령으로 등록**될 수 있다(`/release_notes …`). 네이티브 등록은 `commands.nativeSkills`(기본 `"auto"`)와 `channels.<provider>.commands.nativeSkills`로 제어. 이름은 `a-z0-9_`(최대 32자)로 정규화되고 충돌은 숫자 접미사. 예: 내장 예약어 `/dashboard`가 있으므로 `dashboard`라는 사용자 skill은 `/dashboard_2`로 노출되고 `$dashboard`나 `/skill dashboard`로 직접 선택할 수 있다.
- **`$` 프롬프트 참조**: Control UI 컴포저에서 `$`를 치면 skill 검색이 뜨고, 선택하면 메시지의 나머지를 건드리지 않고 안정적인 명령 이름(`$release_notes`)을 끼워 넣는다. 한 메시지에 **최대 8개**까지 참조 가능하고, 초과하거나 allowlist로 숨겨진 참조는 무시하지 않고 **눈에 보이는 에러**를 낸다. `$HOME`·`$PATH`·`$EDITOR` 같은 대문자 쉘 변수는 평문으로 남고, 소문자 `$home`·`$path`·`$editor`가 skill 참조다. 리터럴로 두려면 `\$name`.
- frontmatter 플래그:
  - **`user-invocable`** (기본 `true`) — true면 사용자 호출 슬래시 명령으로 노출.
  - **`disable-model-invocation`** (기본 `false`) — true면 skill 지시문을 **모델의 통상 프롬프트에서 빼서** 모델이 스스로 고를 수 없게 한다. `user-invocable`이 true면 슬래시 명령으로는 계속 쓸 수 있고 `$` 피커와 인라인 제안에도 나타난다.
  - **`command-dispatch: tool`** + `command-tool: <tool name>` + `command-arg-mode: raw` — 슬래시 명령이 **모델을 우회해 도구로 직접 디스패치**된다(고정 규칙). 도구는 `{ command: "<raw args>", commandName: "<slash command>", skillName: "<skill name>" }`를 받는다. 기본값은 "모델에게 통상 요청으로 라우팅".

### B-3. 설치·공유 방식

**ClawHub** (https://clawhub.ai)이 공식 공개 skill 레지스트리다 — 근거: `docs/tools/skills.md`, `docs/cli/skills.md` — **강**

| 동작 | 명령 |
|---|---|
| 워크스페이스에 설치 | `openclaw skills install @owner/<slug>` (`--version <v>` 가능) |
| 외부 skills.sh 참조 설치 | `openclaw skills install skills-sh:<owner>/<repo>/<slug>` — ClawHub이 외부 목록을 **정확한 동기화 GitHub 커밋**으로 해석. OpenClaw가 skills.sh에서 직접 다운로드하지는 않음. 이 엔트리는 **Not scanned by ClawHub**로 표시되고 그 trust 상태가 업데이트·검증을 넘어 유지됨 |
| Git 저장소에서 | `openclaw skills install git:owner/repo[@ref]` (관리되지 않는 설치, `update`가 추적하지 않음 → 갱신은 재설치) |
| 로컬 디렉터리 | `openclaw skills install ./path/to/skill --as my-tool` |
| 모든 로컬 에이전트용 | `--global` → 공유 `~/.openclaw/skills` |
| 업데이트 | `openclaw skills update [@owner/<slug>] [--all] [--global] [--agent <id>]` (ClawHub 설치만 추적) |
| 검증 | `openclaw skills verify @owner/<slug> [--json] [--card] [--version] [--tag] [--global]` — ClawHub의 `clawhub.skill.verify.v1` trust envelope을 요청. `--card`는 생성된 **Skill Card** 출력. 검증 실패면 non-zero 종료 |
| 발행·동기화 | 별도 `clawhub` CLI (`clawhub sync --all`, `clawhub skill rescan @owner/<slug>`) |

- 추적 메타데이터: 워크스페이스의 `.clawhub/lock.json`, 각 설치된 skill의 `.clawhub/origin.json`. 2026-07 이전 `.clawdhub` 디렉터리는 더 이상 읽지 않는다. — **강**
- ClawHub skill 페이지는 설치 전에 **보안 스캔 상태**를 노출한다(VirusTotal, ClawScan, 정적 분석 상세 페이지). 운영자 소유 `security.installPolicy`(`enabled`, `targets`, `exec`)가 installer 메타데이터보다 먼저 돌고, `block`과 정책 실패는 설치를 멈춘다. `warn` 결과도 gateway 백드 요청은 멈춘다. — **강**
- **비공개 zip 아카이브 설치**: Gateway 클라이언트가 `skills.upload.begin/chunk/commit`으로 스테이징한 뒤 `skills.install({ source: "upload", … })`. **기본 off**, `skills.install.allowUploadedArchives: true` 필요. — **강**
- **설치 UI**: Dashboard → Skills에서 ClawHub 검색, 결과 열어 메타데이터·발행자·릴리스 버전 확인 후 설치. `metadata.openclaw.install` 스펙에 따라 **brew / node / go / uv / download** 설치 옵션을 버튼으로 제공한다(`skills.install.preferBrew`, `skills.install.nodeManager`와 호스트 바이너리로 선호 설치기 1개를 자동 선택: preferBrew+brew → uv → 설정된 node manager → brew → go → download). — **강**
- **Skill Workshop**: 에이전트가 자기 skill을 `<state-dir>/agents/<agentId>/agent/workshop-skills`에 저장·갱신. 변경은 즉시 적용되고 공지되며 이전 버전을 보관해 되돌릴 수 있다. `/learn [request]`가 대화나 지정 소스로부터 학습하고(절차는 Workshop skill로, 사실·선호는 memory 플러그인으로), `/learn undo <id>`는 owner 전용으로 한 배경 리뷰의 모든 skill 변경을 되돌린다(알림의 **Undo** 버튼과 같은 동작). — **강**
- 편집 권장 방식(FAQ): 레포 사본을 고치지 말고 **관리 override**를 써라 — `~/.openclaw/skills/<name>/SKILL.md`에 넣거나 `skills.load.extraDirs`에 폴더를 추가. — **강**

### B-4. 설치 경로 전체 목록 (우선순위 순)

근거: [`docs/tools/skills.md`](https://github.com/openclaw/openclaw/blob/v2026.11.13/docs/tools/skills.md) "Loading order" — **강**

| 우선순위 | 소스 | 경로 |
|---|---|---|
| 1 (최상) | Workspace skills | `<workspace>/skills` |
| 2 | Project agent skills | `<workspace>/.agents/skills` |
| 3 | Personal agent skills | `~/.agents/skills` (기본 state에서만) |
| 4 | Managed / local skills | `<state-dir>/skills` (= `~/.openclaw/skills`) |
| 5 | Workshop skills | `<state-dir>/agents/<agentId>/agent/workshop-skills` |
| 6 | Bundled skills | 설치본 동봉 (저장소 `skills/`, 태그 시점 50개 이상) |
| 6 | Custodian skills | 동봉, **설정된 Custodian 에이전트에게만** (`custodian-skills/`) |
| 7 (최하) | Extra directories | `skills.load.extraDirs` + **플러그인 제공 skill** |

- 세션이 다른 실행 워크스페이스를 쓰면 그 워크스페이스의 `skills/`와 `.agents/skills/`도 로드된다(그 안에서는 `skills/`가 이김).
- 그룹 레이아웃 지원: `SKILL.md`가 설정된 root 아래 **어디에 있어도(최대 6단)** 발견된다. 폴더 경로는 조직용일 뿐이고, **skill 이름과 슬래시 명령은 `name` frontmatter**(없으면 디렉터리 이름)에서 온다.
- **`.claude/skills`는 OpenClaw의 skill root가 아니다.** 두 경로로 들어온다: (a) `openclaw migrate plan claude` / `openclaw migrate claude`가 `SKILL.md`를 가진 Claude skill 디렉터리(사용자 `~/.claude/skills`, 프로젝트 `.claude/skills`)를 **복사**해 온다. (b) **Claude 플러그인 번들**로 설치하면 그 번들의 `skills/`·`commands/`·`agents/`·`output-styles/`가 skill root로 취급된다(C-2 참조). Codex CLI의 `$CODEX_HOME/skills`도 root가 아니고 `openclaw migrate codex`로 복사한다. 개인 AgentSkills(`$HOME/.agents/skills`)는 마이그레이션에서 현재 에이전트 워크스페이스로 복사된다. 근거: `docs/cli/migrate.md`, `docs/plugins/bundles.md` — **강**
- 플러그인 skill은 `openclaw.plugin.json`에 `skills` 디렉터리를 나열해 제공하고, `skills.load.extraDirs`와 **같은 최하위 레벨**에 병합된다(동명 bundled/managed/agent/workspace skill이 이김).
- 발견 패스마다 winning/losing root별 요약 1줄(개수 + 예시 최대 3개)을 보고한다. 워크스페이스/프로젝트 skill이 bundled를 덮는 것과 managed-worktree skill이 프로젝트 체크아웃 skill을 덮는 것은 **경고**, 나머지 충돌은 정보. 내용이 동일하면 조용히 넘어간다.
- 가시성 제어: `agents.defaults.skills` / `agents.entries.*.skills` (에이전트 allowlist), `skills.allowBundled`(번들 skill만 대상), `skills.entries.<key>.enabled: false`.

### B-5. agentskills.io 스펙 준수와 OpenClaw 자체 확장 필드

**준수한다.** 문서가 "OpenClaw follows the [AgentSkills](https://agentskills.io) spec"라고 명시. 최소 요건은 frontmatter `name` + `description`. frontmatter는 YAML로 먼저 파싱하고 실패하면 **한 줄 전용 파서로 폴백**한다. 중첩 `metadata` 블록(여러 줄 YAML 매핑 포함)은 JSON 문자열로 평탄화한 뒤 **JSON5로 재파싱**한다. 본문에서 `{baseDir}`로 skill 폴더 경로를 참조. 근거: `docs/tools/skills.md` — **강**

**최상위 선택 키** (OpenClaw 고유)

| 키 | 의미 |
|---|---|
| `homepage` | macOS Skills UI에 "Website"로 표시 (`metadata.openclaw.homepage`로도 가능) |
| `user-invocable` (기본 true) | 사용자 호출 슬래시 명령 노출 |
| `disable-model-invocation` (기본 false) | 모델 통상 프롬프트에서 제외 |
| `command-dispatch: "tool"` | 슬래시 명령이 모델을 우회해 도구로 직행 |
| `command-tool` | 위에서 호출할 도구 이름 |
| `command-arg-mode: "raw"` (기본 raw) | 코어 파싱 없이 raw args 문자열 전달 |

**`metadata.openclaw.*` — 게이팅 블록** (JSON5 객체)

| 키 | 의미 |
|---|---|
| `always: true` | `os` 요구만 맞으면 `requires.*` 전부를 무시하고 포함 |
| `os: ("darwin"\|"macos"\|"linux"\|"win32")[]` | **하드 플랫폼 필터**. `always`로도 못 넘김. `macos`는 `darwin`의 별칭 |
| `requires.bins: string[]` | 각 바이너리가 `PATH`에 있어야 함 |
| `requires.anyBins: string[]` | 그중 하나라도 있으면 됨 |
| `requires.env: string[]` | 각 env 변수가 프로세스에 있거나 설정으로 제공돼야 함 |
| `requires.config: string[]` | 각 `openclaw.json` 경로가 truthy여야 함 (예: `browser.enabled`) |
| `primaryEnv: string` | `skills.entries.<name>.apiKey`와 연결되는 env 변수 이름 |
| `install: object[]` | macOS Skills UI용 설치기 스펙 (brew / node / go / uv / download) |
| `emoji`, `homepage` | macOS Skills UI 표시용 |

`metadata.openclaw` 블록이 없는 skill은 명시적으로 비활성되지 않는 한 **항상 eligible**. 2026-07 이전 `metadata.clawdbot` 포맷은 더 이상 읽지 않으며(둘 다 있으면 현재 블록 유지), OpenClaw가 파일을 자동으로 고쳐 쓰지 않는다. — **강**

사용자가 디버깅할 때 알아야 할 3단 구분(문서가 명시): **inventory**(발견됐나) / **readiness**(요구사항 충족하나) / **visibility**(allowlist·invocation 플래그·세션 스냅샷 규칙 통과하나). `openclaw skills check`가 이걸 보여준다. — **강**

---

## C. 커스텀 슬래시 명령 · 플러그인/확장 (OpenClaw)

### C-0. 슬래시 명령 세 종류 (사용자 관점 분류)

근거: [`docs/tools/slash-commands.md`](https://github.com/openclaw/openclaw/blob/v2026.11.13/docs/tools/slash-commands.md) — **강**

1. **Commands** — Gateway가 처리하는 독립 `/...` 메시지. **메시지의 유일한 내용이어야 한다.**
2. **Directives** — `/think`, `/fast`, `/verbose`, `/trace`, `/reasoning`, `/elevated`, `/exec`, `/model`, `/queue`. 모델이 메시지를 처리하기 **전에** 해석된다. 단독 전송 시 대부분 세션 설정으로 **영속**된다. 작업 텍스트와 함께 보내면 인라인 힌트로만 작동하고 영속되지 않는다(`/model`은 예외로 영속).
3. **Inline shortcuts** — `/help`, `/commands`, `/status`, `/whoami`. 즉시 실행되고 **모델이 보기 전에 제거**된다. 인증된 발신자만.

명령 출처도 세 가지다: **코어 내장**(`src/auto-reply/commands-registry.shared.ts`), **플러그인 명령**(`registerCommand()`), **skill 명령**(`src/auto-reply/commands-registry-list.ts`에서 조립). — **강**

**코어 내장 명령 전체 목록** (태그 고정 소스 `src/auto-reply/commands-registry.shared.ts`에서 직접 추출) — **강**

```
acp activation agents allowlist approve bash btw commands compact config context dashboard debug
diagnostics elevated exec export-session export-trajectory fast followup fork goal help learn login
loop mcp model models name new openclaw plugins queue reasoning reset restart send session skill
status steer stop subagents think tools trace tts update usage verbose whoami
```

### C-1. 사용자가 파일로 명령을 정의하는 방법

**직접적인 "커스텀 명령 파일" 포맷은 없다.** 하지만 **두 우회로가 실질적으로 그 역할을 한다** — **강**

1. **Skill을 쓴다** (가장 직접적). `<workspace>/skills/<name>/SKILL.md`에 `name`, `description`을 넣으면 `/name`(또는 `/skill name`)으로 호출된다. 본문이 명령 내용이고, `command-dispatch: tool`로 모델을 건너뛸 수 있다. 인자는 raw 문자열로 전달(`command-arg-mode: raw`). → B-2, B-5 참조.
2. **Claude / Cursor 번들의 마크다운 명령 파일을 설치한다.** `openclaw plugins install`이 **Claude `commands/`와 Cursor `.cursor/commands/`를 skill root로 취급**한다. 문서: "Claude markdown command files and Cursor command markdown both work through the normal OpenClaw skill loader." Claude `agents/`와 `output-styles/`도 같다. 근거: [`docs/plugins/bundles.md`](https://github.com/openclaw/openclaw/blob/v2026.11.13/docs/plugins/bundles.md) — **강**
3. (코드를 쓸 수 있으면) 네이티브 플러그인의 `api.registerCommand(def)`.

`$ARGUMENTS` 같은 템플릿 치환 문법은 문서에 없다. 네이티브 명령 인자는 Discord 자동완성 / Telegram·Slack 버튼 메뉴 / Mattermost 모델 피커로 UI가 붙고, 동적 선택지는 대상 세션 모델에 대해 해석된다(`/think` 레벨이 세션의 `/model` override를 따라가는 식). — **강**

### C-2. 플러그인·확장 체계

OpenClaw에는 **네이티브 플러그인**과 **번들** 두 등급이 있다 — 근거: `docs/tools/plugin.md`, `docs/cli/plugins.md`, `docs/plugins/bundles.md`, `docs/plugins/sdk-overview/tools-and-commands.md`, `docs/gateway/config-extensions.md` — **강**

#### (a) 네이티브 플러그인

- 형식: `openclaw.plugin.json`(인라인 JSON Schema `configSchema`, 비어 있어도 포함) 또는 `package.json`에 `openclaw.extensions`. 패키지는 `openclaw/plugin-sdk`를 peer dep으로 둔다.
- 설치 경로/탐색: `~/.openclaw/extensions`와 `<workspace>/.openclaw/extensions` 아래의 패키지·번들 디렉터리 + `plugins.load.paths`에 나열된 파일/디렉터리. 단독 파일은 `plugins.load.paths`에 넣어야 하고(자동 탐색 root는 최상위 `.js`/`.mjs`/`.ts`를 무시한다), 파일 이름이 플러그인 id가 된다.
- **기여할 수 있는 것**: 에이전트 **도구**(`api.registerTool`), **커스텀 명령**(`api.registerCommand` — LLM 우회), **노드 호스트 명령**(`api.registerNodeHostCommand` — `openclaw node run`이 처리, `agentTool` 메타데이터로 노드 연결 중에는 에이전트 도구로도 노출), **위젯 프레젠터**(`api.registerWidgetPresenter`), **훅**, **HTTP 라우트**, **채널**(메시징 통합 대부분이 플러그인), **Gateway RPC 메서드**, **CLI 서브커맨드**, **서비스**(start/stop 생명주기), **모델 제공자**, **skill**(`openclaw.plugin.json`의 `skills` 디렉터리), **Computer Use 제공자**(`registerComputerUseProvider`).
  - 명령 핸들러 결과로 `{ suppressReply: true }`(자체 응답 전송), `{ continueAgent: true }`(원 메시지로 에이전트 실행), `{ continueAgent: { prompt } }`(그 prompt를 이 턴의 메시지로 모델에 전달 — 코어 `/learn`과 같은 방식)를 쓸 수 있다. 사용자 인자는 프롬프트 안에서 **데이터로** 다뤄야 한다(JSON 인용 권장).
  - `agentPromptGuidance`로 명령 자체에 대한 짧은 라우팅 힌트를 줄 수 있다.
- **설정 키**: `plugins.enabled`, `plugins.allow`(allowlist — 나열된 것만 로드), `plugins.deny`(deny가 이김), `plugins.load.paths`, `plugins.entries.<id>.{enabled, config, apiKey, env, hooks.allowPromptModification, hooks.allowConversationAccess, subagent.allowModelOverride, subagent.allowedModels, llm.allowModelOverride, llm.allowedModels, llm.allowedCompletionModels, llm.allowAuthProfileOverride, llm.allowAgentIdOverride}`. 채널 플러그인의 계정/런타임 설정은 `channels.<id>` 아래.
- **배포·설치**: `openclaw plugins` CLI — `list`, `search <query>`, `install <path-or-spec> [--link] [--force] [--pin] [--no-enable] [--accept-capabilities] [--acknowledge-install-policy-warning] [--marketplace <source>]`, `inspect`/`info`, `enable`, `disable`, `reload [--wait]`, `uninstall [--dry-run] [--keep-files] [--force]`, `update <ids|npm specs>|--all [--dry-run]`, `registry [--refresh]`, `doctor`, `init <id> [--type tool|provider|feature]`, `build`, `validate`, `lint`, `pack`, `marketplace entries|list|refresh`.
  - 소스: **ClawHub가 기본**. `npm:<package>`, `git:github.com/<owner>/<repo>@<ref>`, 로컬 체크아웃, 아카이브, `npm-pack:`. 스코프 패키지명(`@openclaw/*` 포함)은 기본 ClawHub.
  - **provenance 경고**: 임의 npm/git/아카이브/로컬 경로 소스는 경고를 띄우고 뒤에 `--force`를 붙여야 한다(소스 승인 + 기존 설치 교체 허용). `security.installPolicy`나 설치기 보안 점검을 우회하지는 않는다. ClawHub·공식 카탈로그 설치는 provenance 승인이 불필요.
  - **capability 동의**: 서드파티 플러그인은 설치/활성 시 선언된 capability를 보여주고 `--accept-capabilities`로 재실행해야 한다. 번들 플러그인과 공식 카탈로그 검증 플러그인은 면제.
  - **슬래시 명령 `/plugins`** — **쓰기는 owner 전용, 기본 비활성**(`commands.plugins: true`로 켬): `/plugins list`, `/plugins inspect <child>|all`(`show`/`get` 별칭), `/plugins enable|disable <id>`, `/plugins install <package>|npm:<pkg>|git:<repo>@<ref> [--force] [--accept-capabilities]`. marketplace·linked·pinned 설치는 셸 전용. 재시작 없이 러닝 Gateway의 플러그인 생명주기로 적용되고 새 에이전트 턴부터 반영.
  - Nix 모드(`OPENCLAW_NIX_MODE=1`)에서는 `openclaw.json`이 불변이라 install/update/uninstall/enable/disable이 전부 거부된다(reload만 가능).
- **신뢰 경계**: 네이티브 플러그인은 Gateway와 **같은 프로세스에서 in-process로** 로드되고 **신뢰된 코드**로 취급된다. Gateway 프로세스와 같은 OS 권한으로 실행될 수 있다. 런타임 헬퍼는 "편의 API이고 샌드박스 경계가 아니다."

#### (b) 번들 (다른 하니스 포맷 호환 — 사용자 관점에서 큰 기능)

4가지 외부 포맷을 설치할 수 있다: **Agent Plugins**(vendor-neutral 표준, https://agent-plugins.org), **Codex**, **Claude**, **Cursor**. 번들은 "콘텐츠·메타데이터 팩"이고 OpenClaw가 네이티브 기능으로 **매핑**한다. 탐지 결과는 `openclaw plugins list`/`inspect`에 `Format: bundle` + `Bundle format: agent (Agent Plugins) | codex | claude | cursor`로 보인다. — **강**

| 번들 기능 | 매핑 | 적용 포맷 |
|---|---|---|
| Skill 콘텐츠 | 번들 skill root가 통상 OpenClaw skill로 로드 | 전부 |
| **Commands** | **`commands/`와 `.cursor/commands/`를 skill root로 취급** | Claude, Cursor |
| Agents, output styles | Claude `agents/`, `output-styles/`를 skill root로 취급 | Claude |
| Hook packs | OpenClaw식 `HOOK.md` + `handler.ts` 레이아웃 | Claude, Codex |
| **MCP 도구** | 번들 MCP 설정을 embedded OpenClaw 설정의 `mcpServers`로 병합, 지원되는 stdio·HTTP 서버를 로드 | 전부 |
| Env 계약 | `PLUGIN_ROOT`·`PLUGIN_DATA` env + stdio MCP 서버용 플레이스홀더 확장 | Agent Plugins |
| LSP 서버 | Claude `.lsp.json` + 매니페스트 `lspServers`를 embedded LSP 기본값에 병합 | Claude |
| Settings | Claude `settings.json`을 embedded OpenClaw 기본값으로 임포트(`shellPath`, `shellCommandPrefix`는 소독) | Claude |
| 추천 프롬프트 | Codex `interface.defaultPrompt`(최대 3개, 각 128 code point) | Codex, Agent Plugins |

**탐지되지만 실행되지 않는 것**: Claude `hooks/hooks.json`, Cursor `.cursor/agents`·`.cursor/hooks.json`·`.cursor/rules`, Codex `.app.json`의 capability 보고 이상. — **강**

탐지 우선순위: ① `openclaw.plugin.json` 또는 유효한 `package.json` + `openclaw.extensions` → **네이티브 플러그인** ② 클라이언트별 마커(`.codex-plugin/`, `.cursor-plugin/`, `.claude-plugin/`) → 해당 포맷 **번들** ③ 루트 `plugin.json` → **Agent Plugins 번들** ④ 매니페스트 없는 기본 Claude 레이아웃(`skills/`, `commands/`, `.mcp.json` …) → **Claude 번들**. 네이티브와 번들 마커가 둘 다 있으면 네이티브 경로를 쓴다(이중 포맷 패키지의 부분 설치 방지). — **강**

**번들의 신뢰 경계는 네이티브보다 좁다**: OpenClaw는 번들의 임의 런타임 모듈을 in-process로 로드하지 않고, skill·hook-pack 경로는 플러그인 root 안에 있어야 하며(경계 검사), settings 파일도 같은 검사를 받는다. 지원되는 stdio MCP 서버는 서브프로세스로 띄울 수 있다. — **강**

**Claude marketplace 설치**: `openclaw plugins marketplace list <source>` → `openclaw plugins install <plugin> --marketplace <source>`. `<source>`는 로컬 marketplace 경로/레포 또는 git/GitHub 소스. — **강**

#### 사용자 관점에서 "플러그인(확장) vs skill"의 차이

| | 플러그인 (네이티브) | 번들 | Skill |
|---|---|---|---|
| 내가 만드는 것 | TypeScript 코드 + `openclaw.plugin.json` | 남이 만든 Claude/Codex/Cursor/Agent Plugins 팩 | `SKILL.md` (마크다운 + frontmatter) + 선택적 스크립트 |
| 설치 명령 | `openclaw plugins install` (ClawHub/npm/git/로컬), 채팅 `/plugins install` | `openclaw plugins install` (디렉터리/아카이브/marketplace) | `openclaw skills install` (ClawHub/skills-sh/git/로컬), Dashboard → Skills |
| 레지스트리 | ClawHub (+ npm, git, Claude marketplace) | Claude marketplace, 로컬 | ClawHub (+ skills.sh 중계, git) |
| 켜고 끄기 | `plugins.allow`/`deny`, `plugins.entries.<id>.enabled`, `/plugins enable|disable` | 동일 (플러그인으로 취급) | `skills.entries.<key>.enabled`, `skills.allowBundled`, `agents.*.skills` allowlist |
| 왜 안 보이나 | `openclaw plugins doctor`, `inspect` | `openclaw plugins inspect <id>` ("listed but not wired"면 제품 한계) | `openclaw skills check` — inventory / readiness / visibility 3단 구분, `metadata.openclaw.requires` 미충족 |
| 할 수 있는 것 | 도구·명령·채널·훅·HTTP 라우트·RPC·CLI·서비스·모델 제공자·위젯 — **무엇이든** | 매핑된 범위만 (skill, hook pack, MCP, LSP, settings) | 에이전트가 **읽는 지시문**. 도구를 새로 만들지는 못하고 기존 도구 사용법을 지시 |
| 신뢰 | **in-process, Gateway와 같은 OS 권한. 신뢰된 코드** | 좁음 — 런타임 모듈 in-process 로드 안 함, 경계 검사 | 에이전트가 읽는 **콘텐츠**. 코드로 로드되지 않음 |
| 호출 | 플러그인이 등록한 `/명령`, 또는 도구로 | 매핑 결과에 따라 | `/skill <name>`, `/<name>`, `$name` 참조, 또는 모델 자동 선택 |
| 적용 시점 | hybrid reload — 정책·엔트리·탐색 경로 변경은 핫리로드. 소스/매니페스트 수정 후엔 `openclaw plugins reload <id>` | 설치는 재시작 없이 러닝 Gateway에 적용, 매핑 기능은 다음 세션부터 | 세션 스냅샷. 새 세션/리프레시에서 반영 |

### C-3. 커스텀 명령과 skill은 합쳐졌나?

**부분적으로 합쳐졌다.** 개념은 셋(core command / plugin command / skill command)으로 분리돼 있지만, **사용자가 손으로 만드는 명령은 전부 skill 쪽으로 수렴**한다: skill이 `/name`과 `$name`으로 노출되고, `command-dispatch: tool`로 모델을 건너뛸 수도 있으며, 다른 하니스의 `commands/*.md`도 **skill 로더로 흘려보낸다**. 코드를 쓰는 사람만 플러그인 `registerCommand()`를 쓴다. 이름 공간은 공유하고 예약어가 이긴다(`dashboard` skill → `/dashboard_2`). — **강**

---

# 3. 두 하니스의 차이 요약 (이것은 해석이다)

아래는 위의 사실들을 바탕으로 한 **나의 해석**이고, 발표용 서술로 쓰려면 괄호 안 사실 근거를 함께 보여주는 것이 안전하다.

### 3-1. "설정을 어디서 만지나" — 파일 vs 화면

- **Hermes는 YAML 파일 1개(`~/.hermes/config.yaml`)가 중심**이고, CLI 피커·데스크톱 카드·대시보드가 그 파일을 대신 써 준다. 사용자가 보는 안내문도 대부분 "이 YAML 블록을 이렇게 적어라" 형태다.
- **OpenClaw는 Gateway가 설정의 소유자**이고(JSON5 `~/.openclaw/openclaw.json`), CLI든 Control UI든 채팅이든 **전부 Gateway를 거쳐 쓴다**. 그래서 "Gateway가 켜져 있는가"가 사용자 체감에 직접 들어온다 — `openclaw mcp login`과 프로브류는 **오프라인 전용**이라 문서가 `openclaw gateway stop`을 안내하고, 반대로 `add`/`set`/`configure`는 Gateway가 있으면 Gateway를 통해 적용된다.
- 둘 다 **프로젝트 단위 MCP 설정은 없다**(Hermes: 프로필 전역 / OpenClaw: 호스트 전역). 프로젝트 단위로 갈라지는 것은 양쪽 모두 **skill**뿐이다(Hermes `<project>/.hermes/skills`·`.agents/skills`, OpenClaw `<workspace>/skills`·`.agents/skills`).

### 3-2. 승인 모델 — "서버를 믿나" vs "세션이 어떤 모드인가"

- **Hermes는 서버 단위 신뢰 등급**(`trust: full|untrusted`)이 1차 축이고, 거기에 **돈 축**(`tool_costs`/`spend_limit`)이 하나 더 붙는다. `untrusted` 서버에서 쓰기 가능 도구는 매번 Allow Once / Session / Always를 묻고, Always는 `command_allowlist`에 `mcp:<server>/<tool>`로 남는다. 예산 초과는 YOLO로도 못 끈다. — 사용자 관점에서는 **"이 서버를 어디까지 믿는지와 얼마까지 쓸지"**를 선언하는 모델이다.
- **OpenClaw는 세션 permission posture**(full / workspace / guarded / read-only)가 1차 축이고, 서버별 `--approval auto|prompt|approve`로 덮는다. grant는 `agents.<agentId>.mcpTools` 문서에 **에이전트별로** 저장되고 `openclaw approvals get/set --gateway`로 감사·취소한다. — 사용자 관점에서는 **"지금 이 세션이 어떤 모드인지"**가 먼저고 서버는 예외 지정이다.
- 비용 개념은 Hermes에만 있다. 반대로 승인 전달 경로의 다양성(Slack 네이티브 버튼, Control UI 카드, MCP Apps의 10분 리스 grant)은 OpenClaw가 넓다.

### 3-3. MCP 서버를 "고르는" 경험 — 큐레이션 vs 직접 입력

- **Hermes는 Nous가 심사한 카탈로그**(`optional-mcps/<name>/manifest.yaml`, PR 머지로만 등재, 커뮤니티 제출 등급 없음)를 깔아 두고 **피커 + 원클릭 설치 + 도구 체크리스트**로 안내한다. 자연어로 "add the Linear MCP"라고만 해도 설정 카드가 뜨고, 데스크톱 컴포저는 초안 키워드/붙여넣은 링크 호스트를 보고 "Add &lt;server&gt;" pill을 제안한다. 대신 설치는 매니페스트의 `git clone`·`bootstrap`·서버 코드를 실제로 실행하므로 문서가 "그래도 매니페스트를 읽어라"라고 못을 박는다.
- **OpenClaw는 카탈로그가 없다.** 사용자가 Settings → MCP의 **Add server**에서 transport를 고르고 URL이나 command를 직접 입력하거나, `openclaw mcp add`를 치거나, JSON5를 쓴다. 대신 **저장 후 검증 문화**가 강하다 — 문서가 반복적으로 "정의를 저장한 것은 도달 가능성을 증명하지 않는다"며 `openclaw mcp doctor <name> --probe`를 붙이고, `doctor`가 리터럴 비밀값·잘못된 cwd·불완전 OAuth까지 정적으로 잡아 준다.
- 즉 **Hermes는 "고르게 해 주는" 쪽, OpenClaw는 "직접 적고 증명하게 하는" 쪽**으로 UX 철학이 갈린다.

### 3-4. MCP resources / prompts — 둘 다 "도구"이고, 사용자 UI는 아니다

- **양쪽 모두 resources/prompts를 슬래시 명령이나 `@`멘션으로 노출하지 않는다.** 서버가 capability를 advertise할 때 유틸리티 **도구**로 등록해 모델이 쓴다. 이름만 다르다 — Hermes `list_resources`/`read_resource`/`list_prompts`/`get_prompt` (`mcp__<server>__…` 접두), OpenClaw `resources_list`/`resources_read`/`prompts_list`/`prompts_get` (`<server>__…` 접두). 양쪽 다 같은 도구 필터의 대상이다.
- **사용자가 컨텍스트를 붙이는 UI는 양쪽 다 있는데, MCP가 아니다.** Hermes는 자체 context references(`@file:`, `@folder:`, `@diff`, `@staged`, `@git:`, `@url:`)이고, OpenClaw는 skill 참조(`$skill_name`)다.
- 단 하나의 예외가 OpenClaw의 **MCP Apps / OpenAI Plugin Extensions의 Composer resources**인데, 이건 `mcp.apps.enabled`로 명시 opt-in해야 하고 전용 샌드박스 origin(기본 포트 18790)까지 필요한 별도 기능이다. 발표에서 "MCP resource를 사용자가 붙이는 UI"를 말하려면 이 경로가 유일한 실례다.

### 3-5. Skills — 같은 스펙, 다른 생태계

- **스펙은 둘 다 agentskills.io(`SKILL.md` + `name`/`description` frontmatter)를 따른다.** 그래서 skill은 이론상 서로 호환되고, 실제로 양쪽 다 **`~/.agents/skills` 같은 cross-tool 경로를 1급 로드 경로로 인정**한다(Hermes는 `skills.external_dirs` 권장 경로 겸 프로젝트 `.agents/skills`, OpenClaw는 우선순위 2·3번 자리).
- **확장 필드의 성격이 다르다.** Hermes `metadata.hermes.*`는 **toolset 조건부 노출**이 특징이다(`requires_toolsets`, `fallback_for_toolsets` — "유료 web toolset이 없을 때만 보이는 DuckDuckGo skill" 같은 설계). OpenClaw `metadata.openclaw.*`는 **호스트 환경 게이팅과 설치기**가 특징이다(`requires.bins`/`anyBins`/`env`/`config`, `os` 하드 필터, `install` 스펙으로 brew/node/go/uv/download 버튼 생성). 거칠게 말해 Hermes는 "에이전트 내부 능력"으로, OpenClaw는 "이 컴퓨터에 뭐가 깔렸는지"로 skill을 가린다.
- **호출 제어 플래그는 OpenClaw가 더 세분화돼 있다.** `user-invocable` / `disable-model-invocation` / `command-dispatch: tool`로 "사용자만 부를 수 있는 명령형 skill"과 "모델이 모르게 숨긴 skill"을 만들 수 있다. Hermes에는 이에 정확히 대응하는 플래그가 없고(`platforms`로 OS별 숨김, `metadata.hermes`로 toolset 조건부 숨김은 있다), 대신 **Skill Bundles**(여러 skill 묶어 `/<bundle>` 하나로 로드)라는 축이 있다.
- **레지스트리가 다르다.** Hermes는 **다중 소스 허브**(official, skills-sh, well-known `/.well-known/skills/index.json`, 직접 URL, GitHub tap, clawhub, lobehub, browse-sh)에 보안 스캔 + NVIDIA SkillEvaluator 자문 스캔. OpenClaw는 **ClawHub 단일 1차 레지스트리**(+ skills.sh를 ClawHub이 중계, git/로컬)에 trust envelope·Skill Card·VirusTotal/ClawScan 스캔 상태 페이지. 흥미롭게도 Hermes의 소스 목록에 **clawhub이 들어가 있다** — 양쪽이 서로의 생태계를 참조한다.
- **자율 skill 관리는 둘 다 한다**: Hermes `skill_manage` + `/learn` + `/curator`(아카이브만, 삭제 없음) + `skills.write_approval` 게이트 / OpenClaw Skill Workshop + `/learn` + `/learn undo <id>`.

### 3-6. 커스텀 슬래시 명령 — 둘 다 "그건 skill로 만들어라"

- 양쪽 모두 **파일 기반 커스텀 슬래시 명령 포맷을 만들지 않았고**, 설치된 skill을 자동으로 `/<skill-name>`으로 노출하는 쪽을 택했다. Hermes는 Claude Code 임포트에서 `commands/*.md`를 **건너뛰며 "skill로 변환하라"**고 적고, OpenClaw는 같은 파일들을 **skill 로더로 흘려보내** 그대로 쓴다. 같은 판단에서 나온 정반대 전술이다 — Hermes는 변환을 요구하고, OpenClaw는 호환층을 깔았다.
- 남은 차이는 "코드 없이 되는 범위"다. **Hermes에는 `quick_commands`**가 있어 YAML 몇 줄로 `/deploy` = 쉘 스크립트, `/inbox` = 다른 슬래시 명령 별칭을 만들 수 있다(단, 문자열 프롬프트 숏컷은 명시적으로 미지원). **OpenClaw에는 그 대응물이 없고**, 그 역할을 `command-dispatch: tool` skill이나 플러그인 `registerCommand()`가 맡는다.

### 3-7. 플러그인 — Python 단일 생태계 vs TypeScript + 4포맷 호환층

- **Hermes 플러그인은 Python**이고, 확장 지점을 **종류별로 쪼개 놓은 것**이 특징이다(general / memory provider / context engine / model provider / platform / image-gen / video-gen / delegation / terminal environment / computer-use / TTS / STT / approval transport …). 그리고 **"모든 것이 Python 플러그인은 아니다"**라는 원칙을 문서가 명시해서 TTS/STT는 `type: command` 쉘 선언, shell hooks는 `config.yaml`, gateway event hooks는 `~/.hermes/hooks/<name>/`의 `HOOK.yaml`+`handler.py` 드롭인으로 처리한다. 배포는 사내 큐레이션 카탈로그(커밋 SHA 고정) + **plugin pack**(`hermes-pack.yaml`, 전원 SHA 핀, 필수 리뷰 화면).
- **OpenClaw 플러그인은 TypeScript**이고 **단일 API 표면**(`registerTool`/`registerCommand`/`registerChannel`/`registerHook`/…)에 모든 것을 모았다. 더 큰 차이는 **4가지 외부 포맷 호환층**(Agent Plugins 표준, Codex, Claude, Cursor)으로, 남이 쓴 번들을 그대로 설치해 skill·hook pack·MCP·LSP·settings로 매핑한다. 배포는 ClawHub + npm + git + **Claude marketplace**.
- **신뢰 모델의 등급 수가 다르다.** Hermes는 "플러그인은 신뢰 코드"에 `plugins.isolation`(프로세스 밖 실행) 옵션과 capability 동의를 더했다. OpenClaw는 **네이티브(in-process, 신뢰) / 번들(런타임 모듈 미로드, 경계 검사) / skill(읽는 콘텐츠)** 세 등급을 문서가 명시적으로 구분하고 표로 설명한다 — 사용자가 "이거 설치하면 내 기계에서 뭐가 실행되나"를 판단하기에는 OpenClaw의 구분이 더 읽기 쉽다.

### 3-8. 발표에서 쓸 만한 한 문장 (해석)

> 두 하니스는 MCP·Skills·플러그인이라는 같은 세 축을 갖췄지만, **Hermes는 "심사된 카탈로그에서 골라 쓰고, 서버별 신뢰 등급과 예산으로 묶는" 큐레이션형**이고, **OpenClaw는 "Gateway 하나가 설정을 소유하고, 직접 적은 다음 probe로 증명하며, 다른 하니스의 팩까지 호환층으로 흡수하는" 운영형**이다. 사용자가 손으로 만드는 커스텀 명령에 대해서는 둘 다 같은 답 — **"그건 skill로 만들어라"** — 을 냈다.

---

## 확인하지 못한 항목 ("자료에 없음")

- Hermes: 프로젝트 단위 `mcp_servers` 선언 경로 — 문서·코드에서 찾지 못했다(부재 확인 수준은 **중**).
- Hermes: MCP prompts를 슬래시 명령으로 노출하는 경로 — 없다고 보지만 "없음"의 근거는 부재 확인(**중**).
- OpenClaw: 채팅 안의 skill **목록** 슬래시 명령(`/skills` 같은 것) — 내장 명령 소스에서 `/skill`만 확인됨. `/commands`와 `/tools`, 그리고 CLI `openclaw skills list`가 그 역할을 한다(**중**).
- 양쪽 모두: 실제 화면 캡처는 없다. 코드를 실행·설치·빌드하지 않았으므로 UI 묘사는 전부 공식 문서의 서술에 근거한다.
