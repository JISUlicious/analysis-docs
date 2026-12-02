# 하니스별 MCP · Agent Skills · 명령 · 플러그인 — 사용자 관점 정리

> **조사 기준일**: 2026-12-02. 공식 문서와 최신 릴리스 태그 소스를 근거로 썼다.
> **관점**: 사용자가 화면에서 보고 입력하는 것(명령 이름, UI 라벨, 설정 경로·키). 내부 구현 구조가 아니다.
> **대상 12종**: Claude Code · Codex CLI · Gemini CLI · opencode · Pi · Hermes · OpenClaw ·
> Grok Build(구 Cursor) · GitHub Copilot(VS Code / cloud) · Cline · Roo Code · Aider · Amp
> **상세**: 하니스별 원문 조사(명령 전체 목록, 설정 키, 근거 링크)는 아래 파일에 있다.
> [Claude Code](상세/harnessui-claude-code.md) ·
> [Codex·Gemini](상세/harnessui-codex-gemini.md) ·
> [opencode·Pi](상세/harnessui-opencode-pi.md) ·
> [Hermes·OpenClaw](상세/harnessui-hermes-openclaw.md) ·
> [IDE 제품 4종](상세/harnessui-ide-products.md) ·
> [Aider·Amp](상세/harnessui-aider-amp.md)

---

## 0. 먼저 확인된 전제 변경 3건

발표 자료의 틀에 영향이 있어 따로 적는다. 세 건 모두 직접 확인했다.

1. **Cursor 문서가 `docs.grok.com`으로 넘어갔고 제품 표기가 "Grok Build"다.** `cursor.com/docs`는
   308로 `docs.grok.com/build`를 가리키고, `docs.grok.com/llms.txt`는 자신을 "SpaceXSI (xAI) developer
   documentation"으로 소개한다. IDE 패널 이름은 **Agents Window**다. 다만 설정 경로(`.cursor/mcp.json`,
   `.cursor/rules`)와 마켓플레이스 주소(`cursor.com/marketplace`)는 `cursor` 이름을 그대로 쓴다.
   → **발표에서 이 제품을 "Cursor"로 부를지 "Grok Build"로 부를지 정해야 한다.** 이 문서는
   "Grok Build(구 Cursor)"로 쓴다. 인수·개명 경위는 문서에 설명이 없어 적지 않았다.
2. **Roo Code는 원팀 기준 마지막 릴리스 상태다.** 최신 릴리스가 `v3.54.0`(2026-05-15)이고
   체인지로그가 스스로를 "the final Roo Code release"라 적으며 MCP 마켓플레이스·클라우드·텔레메트리를
   모두 제거했다. Cline 최신은 `v4.1.28`(2026-11-26)이라 **같은 시점의 제품이 아니다.**
3. **OpenClaw MCP가 코어로 들어왔다.** 2026-11-18 무렵 자료는 "MCP를 `mcporter` 스킬로만 지원하고
   코어에 런타임을 넣지 않는다"고 적었지만, `v2026.11.13`에는 자체 MCP 클라이언트와 `mcp.servers` 설정,
   `openclaw mcp` 서브커맨드 13종, Control UI의 Settings → MCP, OAuth 로그인이 있다. `mcporter`는
   별개 레지스트리로 남았고 `openclaw mcp list`에는 포함되지 않는다. 같은 맥락으로 OpenClaw 문서의
   정본 용어가 "extension"에서 **"plugin"**으로 바뀌었고 개수가 200개를 넘었다.
4. **Aider는 사실상 멈춰 있다.** 최신 릴리스가 `v0.86.0`(2025-08-09), `main` HEAD가
   `5dc9490b`(2026-05-22)이고 그 뒤 커밋이 없다. archived는 아니고 열린 이슈가 2,015개다.

## 1. 한눈 비교표

○ 있음 · △ 부분·조건부 · × 없음 · ─ 자료에 없음(문서에서 확인하지 못함)

| | Claude Code | Codex | Gemini | opencode | Pi | Grok Build | Copilot(VS Code) | Copilot(cloud) | Cline | Roo Code | Aider | Amp |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MCP tools | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | **×** | ○ |
| MCP resources 사용자 첨부 UI | ○ `@server:uri` | × | ○ `@server://` | ○ `@` | × | ─ | ─ | × | × (도구만) | × (도구만) | × | ─ |
| MCP prompts → 슬래시 | ○ `/server:prompt` | **×** | ○ `/prompt` | ○ `/server:prompt` | **×** | ─ | ─ | **×** | ○ `/mcp:server:prompt` | **×** | × | ─ |
| MCP 전송: SSE | ○ | **×** | ○ | △ 자동 폴백 | **×** | ○ | ○ | ○ | ○ 레거시 | ○ | × | ○ 폴백 |
| MCP OAuth | ○ | ○ | ○ | ○ | ○ | ○ | △ 필드만 | × 원격 미지원 | △ CLI만 | ─ | × | ○ |
| 브라우저 없는 OAuth | ○ | ○ `--no-browser` | **×** | ─ | ○ | ─ | ─ | ─ | ─ | ─ | × | △ |
| Skills | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○(custom agents) | ○ | ○ | **×** | ○ |
| 사용자가 skill 직접 호출 | ○ `/name` | ○ `$name` | **×** 모델만 | ○ `/name` | ○ `/skill:name` | ○ `/name` | ○ `/name` | △ 수동 선택 | ○ `/name` | ○ | × | ○ |
| `.claude/skills` 읽음 | ○ 자기 경로 | × | × | ○ | × | ○ (+`.codex/`) | △ Local만 | ─ | ○ | **×** | × | ○ |
| `.agents/skills` 읽음 | × | ○ | ○ | ○ | ○ | ○ | ○ Codex | ─ | ○ | ○ | × | ○ |
| agentskills.io 명시 | △ 형식 일치 | △ 형식 일치 | ○ | △ 형식 일치 | ○ | ○ | ○ | ─ | △ 형식 일치 | ○ | × | △ 형식 일치 |
| 커스텀 슬래시 명령(파일) | △ skills로 통합 | **폐기** | ○ TOML | ○ md | ○ md | ○ md | △ Local 전용 | ─ | ○ md | ○ md | **×** | **폐지** |
| 플러그인·확장 | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ─ | △ SDK·CLI만 | **×** | **×** | ○ |
| 마켓플레이스 | ○ | ○ | ○ 갤러리 | × | △ 갤러리 | ○ | ○ | ─ | △ 코드만 | **× 제거** | × | △ 저장소 |
| AGENTS.md | ○ | ○ | △ GEMINI.md | ○ | ○ | ○ | ○ | ─ | ○ | ○ | **×** | ○ |

Hermes와 OpenClaw는 표가 넓어져 아래에 따로 적었다. 같은 기준으로 조사했다.

| | Hermes Agent | OpenClaw |
|---|---|---|
| 버전 | `v0.23.5`(2026-11-28) | `v2026.11.13`(2026-12-01) |
| MCP tools | ○ | ○ |
| MCP resources 사용자 첨부 UI | × (`list_resources`·`read_resource` 도구) | × (`resources_list`·`resources_read` 도구) |
| MCP prompts → 슬래시 | **×** (`get_prompt` 도구) | **×** (`prompts_get` 도구) |
| MCP OAuth | ○ | ○ `openclaw mcp login` |
| Skills | ○ | ○ |
| 사용자가 skill 직접 호출 | ○ 슬래시 | ○ `/skill`, `$` 자동완성 |
| `.claude/skills` 읽음 | × (`hermes import-agent`로 복사) | × (`openclaw migrate claude`로 복사) |
| `.agents/skills` 읽음 | ○ | ○ |
| agentskills.io 명시 | ○ | ○ |
| 커스텀 슬래시 명령(파일) | ○ | **×** (skill·플러그인으로 대체) |
| 플러그인 | ○ | ○ (200개 이상) |

## 2. MCP — 사용자가 치는 것

### 2.1 서버 추가·목록·상태

| 하니스 | CLI | 세션 안 | 화면에 보이는 것 |
|---|---|---|---|
| Claude Code | `claude mcp add --transport http\|sse\|stdio`, `add-json`, `list`, `get`, `remove` | `/mcp` 패널 | 서버별 상태, 도구 개수, 실패 사유(`Issue:`), 끄기 토글, 인증 시작 |
| Codex | `codex mcp add\|list\|get\|remove\|login\|logout` | `/mcp`(+`verbose`, `login <name>`), `/apps` | 설정된 MCP 도구 목록. 패널이 아니라 명령+서브인자 |
| Gemini | `gemini mcp add\|list\|remove\|enable\|disable` | `/mcp list\|desc\|schema\|auth\|enable\|disable\|reload` | 상태(`CONNECTED`/`CONNECTING`/`DISCONNECTED`), **Tools·Prompts·Resources 세 섹션**, Discovery 상태 |
| opencode | `opencode mcp add\|list\|auth\|logout\|debug` (add는 대화형 위저드) | `/mcps` 다이얼로그 + **상시 사이드바 패널** + `/status` | `✓ Enabled`/`○ Disabled`/`⋯ Loading`, 색 점, 실패 문구 |
| Pi | `pi mcp add\|remove\|list\|login\|logout` | `/mcp` 관리 화면(+`login`/`logout`/`reconnect`) | 상태·도구 수·exposure·설정 출처, **조치 필요 서버 우선 정렬**, 실패 서버의 **stderr 꼬리** |
| Grok Build | ─ | 사이드바 **Customize** | 설치·활성 토글·로그아웃. 로그는 Output 패널의 "MCP Logs" |
| Copilot(VS Code) | ─ | 명령 팔레트 `MCP: Add Server`·`List Servers`·`Browse MCP Servers`·`Reset Trust` | Agent Customizations의 MCP Servers 섹션, Extensions view의 `MCP SERVERS - INSTALLED` |
| Copilot(cloud) | ─ | GitHub.com 저장소 Settings → Copilot → MCP servers | JSON 입력창 + Save(문법 검증) |
| Cline | `cline mcp` 위저드 | 패널 툴바 MCP 아이콘, Remote Servers 탭 | enable/disable, restart, timeout 조절 |
| Roo Code | ─ | 상단 아이콘 → "Edit Global MCP"/"Edit Project MCP" | 전체 토글 "Enable MCP Servers", Network Timeout(1~3600초, 기본 60) |
| Amp | `amp mcp add\|doctor\|approve\|oauth login`, `amp mcp remote …` | 커맨드 팔레트 "Reload MCP" | `amp mcp doctor`에 `awaiting approval` 표시 |
| Hermes | `hermes mcp …` | 슬래시 | [상세 파일](상세/harnessui-hermes-openclaw.md) 참고 |
| OpenClaw | `openclaw mcp list\|show\|status\|doctor\|probe\|add\|set\|configure\|tools\|login\|logout\|reload\|unset\|serve` | `/mcp`, Control UI Settings → MCP | **명령마다 네트워크를 쓰는지 문서가 구분**해 둠(`status`·`list`·`doctor`는 연결 안 함) |
| Aider | × | × | MCP 개념 자체가 없음 |

**원클릭 설치 UI가 있는 곳**: Grok Build("Add to Grok Build" — 설치와 OAuth를 한 번에),
Copilot(VS Code)(GitHub Feed에서 `@type:mcp` 검색 후 Install. npm/pip/Docker를 고르면 **모델이 설정 JSON을 써 준다**).

### 2.2 설정 파일과 전송 키

| 하니스 | 형식 | 사용자 전역 | 프로젝트 | 최상위 키 | stdio | HTTP | SSE |
|---|---|---|---|---|---|---|---|
| Claude Code | JSON | `~/.claude.json`(user 범위) | `.mcp.json` | `mcpServers` | `command` | `type: http`(별칭 `streamable-http`) | `type: sse` |
| Codex | **TOML** | `~/.codex/config.toml` | `.codex/config.toml`(신뢰 필요) | `[mcp_servers.<name>]` | `command` | `url` | **없음** |
| Gemini | JSON | `~/.gemini/settings.json` | `.gemini/settings.json` | `mcpServers` | `command` | `httpUrl` | `url` |
| opencode | JSON/JSONC | `~/.config/opencode/opencode.json` | `opencode.json`, `.opencode/` | `mcp` | `type: "local"` | `type: "remote"` | 키 없음(자동 폴백) |
| Pi | JSON | `~/.pi/agent/mcp.json` | `.pi/mcp.json`(신뢰 필요) | `mcpServers` | `command` | `type: http`/`streamable-http` | **거부** |
| Grok Build | JSON | `~/.cursor/mcp.json` | `.cursor/mcp.json` | `mcpServers` | `type: stdio` | `url` | `url` |
| Copilot(VS Code) | JSON | `~/.copilot/mcp-config.json`(Copilot) / 프로필(Local) | `.mcp.json`(Copilot) / `.vscode/mcp.json`(Local) | **`mcpServers`**(Copilot) / **`servers`**(Local) | `type: stdio` | `type: http` | `type: sse` |
| Copilot(cloud) | JSON | ─ | 저장소 Settings 화면 | `mcpServers` | `type: local`/`stdio` | `type: http` | `type: sse` |
| Cline | JSON | `~/.cline/data/settings/cline_mcp_settings.json` | `.cline/` 체계 | `mcpServers` | `command` | **`type: "streamableHttp"`** | `type: "sse"`(생략 시 기본) |
| Roo Code | JSON | `mcp_settings.json` | `.roo/mcp.json` | `mcpServers` | `command`(type 생략 가능) | **`type: "streamable-http"`** | `type: "sse"` |
| Amp | JSON/JSONC | `~/.config/amp/settings.json` | `.amp/settings.json` | `amp.mcpServers` | `command` | `url` + `transport: http\|sse\|http-first` | 같은 키 |

**발표에서 쓸 만한 세부**

- **SSE를 버린 하니스가 있다.** Codex와 Pi는 Streamable HTTP만 받는다(Pi는 `"sse"`를 명시적으로 거부).
  레거시 SSE 서버를 붙여야 하면 이 둘에서는 안 된다.
- **같은 기능의 키 이름이 다 다르다.** Streamable HTTP 하나를 두고 `type: http`(Claude Code·Copilot),
  `httpUrl`(Gemini), `type: "remote"`(opencode), `type: "streamableHttp"`(Cline),
  `type: "streamable-http"`(Roo Code)로 갈린다. 설정 복사가 안 되는 이유가 이것이다.
- **타임아웃 단위가 다르다.** opencode는 밀리초(기본 5000), Pi는 초(기본 60), Roo Code는 초(1~3600).
- **Pi는 다른 클라이언트 설정 이주 표를 문서에 싣는다.** Claude Desktop/Code/Cursor는 그대로 복사,
  VS Code는 `servers`→`mcpServers`, Codex는 TOML→JSON, opencode는 `type:"local"`→stdio 변환.

### 2.3 인증

- **브라우저 없는 환경**: Codex `codex mcp login <name> --no-browser`(URL 출력 후 리다이렉트 URL 붙여넣기),
  Pi(SSH용 붙여넣기 화면), Claude Code(`claude mcp login`). **Gemini는 로컬 브라우저가 필수**이고
  문서가 헤드리스·X11 없는 SSH·컨테이너에서 동작하지 않는다고 못 박는다.
- **클라이언트 등록 방식**: CIMD(Client ID Metadata Documents)와 DCR(동적 클라이언트 등록)을
  Claude Code·Codex·Pi·Amp가 모두 지원한다. Codex는 `--oauth-client-registration auto|cimd|dcr`로,
  Pi는 `oauth.clientRegistration`으로 고른다. Gemini는 자동 발견(401 → 메타데이터 → DCR)이다.
- **비밀값을 설정 파일 밖에 두는 손잡이**: Codex `bearer_token_env_var`·`env_http_headers`·
  `http_headers_helper`(헤더 JSON을 출력하는 로컬 명령), Pi `${VAR}`와 값 전체가 명령일 때 `!command`,
  opencode `{env:NAME}`, Copilot(cloud) `COPILOT_MCP_` 접두 시크릿.
- **GUI만의 장치가 한 곳에만 있다**: 비밀값을 입력 프롬프트로 받고 화면에서 가리는 것
  (`inputs` + `password: true`)은 **Copilot의 Local harness에만** 있고, 그 Local은 2027-02 제거 예정이다.
  신형 portable 형식은 `inputs`를 지원하지 않는다.
- **Claude Code의 실무 함정**: `claude -p`와 Agent SDK 실행에서는 OAuth 흐름을 돌릴 수 없어
  대화형으로 먼저 로그인해야 한다. `headers.Authorization`을 설정하면 OAuth로 넘어가지 않는다.

### 2.4 도구 승인 — 기본값이 갈린다

| 하니스 | 기본 | 사용자가 보는 선택지 / 설정 키 |
|---|---|---|
| Claude Code | permission mode에 따름 | `/permissions` 규칙. 서버가 `_meta["anthropic/requiresUserInteraction"]`을 달면 모든 모드에서 매번 묻고 "다시 묻지 않기"를 주지 않음 |
| Codex | **`auto`(묻지 않음)** | `default_tools_approval_mode`: `auto`/`prompt`/`writes`/`approve`, `enabled_tools`/`disabled_tools`, 도구별 `approval_mode` |
| Gemini | **매번 묻기** | Proceed once / **Always allow this tool** / **Always allow this server** / Cancel. 서버별 `trust: true`로 건너뛰기 |
| opencode | **`"*": "allow"`(묻지 않음)** | `permission` 키에 `allow`/`ask`/`deny` + 글롭. `ask` UI는 once/always/reject. `--auto` |
| Pi | **코어에 승인 UI 없음** | 확장(`tool_call` 훅)이 담당. 대신 **exposure**로 노출 자체를 조절: `codemode`(기본)/`deferred`/`direct`/`hidden` |
| Grok Build | **매번 승인** | run modes: Auto-review / Allowlist / Run Everything. `permissions.json`에 **자연어 지시문**(`allow_instructions`/`block_instructions`) |
| Copilot(VS Code) | Manual permissions | Allow Once / Skip, 범위 **In this Session** / **Always Allow**. Workspace Trust가 서버 시작 가능 여부를 가름 |
| Copilot(cloud) | **승인 없이 자동 실행** | `tools` 배열이 허용 목록(필수). 문서는 읽기 전용 도구만 권고 |
| Cline | 범주별 토글 | "Use MCP servers" 토글, 서버별 `autoApprove` 배열, **YOLO Mode**(전부 자동) |
| Roo Code | 2단 | 전역 "Always approve MCP tools" + 도구별 `alwaysAllow`. 전역이 우선 |
| Amp | **묻지 않음** | `amp.mcpPermissions` 규칙(첫 일치 적용), 도구별 Allow/Ask First/Disabled, 워크스페이스 서버는 `amp mcp approve` 필요 |

**도구 개수 상한이 문서에 있는 곳은 Copilot 하나다**: 128개, 단 Local harness에만. 초과 시
`Cannot have more than 128 tools per request`. 실험 설정 `github.copilot.chat.virtualTools.threshold`가
그룹화 시점을 정하고 `0`이면 해제된다. Copilot harness의 초과 동작은 문서에 없다.

**컨텍스트 비용을 구조로 해결한 두 사례**

- **Pi**: MCP 도구의 기본 exposure가 `codemode`라서 모델에 선언되지 않고 codemode 스크립트나
  `tool_search`로만 닿는다. 단계적으로 `direct`까지 올릴 수 있다.
- **Amp**: 문서가 전역 추가를 권하지 않고 **skill에 MCP를 묶으라고** 안내한다
  (`SKILL.md` 옆 `mcp.json` + `includeTools`). 공지의 사례는 chrome-devtools MCP의 도구 26개
  17k 토큰을 4개 1.5k로 줄인 것이다. 원격 MCP 도구는 평평한 목록이 아니라 `tool_search`로 꺼내 쓴다.
- Claude Code도 MCP 도구를 기본 지연 로드하고 출력 한도를 둔다(기본 25,000토큰, 50,000자 넘으면 파일로 빼고 경로만 남김, HTTP 응답 16 MiB 초과 시 실패).

## 3. Skills — 사용자가 치는 것

### 3.1 호출 방식이 가장 크게 갈린다

- **사용자 직접 호출 + 모델 자동**: Claude Code(`/name`), Codex(`$name` 멘션 + `/skills` 선택기),
  opencode(`/name`), Pi(`/skill:name`), Grok Build(`/` 후 이름 검색), Copilot(`/name`,
  플러그인은 `/plugin:skill`), Cline(`/name`), Roo Code, Amp.
- **모델 자동 호출만**: **Gemini CLI**. `activate_skill` 도구가 에이전트 전용이고 문서가
  "You cannot invoke this tool manually"라고 명시한다. 사용자가 보는 것은 **활성화 동의 프롬프트**로,
  skill의 이름·목적·접근할 디렉터리 경로를 보여 주고 매 세션 트리거마다 묻는다.
- **네임스페이스를 분리한 곳**: Pi만 `/skill:` 접두사를 쓴다. 나머지는 skill이 명령과 같은 평면에 있어
  이름이 겹치면 우선순위 규칙으로 해소한다.
- **호출 주체를 frontmatter로 제어**: `disable-model-invocation`(사용자만)과 `user-invocable`(모델만)을
  Claude Code·Grok Build·Copilot·Pi가 지원한다. Codex는 `agents/openai.yaml`의
  `policy.allow_implicit_invocation`으로 끈다.

### 3.2 탐색 경로 — 호환의 실제 접점

| 경로 | 읽는 하니스 |
|---|---|
| `.claude/skills`, `~/.claude/skills` | **opencode, Grok Build, Cline, Amp**, Copilot(Local harness) |
| `.agents/skills`, `~/.agents/skills` | Codex, Gemini, opencode, Pi, Grok Build, Cline, Roo Code, Amp, Copilot(Codex harness) |
| 자기 전용 경로만 | Claude Code(`.claude/skills` — 자기 것), **Roo Code**(`.roo`·`.agents`만) |
| 가져오기 명령으로 복사 | **Hermes** `hermes import-agent claude-code\|codex\|cursor\|openclaw`, **OpenClaw** `openclaw migrate claude` |

- **`.agents/skills`가 사실상의 공용 경로다.** Gemini 문서는 이 별칭의 목적을 "다른 AI 도구와의 호환"이라고
  직접 밝힌다.
- **Roo Code는 `.claude/skills`를 읽지 않는 유일한 제품이다**(소스에서 탐색 뿌리가 `.agents`와 `.roo` 네 곳뿐).
- **Roo Code에만 있는 것**: 모드별 경로 `skills-{modeSlug}/`(예 `.roo/skills-architect/`). 현재 모드의 skill만 쓸 수 있다.
- **Amp이 가장 많은 곳을 읽는다**: 11단 우선순위에 `~/.config/agents/skills/`, `.claude/skills/`,
  `~/.claude/plugins/cache/`, 개인·워크스페이스 호스팅 저장소, 공식 Amp 스킬까지 들어간다.
- **Codex는 읽는 대신 변환한다**: `/import`로 Claude Code 설정·프로젝트·최근 대화를 가져오고,
  Claude Code 커스텀 명령은 **skill로 변환**한다(`source-command` 접두사, `$ARGUMENTS` 템플릿 인식).

### 3.3 스펙 준수

- **agentskills.io를 명시**: Gemini CLI, Pi, Grok Build, Copilot(VS Code), Roo Code, **Hermes, OpenClaw**.
  Gemini는 `https://agentskills.io`를 직접 링크하고, Copilot은 확장이 기여하는 skill에 스펙 준수를 요구한다.
- **형식은 같지만 선언은 없음**: Claude Code, Codex, opencode, Cline, Amp. 전부 `SKILL.md` +
  frontmatter `name`·`description`을 쓴다.
- **공통 제약이 수렴했다**: 이름은 소문자·숫자·하이픈 64자 이하, `description` 1024자 이하.
  **디렉터리 이름과 `name` 일치**를 요구하는 곳은 Grok Build·Copilot·Cline·Roo Code이고,
  Pi는 요구하지 않되 맞추기를 권한다.
- **확장 필드가 가장 많은 곳은 Claude Code다**(`allowed-tools`, `hooks`, `paths`, `context: fork`,
  `agent`, `model`, `effort`). Grok Build는 `paths`·`icon`·`color`, Copilot은 `argument-hint`·`context: fork`를 더했다.

## 4. 커스텀 슬래시 명령 · 플러그인

### 4.1 "커스텀 명령"이 skills로 흡수되는 중이다

이것이 이 조사에서 가장 뚜렷한 흐름이다.

| 하니스 | 상태 | 근거 |
|---|---|---|
| **Claude Code** | **통합 완료** | 공식 문서가 "Custom commands have been merged into skills"라고 적고, `slash-commands.md` 주소가 `skills.md`로 리다이렉트된다. `.claude/commands/*.md`는 계속 동작하는 구 형식 |
| **Codex** | **폐기** | `custom-prompts.md`가 "Custom prompts are deprecated. Use skills"라고 적고, 태그 `rust-v0.173.0` 소스에 `~/.codex/prompts/` 로더가 없다(원문 재확인). 남은 것은 skill과 `/presets`(설정의 `[tui.quick_dials]`) |
| **Amp** | **폐지** | 2026-01-29 공지가 "We're removing custom commands in favor of skills". 과거 `.agents/commands/`를 `.agents/skills/<name>/SKILL.md`로 옮기라고 안내 |
| **Grok Build** | **통합 진행 + 변환 도구** | `/migrate-to-skills`가 적격 dynamic rules와 slash command를 skill로 변환한다. Customize 한 화면에서 plugins·skills·MCP·subagents·rules·commands·hooks를 관리 |
| **Copilot(VS Code)** | **전환 권고** | prompt file(`.prompt.md`)은 Local harness 전용이고 Local은 2027-02 제거. 문서가 "새 재사용 워크플로는 skill로"라고 권고 |
| **Cline · Roo Code** | **중간 상태** | `/` 메뉴와 코드 경로에서는 합쳐졌지만 저장 위치·형식은 분리(워크플로는 자유 마크다운, skill은 `SKILL.md`+frontmatter). Roo는 `runSlashCommandTool.ts` 하나가 둘을 같은 경로로 해석 |
| **Gemini CLI** | **분리 유지** | TOML 커스텀 명령이 가장 정교하게 유지된다(아래) |
| **opencode · Pi** | **분리 유지** | 둘 다 마크다운 커스텀 명령과 skill을 따로 둔다 |

→ **발표에서 "커스텀 명령"과 "skill"을 별개 기능으로 나열하면 현재 상태를 과장한다.**

### 4.2 파일로 명령을 정의하는 방식

| 하니스 | 경로 | 형식 | 인자 | 셸 주입 |
|---|---|---|---|---|
| Gemini CLI | `~/.gemini/commands/`, `.gemini/commands/` | **TOML**(`prompt` 필수) | `{{args}}`(본문은 원문, `!{...}` 안은 셸 이스케이프) | `!{...}`(확인 대화상자) + `@{...}` 파일·멀티모달 삽입 |
| opencode | `.opencode/commands/<name>.md`, `~/.config/opencode/commands/` | 마크다운+frontmatter(`description`·`agent`·`model`·`subtask`) | `$ARGUMENTS`, `$1 $2` | `` !`cmd` `` + `@경로` |
| Pi | `~/.pi/agent/prompts/`, `.pi/prompts/` | 마크다운+frontmatter(`description`·`argument-hint`) | `$1`, `$@`/`$ARGUMENTS`, `${1:-default}`, `${@:N:L}` | 코어에 없음(예제 확장 `inline-bash.ts`). 코어는 편집기 `!cmd` |
| Cline | `.cline/workflows/`, `.clinerules/workflows/` | `.md`/`.markdown`/`.txt` | **없음** | ─ |
| Roo Code | `.roo/commands/`, `~/.roo/commands/` | 마크다운+frontmatter(`description`·`argument-hint`·`mode`) | **없음**(문서가 플레이스홀더를 그대로 두면 실패한다고 경고) | ─ |
| Copilot(Local) | `.github/prompts/*.prompt.md` | 마크다운+frontmatter(`name`·`argument-hint`·`agent`·`model`·`tools`) | `${input:name}`, 이름 뒤 텍스트 | `#file:`, `#tool:` |
| Grok Build | `~/.cursor/commands/` | 마크다운 | ─(프로젝트 경로도 자료에 없음) | ─ |
| Claude Code | `.claude/commands/*.md`(구 형식) | 마크다운+frontmatter | `$ARGUMENTS` | `` !`cmd` ``(P1 기능) |

→ **Gemini CLI의 TOML 명령이 가장 기능이 많다**(네임스페이스 `/git:commit`, 이중 치환, 셸 실행 확인,
파일·멀티모달 삽입, `/commands reload`로 재시작 없이 반영). 반대로 Cline·Roo Code는 인자 치환이 없다.

### 4.3 플러그인·확장이 번들하는 것

| 기여 항목 | Claude Code | Codex | Gemini | opencode | Pi | Grok Build | Copilot | Amp |
|---|---|---|---|---|---|---|---|---|
| Skills | ○ | ○ | ○ | ─ | ○(패키지) | ○ | ○ | ○ |
| MCP 서버 | ○ | ○ | ○ | ─ | ○(세션) | ○ | ○ | ─ |
| 커스텀 명령 | ○ | ─ | ○ | ─ | ○ | ○ | ○ | ○(팔레트) |
| Hooks | ○ | ○ | ○ | ○(이벤트) | ○ | ○ | ○ | ○ |
| 커스텀 도구 | ─ | ─ | ─ | ○ | ○ | ─ | ○ | ○ |
| 서브에이전트 | ○ | ○ | ○ | ─ | ─ | ○ | ○ | ○(에이전트 모드) |
| UI 자체 | × | × | × | △ | **○** | × | × | △ |

- **Pi 확장만 TUI 자체를 바꾼다**: 푸터·헤더·위젯·편집기 컴포넌트·오버레이 교체. 더구나
  MCP·codemode·tool_search 같은 "내장" 기능조차 같은 확장 API로 구현돼 있어 사용자가 교체하거나 끌 수 있다.
- **매니페스트 호환**: Codex는 `plugin.json`(agent-plugins.org 스키마) → `.codex-plugin/` →
  **`.claude-plugin/`** → **`.cursor-plugin/`** 순으로 찾고, 마켓플레이스도 네 형식을 모두 인식한다.
  Copilot도 Agent Plugins 1.0과 Claude `.claude-plugin/plugin.json`을 함께 받는다.
- **Cline의 플러그인은 IDE 확장에 없다**: 문서가 "currently only applies to Cline SDK, CLI, and Kanban"이라
  적어 IDE 사용자에게는 해당 없는 기능이다.
- **Roo Code에는 플러그인이 없고 마켓플레이스도 제거됐다.** 남은 확장 수단은 custom modes와 규칙 파일이다.

### 4.4 입력 UX가 다른 하나: Amp

Amp는 2025-10-28에 슬래시 메뉴를 **커맨드 팔레트**(Ctrl+O)로 교체했다. `/`를 치면 여전히 열리지만
나오는 것은 고정된 슬래시 명령 목록이 아니라 `skills: list`·`plugins: reload`·`settings: show managed`처럼
`네임스페이스: 동작` 꼴 항목이다. 즉 **Amp에는 "내장 슬래시 명령 목록"이라는 것이 없다.**

## 5. 공통 구조와 특화 기능 (해석)

아래는 위 사실들에 대한 해석이다. 문서의 주장이 아니다.

### 5.1 공통 구조로 굳은 것 세 가지

1. **`SKILL.md` + frontmatter `name`·`description`.** 12종 중 Aider를 뺀 전부가 같은 형식을 쓰고,
   이름·설명 길이 제약까지 수렴했다. 포터빌리티를 말하려면 이 축이 근거다.
2. **`AGENTS.md`.** 제품 전용 규칙 형식(`.mdc`, `.instructions.md`, `.clinerules`, `.roorules`,
   `CLAUDE.md`)은 서로 호환되지 않지만 `AGENTS.md`는 거의 모두 읽는다. Gemini만 `GEMINI.md`를 쓴다.
3. **`/` 메뉴가 여러 출처를 합치는 단일 창구.** 내장 명령, 사용자 명령, skill, MCP prompt가 한 목록에
   섞여 나온다. opencode는 네 출처를 한 레지스트리에 합치고 이름이 겹치면 먼저 등록된 쪽이 남는다.

### 5.2 하니스별로 특화된 것

| 하니스 | 그 제품에만 있거나 가장 두드러진 것 |
|---|---|
| Claude Code | MCP 서버가 **skill까지 제공**(`/server:skill`). 명령을 skills로 완전히 합친 유일한 사례 |
| Codex | 타 하니스 플러그인 매니페스트 4종 호환 + `/import`로 Claude Code 자산을 skill로 변환. 헤드리스 OAuth |
| Gemini CLI | MCP 세 요소 전면 구현(resources `@`멘션 + prompts 슬래시 + Tools·Prompts·Resources 세 섹션). TOML 명령 템플릿 언어 |
| opencode | 설정 8단 우선순위(원격 조직 기본값·macOS MDM 포함). MCP prompts와 skill을 명령 레지스트리에 함께 등록 |
| Pi | **exposure로 도구 노출을 4단 조절**(codemode 기본). 내장 기능까지 확장으로 교체 가능. 패키지 매니저형 생태계 |
| Grok Build | 커스터마이즈 표면이 가장 넓고 통합(Customize 한 화면). `/migrate-to-skills`. `.claude/skills`+`.codex/skills` 수용 |
| Copilot(VS Code) | **harness 추상화**(Copilot/Local/Claude/Codex)가 MCP 키·skill 경로·승인 설정을 전부 쪼갠다. 도구 128개 상한. 비밀값 입력 프롬프트 |
| Copilot(cloud) | 승인 UI 없음 + `tools` 허용 목록 필수 + resources·prompts 아예 미지원. 구성 위치가 GitHub.com |
| Cline | 타 제품 자산 최대 수용(`.cursorrules`·`.windsurfrules`·`.claude/skills`·`AGENTS.md`). **MCP prompts를 슬래시로 노출** |
| Roo Code | 모드별 skill `skills-{modeSlug}/`. 2단 MCP 자동 승인. 단 마지막 릴리스 상태 |
| Aider | MCP·Skills·AGENTS.md 전부 없음. **자동으로 읽히는 규칙 파일이 하나도 없다** |
| Amp | skill이 MCP의 **로딩 단위**(skill에 `mcp.json` 번들). 슬래시 메뉴를 팔레트로 교체 |
| Hermes | skill frontmatter에 **`required_environment_variables`**(로드 시 보안 프롬프트로 물어 `.env`에 저장, 대화에 주입 안 됨)와 `required_credential_files`. `platforms`·`requires_toolsets`로 **조건부 노출** |
| OpenClaw | 슬래시 입력을 **Commands·Directives·Inline shortcuts 세 종류로 구분**. MCP 명령마다 네트워크 사용 여부를 문서에 명시 |

### 5.3 IDE 제품에서 두드러지는 점

1. **설정 파일이 1차 인터페이스가 아니다.** CLI에서는 사용자가 키 이름을 알고 파일을 고치지만,
   IDE 네 제품은 모두 버튼으로 서버를 추가하고 **설정 파일은 그 결과물**이다. 비교할 때 CLI는 키 이름으로,
   IDE는 화면 경로로 설명해야 한다.
2. **마켓플레이스·리더보드 같은 "발견" UI가 고유 표면이다.** 그리고 이 표면은 제품 전략에 따라
   사라지기도 한다(Roo Code가 v3.54.0에서 통째로 걷어냈다).
3. **승인 범위 어휘가 훨씬 세분화된다.** Copilot은 Allow Once / In this Session / Always Allow를
   구분하고 Workspace Trust를 서버 시작 가능 여부에 연결한다. Grok Build는 자연어 지시문으로 분류기를
   조종한다. "묻는다/안 묻는다" 이분법인 CLI보다 상태 공간이 넓고, 그래서 자기 설정을 오해하기도 쉽다.
4. **같은 제품 안에서 실행 위치가 기능을 바꾼다.** Grok Build의 Hosted Cloud Agents는 홈 설정을 읽지 않고,
   Copilot cloud agent는 승인 UI가 없으며 resources·prompts를 지원하지 않는다. "이 제품은 X를 지원한다"가
   로컬·클라우드 중 어디인지에 따라 참·거짓이 갈린다.

### 5.4 "MCP·Skills를 안 하는 하니스"는 어떻게 보이는가

Aider가 그 사례다. 겉보기에는 단순하다. 배울 것은 슬래시 명령 42개 하나뿐이고, 설정 파일은
`.aider.conf.yml` 하나이며, 서버·토큰·OAuth·승인 정책 같은 개념이 없다. 서버가 죽어 도구가 사라지거나
도구 정의가 컨텍스트를 먹는 일도 없다. 대가는 일이 사용자에게 남는다는 것이다. 외부 자료는
`/add`·`/read-only`·`/run`·`/web`으로 매번 직접 넣어야 하고, 반복 작업을 skill로 굳혀 이름으로 부르는 것이
불가능해 `/load` 명령 스크립트를 손으로 유지해야 한다. 팀 공유 단위도 설치 가능한 패키지가 아니라
"저장소에 커밋한 마크다운 + `--read`로 읽으라는 합의"에 머문다.

그리고 미지원이 "안전해서"가 아니라 "없어서"라는 점이 중요하다. `/run`은 임의 셸 명령을 실행하고
`--yes-always`는 모든 확인을 건너뛴다. Amp가 `amp.mcpPermissions`로, Copilot이 승인 다이얼로그로 다루는
위험이 Aider에서는 아예 다뤄지지 않는다. 사용자 관점의 차이는 "기능이 적다"가 아니라,
**확장과 통제를 하니스에 맡길 수 있는가, 아니면 사용자 머리와 손에 남는가**다.

## 6. 근거 범위와 자료에 없는 것

- **직접 확인**: Claude Code 전체(공식 문서), 그리고 하위 조사 결과 중 다음 10건을 원문으로 재확인했다.
  Codex의 MCP prompts 부재와 커스텀 프롬프트 로더 부재, Gemini의 agentskills.io 명시와
  `activate_skill` 수동 호출 불가, opencode의 `.claude` 외부 skill 경로, Pi의 `codemode-deferred` 별칭,
  Cline의 `/mcp:<server>:<prompt>` 생성 코드, Roo Code의 마켓플레이스 제거,
  Cursor→Grok Build 리다이렉트, Aider의 MCP·AGENTS.md 부재와 명령 42개.
- **비공개 소스**: Grok Build, Copilot, Amp은 공식 문서와 공개 릴리스 노트만 썼다. 유출 소스나
  비공식 분석은 쓰지 않았다. 따라서 이 셋의 "자료에 없음"은 **"기능이 없다"가 아니라
  "문서에서 확인하지 못했다"**로 읽어야 한다.
- **Hermes와 OpenClaw도 조사했다**(§1 아래 표, §2.5, §3.2, §5.2). 둘 다 agentskills.io를 명시하고,
  MCP resources·prompts를 사용자 UI가 아니라 모델용 유틸리티 도구로만 노출한다.
- **문서가 코드보다 뒤처진 사례 4건**(발표에서 인용할 때 주의):
  1. Codex `custom-prompts.md`는 `~/.codex/prompts/` 방식을 기술하지만 소스에 로더가 없다.
  2. Gemini `docs/extensions/reference.md`는 "대화형 모드에서 install 미지원"이라 적지만 소스에
     `/extensions install`이 등록돼 있다.
  3. opencode `tui.mdx`에 `/mcps`·`/skills`가 빠져 있고 `mcp-servers.mdx`에 `opencode mcp add`가 없다.
  4. Cline 마켓플레이스는 코드에 있는데 MCP 문서에 없고, Roo Code는 반대로 코드에서 제거됐는데
     라이브 문서에 남아 있다.
- **확인하지 못한 주요 항목**: Grok Build의 MCP resources·prompts 사용자 UI와 프로젝트 커스텀 명령 경로,
  Copilot(VS Code)의 MCP resources·prompts, Copilot harness가 `.claude/skills`를 읽는지,
  Amp의 skill 직접 호출 정확한 문법과 MCP resources·prompts, Roo Code의 MCP OAuth,
  각 클라이언트가 실제로 협상하는 MCP 프로토콜 버전.
- **버전 표기**: Claude Code는 기능별 최소 버전이 문서에 있다(예 MCP skills는 v2.1.331+).
  Copilot의 유일한 확정 날짜는 Local harness 제거(2027-02)다. Grok Build는 전역 버전 표기가 없다.

## 변경 이력

- 2026-12-02: 최초 작성. 하니스 12종(Hermes·OpenClaw 제외 10종 조사 완료)의 MCP·Skills·커스텀 명령·
  플러그인을 사용자 관점에서 정리. Cursor→Grok Build 개명, Roo Code 마지막 릴리스, Aider 정체 상태를 전제로 기록.
