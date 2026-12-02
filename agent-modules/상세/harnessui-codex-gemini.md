# Codex CLI / Gemini CLI — 사용자 관점 기능 조사

조사일: 2026-12-02. 관점: **사용자가 화면에서 보고 입력하는 것**(내부 구현 아님).
근거 강도: **강** = 공식 문서 또는 태그 고정 소스에서 직접 확인 / **중** = 문서에 간접적으로만 나옴 / **약** = 추론.

## 머리말 — 조사 대상

| 항목 | Codex CLI | Gemini CLI |
|---|---|---|
| 저장소 | `openai/codex` | `google-gemini/gemini-cli` |
| 최신 릴리스 태그 | `rust-v0.173.0` (2026-12-02 02:16 UTC) | `v0.71.1` (2026-11-24 03:50 UTC) |
| 커밋 SHA | `fcff6f6317b59220fa4a928b10c8f75cc706960d` | `7059de513d5987eba0f3a89932ff5cb8d66aa8f0` |

참고한 공식 문서:

- Codex (색인 `https://learn.chatgpt.com/docs/llms.txt`에서 찾음. 구 주소 `developers.openai.com/codex`는 이쪽으로 이동)
  - `https://learn.chatgpt.com/docs/extend/mcp.md`
  - `https://learn.chatgpt.com/docs/build-skills.md`
  - `https://learn.chatgpt.com/docs/skills-and-plugins.md`
  - `https://learn.chatgpt.com/docs/plugins.md`
  - `https://learn.chatgpt.com/docs/developer-commands.md?surface=cli`
  - `https://learn.chatgpt.com/docs/custom-prompts.md`
  - `https://learn.chatgpt.com/docs/config-file/config-basic.md`
- Gemini CLI (저장소 `docs/`, 태그 `v0.71.1` 고정)
  - `docs/tools/mcp-server.md`, `docs/tools/mcp-resources.md`, `docs/tools/activate-skill.md`
  - `docs/cli/skills.md`, `docs/cli/using-agent-skills.md`, `docs/cli/creating-skills.md`
  - `docs/cli/custom-commands.md`, `docs/cli/cli-reference.md`
  - `docs/extensions/index.md`, `docs/extensions/reference.md`
  - `docs/reference/commands.md`, `docs/reference/configuration.md`

GitHub 링크는 모두 위 태그로 고정한다(`.../blob/rust-v0.173.0/...`, `.../blob/v0.71.1/...`).

---

# 1. Codex CLI

## A. MCP

### A-1. 서버 추가·목록·상태 확인

CLI 서브커맨드 — 소스에서 확인한 clap 정의 그대로:

| 명령 | 플래그 | 근거 |
|---|---|---|
| `codex mcp list` | `--json` | 강 — [`codex-rs/cli/src/mcp_cmd.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/cli/src/mcp_cmd.rs) L76, L85-89 |
| `codex mcp get <NAME>` | `--json` | 강 — 같은 파일 L77, L92-99 |
| `codex mcp add <NAME>` | 사용법: `codex mcp add [OPTIONS] <NAME> (--url <URL> \| -- <COMMAND>...)` | 강 — 같은 파일 L102-103 (`override_usage`) |
| `codex mcp remove <NAME>` | — | 강 — 같은 파일 L79, L208-211 |
| `codex mcp login <NAME>` | `--no-browser`, `--scopes <SCOPE,SCOPE>`, `--oauth-client-registration <auto\|cimd\|dcr>` | 강 — 같은 파일 L80, L214-233 |
| `codex mcp logout <NAME>` | — | 강 — 같은 파일 L81, L236-239 |

`codex mcp add`의 전송별 플래그(배타적 그룹):

- stdio: `-- <COMMAND>...`, `--env VAR=VALUE` (반복 가능. stdio에서만 유효)
- Streamable HTTP: `--url <URL>`, `--bearer-token-env-var`, `--oauth-client-id <CLIENT_ID>`, `--oauth-client-secret`, `--oauth-client-registration <auto|cimd|dcr>`, `--oauth-resource <RESOURCE>`
- 근거: 강 — 같은 파일 L120-194. 문서 측 교차 확인: `extend/mcp.md`(`codex mcp add <server-name> --env VAR1=VALUE1 --env VAR2=VALUE2 -- <stdio server-command>`)

> `codex mcp get` / `codex mcp remove`는 공식 문서 `extend/mcp.md` 본문에는 설명이 없고 소스에만 있다(문서는 `codex mcp --help`로 안내). 근거: 중(문서) / 강(소스).

대화형 UI — 슬래시 명령:

- `/mcp` — TUI 도움말 문자열 원문: `"list MCP tools; /mcp verbose or /mcp login <name> [--environment <id>]"`
  근거: 강 — [`codex-rs/tui/src/slash_command.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/tui/src/slash_command.rs) L157-159
- 즉, `/mcp`는 **설정된 MCP 도구 목록**을 보여 주고, `/mcp verbose`로 서버 진단, `/mcp login <name>`으로 로그인까지 한다. 패널형 목록 화면이 아니라 명령 + 서브인자 형태다. 근거: 강(소스 문자열) / 중(`extend/mcp.md`는 "Shows your active MCP servers"로만 기술)
- `/apps` — `"manage apps"` (connectors). MCP 서버 중 "앱/커넥터"로 등록된 것을 프롬프트에 삽입. 근거: 강 — 같은 파일 L160, 문서 `developer-commands.md`("Browse apps (connectors) and insert them into your prompt.")

### A-2. 설정 파일

파일 형식: **TOML**(`config.toml`). 전송 방식 키는 `[mcp_servers.<server-name>]` 아래.

범위와 우선순위(높은 쪽 우선):

1. CLI 플래그 / `--config` 오버라이드
2. 프로젝트 설정 `.codex/config.toml` — 신뢰된 프로젝트만. 프로젝트 루트부터 현재 디렉터리까지 읽고 **가장 가까운 것이 이김**
3. 프로필 파일 `~/.codex/profile-name.config.toml` (`--profile profile-name`)
4. 사용자 설정 `~/.codex/config.toml`
5. 클라우드 관리 `config.toml` 기본값(워크스페이스)
6. 시스템 설정 `/etc/codex/config.toml` (Unix)
7. 내장 기본값

근거: 강 — `https://learn.chatgpt.com/docs/config-file/config-basic.md`
신뢰되지 않은 프로젝트에서는 `.codex/` 범위 레이어(프로젝트 config, hooks, rules) 전체를 건너뛴다. 근거: 강 — 같은 문서

전송 방식별 키 — 소스의 `enum McpServerTransportConfig` 그대로:

| 전송 | 키 |
|---|---|
| **stdio** | `command`(필수), `args`, `env`, `env_vars`, `cwd` |
| **Streamable HTTP** | `url`(필수), `bearer_token_env_var`, `http_headers`, `env_http_headers`, `http_headers_helper` |
| **SSE** | **지원 없음** |

근거: 강 — [`codex-rs/config/src/mcp_types.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/config/src/mcp_types.rs) L658-690. 문서 `extend/mcp.md`도 두 전송만 문서화하고 SSE를 언급하지 않는다(중).

서버 공통 옵션: `enabled`, `required`, `startup_readiness`, `startup_timeout_sec`(기본 `10`), `tool_timeout_sec`(기본 `60`), `environment_id`, `auth`(`oauth` 기본 또는 `chatgpt`).
근거: 강(문서 `extend/mcp.md`) + 강(소스 L245-335의 `enabled`/`required`/`startup_readiness`)

### A-3. 인증

- OAuth 지원: **있음**. Streamable HTTP 서버 대상. CIMD와 DCR(동적 클라이언트 등록) 포함. 근거: 강 — `extend/mcp.md`
- 로그인 명령: `codex mcp login <server-name>` / TUI에서는 `/mcp login <name> [--environment <id>]`. 로그아웃은 `codex mcp logout <server-name>`. 근거: 강 — 소스 `mcp_cmd.rs` L80-81, `slash_command.rs` L157-159
- 브라우저 없는 환경: `codex mcp login <server-name> --no-browser`. 플래그 설명 원문은 `"Print the authorization URL and accept the callback URL without opening a browser."` → 출력된 URL로 로그인한 뒤 리다이렉트 URL 전체를 터미널에 붙여 넣는다. 근거: 강 — `mcp_cmd.rs` L218-220, `extend/mcp.md`
- 사전 등록 클라이언트: `--oauth-client-id` / `--oauth-client-secret`, 또는 config의 `[mcp_servers.<name>.oauth]`의 `client_id`, `callback_url`. 근거: 강 — `extend/mcp.md`
- Bearer 토큰 / 헤더(모두 config 키):
  - `bearer_token_env_var` — 환경변수 이름. 값이 `Authorization: Bearer <token>`으로 전송
  - `http_headers` — 헤더 이름 → 정적 값
  - `env_http_headers` — 헤더 이름 → 환경변수 이름
  - `http_headers_helper` — 헤더 JSON 객체를 출력하는 로컬 명령
  - 근거: 강 — 소스 `mcp_types.rs` L672-689, 문서 `extend/mcp.md`
  - 주의: 토큰 값을 config에 직접 쓰는 키는 없고 **환경변수 경유**가 기본이다. 근거: 강 — 소스 주석 `"The actual secret value must be provided via the environment."`

### A-4. 도구 승인

설정 키(`[mcp_servers.<name>]` 아래):

| 키 | 값 |
|---|---|
| `default_tools_approval_mode` | `auto`(기본), `prompt`, `writes`, `approve` |
| `enabled_tools` | 허용 목록(allow list) |
| `disabled_tools` | 거부 목록. `enabled_tools` 적용 **후** 제거 |
| `[mcp_servers.<name>.tools.<tool>]` → `approval_mode` | 도구별 개별 재정의 |
| `[mcp_servers.<name>.tools.<tool>]` → `output_token_limit` | 도구별 출력 예산 |

근거: 강 — 소스 `mcp_types.rs` L29-35(`enum AppToolApproval { Auto, Prompt, Writes, Approve }`, snake_case 직렬화), L87-91, L289-313. 문서 `extend/mcp.md` 교차 확인.

즉 **"매번 묻기 / 허용 목록 / 자동" 전부 설정 가능**하고, 기본값은 `auto`(모델 판단에 맡김)이며 `prompt`로 두면 매번 묻는다. 세션 전체 승인 정책은 `/permissions`("choose what Codex is allowed to do")로 조정한다. 근거: 강 — `slash_command.rs` L150

### A-5. MCP resources

**사용자용 UI 없음.**

- TUI 멘션 팝업의 항목 종류는 `Plugin`, `Skill`, `Task`, `File`, `Directory` 다섯 개뿐이고 resource 항목이 없다. 근거: 강 — [`codex-rs/tui/src/bottom_pane/mentions_v2/candidate.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/tui/src/bottom_pane/mentions_v2/candidate.rs) L21-51 (`enum MentionType`)
- 모델에게 노출되는 MCP resource 도구(`list_mcp_resources` / `read_mcp_resource` 류)도 `codex-rs/tools/src/`에 없다. 근거: 강 — 디렉터리 전수 확인
- `resources/list` 호출 코드는 MCP 클라이언트 라이브러리(`rmcp-client`)와 `codex-mcp/src/resource_client.rs`에 있으나, 쓰이는 곳은 앱/커넥터 카탈로그(`CodexAppsResourceListParams`)다. 사용자가 `@`로 붙이는 경로는 아니다. 근거: 중(용도 추적은 식별자 이름 기반)
- 공식 문서 `extend/mcp.md`도 도구만 설명하고 resources를 언급하지 않는다. 근거: 강(부재 확인)

### A-6. MCP prompts

**지원 없음.** 슬래시 명령으로도 노출되지 않는다.

- `prompts/list`, `prompts/get`, `list_prompts`, `get_prompt`를 `rmcp-client/src/`와 `codex-mcp/src/`에서 전수 검색해 **0건**. 근거: 강
- TUI 슬래시 명령은 고정 `enum SlashCommand`이고, MCP에서 동적으로 명령을 추가하는 경로가 없다. 근거: 강 — `tui/src/slash_command.rs`
- (혼동 주의) 소스의 `mcp_prompt_auto_approval_*` 테스트 이름은 MCP prompts가 아니라 **MCP 권한 승인 프롬프트**를 뜻한다. 근거: 강 — `codex-rs/codex-mcp/src/mcp/mod_tests.rs` L393-400

## B. Skills

### B-1. 목록 보기

- TUI/IDE 확장: `/skills` — 도움말 문자열 원문 `"use skills to improve how Codex performs specific tasks"`. 선택기(picker)를 열어 로컬 skill을 고르고, 고른 skill의 컨텍스트가 삽입된다. 근거: 강 — `tui/src/slash_command.rs` L119, 문서 `developer-commands.md`·`build-skills.md`
- 전용 CLI 목록 서브커맨드는 **없음**(`codex` 최상위 서브커맨드에 `skills`가 없다). 근거: 강 — [`codex-rs/cli/src/main.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/cli/src/main.rs) L149-248 전수 확인
- ChatGPT 데스크톱 앱은 사이드바의 **Skills**. 근거: 강 — `build-skills.md`

### B-2. 사용자가 직접 부를 수 있는가

**부를 수 있다.** 두 가지 경로:

1. `$` 멘션 — 컴포저에 `$`를 입력하면 skill 팝업이 열린다. 예: `$skill-creator`. 근거: 강 — 소스의 `skill_popup.rs`가 `strip_prefix('$')`로 입력을 파싱([`codex-rs/tui/src/bottom_pane/skill_popup.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/tui/src/bottom_pane/skill_popup.rs) L78), 문서 `skills-and-plugins.md` 원문 `"ChatGPT supports @ mentions, while Codex supports $ mentions for skills."`
2. `/skills` 선택기에서 고르기. 근거: 강 — `build-skills.md`

모델 자동 호출(암시적 호출)도 된다. `agents/openai.yaml`의 `policy.allow_implicit_invocation`(기본 `true`)을 `false`로 두면 암시적 호출을 막는다. 근거: 강 — `build-skills.md`

### B-3. 설치·공유 방식

- **디렉터리에 두기**: skill 디렉터리를 발견 경로에 둔다(B-4).
- **플러그인 번들**: 플러그인이 skill을 포함한다. `/plugins` 브라우저나 `codex plugin add`로 설치(C-2).
- **마켓플레이스**: `codex plugin marketplace` / `/plugins`의 마켓플레이스 탭. ChatGPT와 Codex가 하나의 "universal plugin directory"를 공유한다. 근거: 강 — `skills-and-plugins.md`, `plugins.md`
- 번들 시스템 skill로 `skill-creator`와 `skill-installer`가 함께 배포된다. 근거: 강 — `build-skills.md`

### B-4. 설치·설정 경로

소스에서 확인한 발견 루트와 범위(scope):

| 범위 | 경로 | 비고 |
|---|---|---|
| Repo | `$CWD/.agents/skills`, 상위 디렉터리들, `$REPO_ROOT/.agents/skills` | cwd에서 repo 루트까지 올라가며 탐색 |
| Repo | `<프로젝트 config 폴더>/skills` = `.codex/skills` | 프로젝트 config 레이어 기준 |
| User | `$HOME/.agents/skills` | 현재 권장 경로 |
| User | `$CODEX_HOME/skills` (= `~/.codex/skills`) | 소스 주석 원문: `"Deprecated user skills location ($CODEX_HOME/skills), kept for backward compatibility."` |
| Admin | `/etc/codex/skills` | 시스템 config 레이어 기준 |
| System | Codex에 번들된 skill | `skill-creator`, `skill-installer` |

근거: 강 — [`codex-rs/ext/skills/src/host_roots.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/ext/skills/src/host_roots.rs) L28-29, L128-185, L245; 범위 enum은 `SkillScope { User, Repo, System, Admin }` ([`codex-rs/protocol/src/protocol.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/protocol/src/protocol.rs) L4367-4371). 문서 `build-skills.md`가 같은 목록을 제시(강).

config.toml 키:

- `[[skills.config]]` — `path`(`SKILL.md`의 절대 경로) 또는 `name` + `enabled = false`. 마지막으로 일치한 항목이 이긴다.
- `[skills.bundled]` — `enabled = false`로 번들 시스템 skill 끄기
- `skills.max_context_tokens` — 초기 skill 목록의 토큰 예산. 최대 10,000
- 근거: 강 — `build-skills.md`

### B-5. agentskills.io 스펙 준수 / 타 하니스 디렉터리

- 형식: skill은 **`SKILL.md`를 담은 디렉터리**이고 `SKILL.md`는 `name`과 `description`을 반드시 포함한다. 선택적으로 `scripts/`, `references/`, `assets/`, `agents/openai.yaml`. 근거: 강 — `build-skills.md`. 소스 파서에도 `argument-hint:` 같은 프런트매터 라인 복구 로직이 있다([`codex-rs/skills/src/parser.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/skills/src/parser.rs) L54)
- 다만 공식 문서가 "agentskills.io 스펙을 따른다"고 **명시하지는 않는다**. 디렉터리 이름이 `.agents/skills`인 점, 프런트매터 필드가 `name`·`description`인 점에서 사실상 같은 모양이다 → 근거: 중(형식 일치는 강, "스펙 준수 선언"은 자료에 없음)
- `.claude/skills`를 **읽지 않는다**. 소스 전수 검색에서 `.claude/skills` 참조 0건. 근거: 강
- 대신 **플러그인 레벨에서 Claude Code / Cursor 호환**이 있다. 플러그인 매니페스트 탐색 순서:
  1. 플러그인 루트의 `plugin.json` (스키마 URI가 `https://agent-plugins.org/schemas/...`인 경우)
  2. `.codex-plugin/plugin.json`
  3. `.claude-plugin/plugin.json`
  4. `.cursor-plugin/plugin.json`
  근거: 강 — [`codex-rs/exec-server-protocol/src/protocol.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/exec-server-protocol/src/protocol.rs) L55-60 (`DISCOVERABLE_PLUGIN_MANIFEST_PATHS`), [`codex-rs/utils/plugins/src/plugin_namespace.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/utils/plugins/src/plugin_namespace.rs) L12-18, L43-68
  마켓플레이스 매니페스트도 `.agents/plugins/marketplace.json`, `.agents/plugins/api_marketplace.json`, `.claude-plugin/marketplace.json`, `.cursor-plugin/marketplace.json`를 모두 인식한다. 근거: 강 — [`codex-rs/core-plugins/src/marketplace.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/core-plugins/src/marketplace.rs) L20-26
- 또 `/import` 명령이 있다: `"import setup, this project, and recent chats from Claude Code"`. Claude Code의 커스텀 명령을 Codex skill로 **마이그레이션**하는 코드가 별도로 있다(`$ARGUMENTS` 템플릿 처리 포함, 마이그레이션된 skill 이름 접두사 `source-command`). 근거: 강 — `tui/src/slash_command.rs` L120, [`codex-rs/core-plugins/src/command_migration.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/core-plugins/src/command_migration.rs) L14, L419
  → 즉 **읽어 쓰는 게 아니라 한 번 변환해 가져오는** 방식이다. 근거: 강

## C. 커스텀 슬래시 명령·플러그인·확장

### C-1. 사용자가 파일로 명령을 정의하는 방법

**현재 태그에서는 사실상 없어졌다.** 공식 문서의 "Custom Prompts" 페이지는 남아 있으나 맨 위에 다음 문구가 붙어 있다:

> `"Custom prompts are deprecated. Use skills for reusable instructions that Codex can invoke explicitly or implicitly."`

문서가 기술하는 (구) 방식 — 근거: 강(문서 `custom-prompts.md`):

- 경로: `~/.codex/prompts/` 안의 `.md` 파일(하위 디렉터리와 비-Markdown 파일은 무시)
- 선택적 YAML 프런트매터: `description:`, `argument-hint:`
- 인자 문법: `$1`~`$9`(위치 인자), `$ARGUMENTS`(전체), 대문자 named placeholder(`$FILE` 등, `KEY=value`로 전달), `$$`(리터럴 `$`)

그런데 **태그 `rust-v0.173.0` 소스에는 이 프롬프트 디렉터리를 읽는 로더가 없다.** `codex/prompts`, `CODEX_HOME/prompts`, `PROMPTS_DIR`, `prompts_dir`를 `.rs`/`.ts`/`.md` 전수 검색해 해당 로더 0건이고, TUI의 `custom_prompt_view.rs`는 파일 로더가 아니라 **멀티라인 프롬프트 편집 위젯**이다(파일 첫 주석: `"Multiline prompt editing with shared-picker presentation."`). 근거: 강(부재 확인) / 해석은 중 — **문서에 남아 있는 기능이 이 태그 바이너리에서는 동작하지 않을 가능성이 크다.**

대체 수단은 두 가지다:

1. **Skills** (B 항목). 공식 권고.
2. **`/presets`** — 도움말 원문 `"run or save reusable prompts and slash commands"`. `n`으로 프롬프트나 슬래시 명령을 번호 슬롯에 저장하고, `/presets` 열어 번호로 실행한다. 저장 위치는 **config.toml의 `[tui.quick_dials]`** (스키마 이름은 `Preset`), 항목 필드는 `input`(필수, 8,000 UTF-8 바이트 제한)과 `label`(선택). 셸 명령(`!`로 시작)은 저장 불가.
   근거: 강 — `tui/src/slash_command.rs` L139, [`codex-rs/config/src/types.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/config/src/types.rs) L870-894, L1093; 문서 `developer-commands.md`

→ 결론: Codex에서 "커스텀 슬래시 명령"은 **파일 기반에서 벗어나, 설정에 저장하는 preset + skill 두 축으로 재편**되었다. 근거: 중(해석)

### C-2. 플러그인·확장 체계

**있다. 이름은 "plugin"이다.**

플러그인이 기여할 수 있는 것:

| 기여 항목 | 근거 |
|---|---|
| Skills | 강 — `skills-and-plugins.md`, `plugins.md` |
| MCP 서버 (ChatGPT 커스텀 UI 옵션 포함) | 강 — 같은 문서 |
| 라이프사이클 hooks (Codex 런타임) | 강 — 같은 문서 |
| 앱/커넥터 | 강 — 소스 `plugin_capability_labels`가 `has_skills`, `mcp_server_names`, `app_connector_ids`를 라벨로 출력 ([`codex-rs/tui/src/bottom_pane/mentions_v2/search_catalog.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/tui/src/bottom_pane/mentions_v2/search_catalog.rs) L217-238) |
| 브라우저 확장 | 중 — `plugins.md`가 언급 |

CLI 서브커맨드(소스 clap 정의 그대로) — [`codex-rs/cli/src/plugin_cmd.rs`](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/cli/src/plugin_cmd.rs), 근거: 강:

| 명령 | 인자·플래그 |
|---|---|
| `codex plugin add <PLUGIN[@MARKETPLACE]>` | `-m, --marketplace <MARKETPLACE>`, `--json` |
| `codex plugin list` | `-m, --marketplace <MARKETPLACE>`, `--json`, `--available`(`--json` 필요) |
| `codex plugin remove <PLUGIN[@MARKETPLACE]>` | `-m, --marketplace <MARKETPLACE>`, `--json` |
| `codex plugin marketplace` | 마켓플레이스 add / list / upgrade / remove (서브커맨드 그룹) |

> `codex plugin` 서브커맨드 자체는 공식 문서 `plugins.md`에 나오지 않는다(문서는 `/plugins` TUI만 설명). 근거: 강(소스) / 자료에 없음(문서)

TUI:

- `/plugins` — `"browse plugins"`. 마켓플레이스별 탭으로 묶여 보이고, 설치/제거할 수 있으며 설치된 플러그인에 **Space**를 누르면 활성/비활성 토글. 설치 후에는 번들된 skill·도구를 쓰기 전에 **새 세션을 시작**해야 한다. 근거: 강 — `slash_command.rs` L161, `plugins.md`
- `/hooks` — `"view and manage lifecycle hooks"`. 근거: 강 — `slash_command.rs` L121
- `@` 멘션 팝업에 `Plugin` 항목이 있고 설명 줄이 `"Plugin - skills - 2 MCP servers - 1 app"` 형태로 조립된다. 근거: 강 — `search_catalog.rs` L206-238

### C-3. 커스텀 명령과 skill이 같은 체계인가

**합쳐지는 방향이다.** 커스텀 프롬프트는 deprecated이고 공식 권고가 skill이며(강), Claude Code의 커스텀 명령은 Codex로 가져올 때 **skill로 변환**된다(강, `command_migration.rs`). 사용자 입력 문법도 분리된다: `/`는 내장 명령 + `/presets`, `$`는 skill. 근거: 강(문법) / 중(통합 해석)

### 참고: Codex TUI 슬래시 명령 전체 목록

소스 `tui/src/slash_command.rs` L97-164의 `enum SlashCommand` 도움말 문자열에서 확인(근거: 강). 주요 항목만:

`/config` `/feedback` `/new` `/init` `/compact` `/recap` `/review` `/rename` `/resume` `/archive` `/delete` `/clear` `/fork` `/worktree` `/app` `/quit` `/exit` `/copy` `/export` `/raw` `/tui` `/diff` `/mention` `/skills` `/import` `/hooks` `/daemon` `/rc` `/warnings` `/status` `/cd` `/pwd` `/usage` `/debug-config` `/title` `/statusline` `/theme` `/pets` `/ps` `/stop` `/model` `/presets` `/daybreak` `/ide` `/plan` `/voice` `/goal` `/agents` `/permissions` `/keymap` `/vim` `/experimental` `/memories` `/mcp` `/apps` `/plugins` `/logout`

`codex` 최상위 서브커맨드(근거: 강 — `cli/src/main.rs` L149-248): `agents` `exec` `review` `login` `logout` `mcp` `plugin` `app-server` `remote-control` `app` `completion` `doctor` `sandbox` `debug` `apply` `resume` `queue` `archive` `delete` `unarchive` `fork` `cloud` `exec-server` `features` 등. **`skills` 서브커맨드는 없다.**

---

# 2. Gemini CLI

## A. MCP

### A-1. 서버 추가·목록·상태 확인

CLI 서브커맨드 — 근거: 강, `docs/tools/mcp-server.md` L1143-1316, `docs/cli/cli-reference.md`:

| 명령 | 설명 |
|---|---|
| `gemini mcp add [options] <name> <commandOrUrl> [args...]` | 서버 추가. `<commandOrUrl>`은 stdio면 명령, http/sse면 URL |
| `gemini mcp list` | 설정된 서버와 연결 상태 목록. **플래그 없음** |
| `gemini mcp remove <name>` | 제거. `-s, --scope` |
| `gemini mcp enable <name> [--session]` | 활성화 |
| `gemini mcp disable <name> [--session]` | 비활성화(설정은 유지) |

`gemini mcp add` 플래그 원문:

- `-s, --scope` — 설정 범위(user 또는 project). **기본값 `"project"`**
- `-t, --transport` — `stdio`, `sse`, `http`. 기본값 `"stdio"`
- `-e, --env` — 환경변수 (`-e KEY=value`)
- `-H, --header` — SSE·HTTP 전송용 HTTP 헤더 (`-H "Authorization: Bearer abc123"`)
- `--timeout` — 연결 타임아웃(ms)
- `--trust` — 서버 신뢰(모든 도구 호출 확인 프롬프트 건너뜀)
- `--description` — 서버 설명
- `--include-tools` — 포함할 도구 쉼표 구분 목록
- `--exclude-tools` — 제외할 도구 쉼표 구분 목록

`gemini mcp list` 출력 예시(문서 원문):

```
✓ stdio-server: command: python3 server.py (stdio) - Connected
✓ http-server: https://api.example.com/mcp (http) - Connected
✗ sse-server: https://api.example.com/sse (sse) - Disconnected
```

보안상 **stdio 서버는 현재 폴더가 신뢰된 경우에만** "Connected"로 표시된다. 신뢰되지 않으면 "Disconnected". `gemini trust`로 폴더를 신뢰한다. 근거: 강

대화형 `/mcp` 서브커맨드 — 근거: 강, `docs/reference/commands.md` L239-264:

| 서브커맨드 | 설명 |
|---|---|
| `list` (별칭 `ls`, `nodesc`, `nodescription`) | 서버와 도구 목록 (**인자 없을 때 기본 동작**) |
| `desc` (별칭 `description`) | 설명까지 포함해 목록 |
| `schema` | 설명 + 스키마까지 포함해 목록 |
| `auth [<server-name>]` | OAuth 로그인 |
| `enable <name>` / `disable <name>` | 서버 활성/비활성 |
| `reload` (별칭 `refresh`) | 전체 재시작 후 도구 재탐색 |

별칭은 소스에서 교차 확인: [`packages/cli/src/ui/commands/mcpCommand.ts`](https://github.com/google-gemini/gemini-cli/blob/v0.71.1/packages/cli/src/ui/commands/mcpCommand.ts) L322, L331, L349 (근거: 강)

`/mcp`가 보여 주는 것(문서 원문 기준, 강):

- 서버 목록
- 연결 상태 — `CONNECTED`, `CONNECTING`, `DISCONNECTED`(비활성 서버는 "Disabled")
- 서버 상세(민감 정보 제외한 설정 요약: Command, Working Directory, Timeout)
- 서버별 도구 목록
- **Tools / Prompts / Resources 세 섹션**
- 전체 Discovery 상태(`Discovery State: COMPLETED`)

문서의 `/mcp` 출력 예시에는 이모지 상태 표시가 들어 있다(`📡 pythonTools (CONNECTED)` 등). 근거: 강 — `docs/tools/mcp-server.md` L812-832

시작 시 MCP 연결 오류는 기본적으로 조용하고, 문제가 있으면 한 줄 힌트만 뜬다: `"MCP issues detected. Run /mcp list for status."` 근거: 강

### A-2. 설정 파일

파일 형식: **JSON**(`settings.json`). MCP는 최상위 `mcpServers` 객체, 전역 규칙은 `mcp` 객체.

범위와 우선순위(낮은 쪽 → 높은 쪽) — 근거: 강, `docs/reference/configuration.md` L35-62:

1. 시스템 기본값: `/etc/gemini-cli/system-defaults.json` (Linux) / `C:\ProgramData\gemini-cli\system-defaults.json` (Windows) / `/Library/Application Support/GeminiCli/system-defaults.json` (macOS). `GEMINI_CLI_SYSTEM_DEFAULTS_PATH`로 덮어쓰기 가능
2. 사용자: `~/.gemini/settings.json`
3. 프로젝트: `<프로젝트 루트>/.gemini/settings.json`
4. 시스템 오버라이드: `/etc/gemini-cli/settings.json` / `C:\ProgramData\gemini-cli\settings.json` / `/Library/Application Support/GeminiCli/settings.json`. `GEMINI_CLI_SYSTEM_SETTINGS_PATH`로 덮어쓰기 가능. **모든 것보다 우선**(기업 관리자용)

JSON 스키마도 제공된다: 저장소의 `schemas/settings.schema.json`. 근거: 강

전송 방식별 키 — `mcpServers.<serverName>` 아래, 셋 중 **하나는 필수**:

| 전송 | 키 |
|---|---|
| **stdio** | `command` |
| **SSE** | `url` (예: `"http://localhost:8080/sse"`) |
| **Streamable HTTP** | `httpUrl` |

선택 키: `args`, `headers`(`url`/`httpUrl`용 커스텀 HTTP 헤더), `env`, `cwd`, `timeout`(ms, 기본 600,000 = 10분), `trust`(기본 `false`), `includeTools`, `excludeTools`, `targetAudience`, `targetServiceAccount`.
근거: 강 — `docs/tools/mcp-server.md` L152-190

전역 `mcp` 객체: `mcp.serverCommand`, `mcp.allowed`(서버 이름 허용 목록), `mcp.excluded`(제외 목록). 근거: 강 — 같은 문서 L103-124

`env` 블록은 환경변수 확장을 지원한다: `$VAR_NAME` / `${VAR_NAME}`(전 플랫폼), `%VAR_NAME%`(Windows 전용). 근거: 강

서버 활성/비활성 상태는 설정 파일이 아니라 **`~/.gemini/mcp-server-enablement.json`**에 저장된다. 근거: 강 — 같은 문서 L1311-1313

### A-3. 인증

- OAuth 2.0 지원: **있음**. SSE와 HTTP 전송 대상. 근거: 강 — `docs/tools/mcp-server.md` L271-276
- 자동 발견: OAuth 설정을 생략하면 CLI가 401 응답 감지 → 서버 메타데이터에서 엔드포인트 발견 → 지원 시 동적 클라이언트 등록(DCR) → 토큰 관리까지 처리. 근거: 강
- 로그인 명령: **`/mcp auth`** (인자 없으면 OAuth 가능한 서버 목록), **`/mcp auth <server-name>`**(해당 서버 인증). 토큰 만료 시 같은 명령으로 재인증. 근거: 강 — 같은 문서 L400-413
- **브라우저 없는 환경: 대응 없음.** 문서가 명시적으로 동작하지 않는 환경을 열거한다(원문):
  - `"Headless environments without browser access"`
  - `"Remote SSH sessions without X11 forwarding"`
  - `"Containerized environments without browser support"`

  리다이렉트는 `http://localhost:<random-port>/oauth/callback`에서 받아야 한다(`redirectUri`로 특정 포트 지정 가능). 근거: 강 — 같은 문서 L310-323
  → Codex의 `--no-browser` 같은 수동 코드 붙여넣기 경로는 **자료에 없음**.
- OAuth 설정 키(`mcpServers.<name>.oauth` 류): `enabled`, `clientId`, `clientSecret`, `authorizationUrl`, `issuer`, `authorizationResponseIssParameterSupported`, `tokenUrl`, `scopes`, `redirectUri`, `tokenParamName`, `audiences`, `allowPrivateNetwork`. RFC 9207의 `iss` 파라미터를 검증한다. 근거: 강 — 같은 문서 L325-441
- 토큰 저장 위치: **`~/.gemini/mcp-oauth-tokens.json`**. 자동 갱신·검증·정리. 근거: 강 — 같은 문서 L443-450
- Bearer 토큰·헤더: 전용 키는 없고 **`headers` 객체에 직접** 쓴다. CLI에서는 `-H "Authorization: Bearer abc123"`. 근거: 강
- `authProviderType`: `dynamic_discovery`(기본), `google_credentials`(Google ADC), `service_account_impersonation`(IAP 보호 서비스용). 근거: 강 — 같은 문서 L452-499

### A-4. 도구 승인

사용자가 화면에서 보는 것 — 확인 대화상자의 선택지(문서 원문, 근거: 강, `docs/tools/mcp-server.md` L757-765):

- **Proceed once** — 이번만 실행
- **Always allow this tool** — 도구 단위 허용 목록(`serverName.toolName`)에 추가
- **Always allow this server** — 서버 단위 허용 목록(`serverName`)에 추가
- **Cancel** — 중단

즉 **매번 묻기가 기본이고, 그 자리에서 허용 목록에 넣을 수 있다.**

관련 설정 키:

- `trust`(서버별, 기본 `false`) — `true`면 그 서버의 모든 도구 확인을 건너뛴다. 근거: 강
- `includeTools` / `excludeTools`(서버별) — `excludeTools`가 `includeTools`보다 우선. 근거: 강
- CLI 플래그 `--approval-mode` — `default`, `auto_edit`, `yolo`, `plan`. 근거: 강 — `docs/cli/cli-reference.md`
- `--allowed-tools`는 **deprecated**이고 Policy Engine(`docs/reference/policy-engine.md`, `/policies` 명령)으로 대체. 근거: 강 — 같은 문서
- 대화형으로는 `/permissions`, `/policies`. 근거: 강 — `docs/reference/commands.md`
- 확장 매니페스트에서는 MCP 서버의 `trust`만 **지원하지 않는다**(나머지 옵션은 지원). 근거: 강 — `docs/extensions/reference.md` L152-156

### A-5. MCP resources

**있다. `@` 멘션으로 붙인다.**

- 문서 원문: `"You can use the same @ syntax already known for referencing local files"` → `@server://resource/path`
- resource URI가 **자동완성 메뉴에 파일 경로와 함께** 나타난다. 메시지를 보내면 CLI가 `resources/read`를 호출해 내용을 대화에 삽입한다.
- `/mcp`는 연결된 서버별로 **Resources 섹션**을 Tools·Prompts와 나란히 보여 준다.
- 근거: 강 — `docs/tools/mcp-server.md` L63-88

모델이 쓰는 도구도 별도로 있다 — 근거: 강, `docs/tools/mcp-resources.md`:

| 도구 이름 | 표시 이름 | 인자 | 승인 |
|---|---|---|---|
| `list_mcp_resources` | List MCP Resources | `serverName`(선택) | 없음(읽기 전용) |
| `read_mcp_resource` | Read MCP Resource | `uri`(필수) | 없음(읽기 전용) |

### A-6. MCP prompts

**있다. 슬래시 명령으로 노출된다.**

- 표기 형식: prompt 이름이 그대로 슬래시 명령이 된다. 네임스페이스 접두사 없음.
- 인자 전달 두 가지(문서 원문 예시):
  - 이름 지정: `/poem-writer --title="Gemini CLI" --mood="reverent"`
  - 위치 인자: `/poem-writer "Gemini CLI" reverent`
- 실행 시 CLI가 서버의 `prompts/get`을 호출하고, 인자 치환은 **서버 책임**이다. 돌아온 최종 프롬프트 텍스트를 모델에 보낸다.
- `/commands reload`가 MCP prompts까지 다시 읽는다. 근거: 강 — `docs/reference/commands.md` L112-127
- 근거: 강 — `docs/tools/mcp-server.md` L1065-1141

## B. Skills

### B-1. 목록 보기

- 대화형: `/skills list` — 발견된 skill과 활성/비활성 상태. `/skills list all`로 내장 skill 포함, `/skills list nodesc`로 설명 숨김
- 터미널: `gemini skills list`, `gemini skills list --all`
- 근거: 강 — `docs/cli/skills.md`, `docs/cli/using-agent-skills.md`, `docs/cli/cli-reference.md`

`/skills` 서브커맨드 전체(소스 확인, 근거: 강 — [`packages/cli/src/ui/commands/skillsCommand.ts`](https://github.com/google-gemini/gemini-cli/blob/v0.71.1/packages/cli/src/ui/commands/skillsCommand.ts) L366-404):

`list`, `link`, `disable`, `enable`, `reload`(= `refresh`)

| 명령 | 비고 |
|---|---|
| `/skills list [all] [nodesc]` | |
| `/skills link <path> [--scope user\|workspace]` | 개발 중 skill을 즉시 사용 |
| `/skills disable <name>` | 기본 범위 `user`. `--scope workspace`로 변경 |
| `/skills enable <name>` | 같음 |
| `/skills reload` (= `/skills refresh`) | 재시작 없이 재탐색 |

### B-2. 사용자가 직접 부를 수 있는가

**직접 부를 수 없다. 모델 자동 호출만이다.**

- skill 활성화는 `activate_skill` 도구로 이루어지고, 문서 원문이 명시한다: `"The activate_skill tool is used exclusively by the Gemini agent. You cannot invoke this tool manually."` 근거: 강 — `docs/tools/activate-skill.md`
- `/skills`에는 실행용 서브커맨드가 없다(위 목록이 전부). 근거: 강(소스 전수 확인)
- 사용자가 화면에서 보는 것은 **활성화 동의 프롬프트**다. 문서 원문 기준으로 skill의 **이름, 목적, 접근하게 될 디렉터리 경로**를 보여 주고, 승인하면 ① `SKILL.md` 본문과 폴더 구조가 대화 이력에 추가되고 ② 그 skill 디렉터리가 에이전트의 허용 파일 경로에 추가된다. 매 세션 트리거마다 묻는다. 근거: 강 — `docs/cli/skills.md`, `docs/cli/using-agent-skills.md`
- Codex의 `$` 멘션에 해당하는 것은 **없음**(자료에 없음 / 소스에도 skill 멘션 토큰 없음).

### B-3. 설치·공유 방식

세 경로 모두 있다 — 근거: 강, `docs/cli/skills.md`, `docs/cli/using-agent-skills.md`, `docs/cli/cli-reference.md`:

| 명령 | 설명 |
|---|---|
| `gemini skills install <source>` | Git 저장소, 로컬 디렉터리, 로컬 `.skill` 패키지에서 설치 |
| `gemini skills link <path>` | 로컬 디렉터리를 심볼릭 링크로 연결(개발용) |
| `gemini skills uninstall <name>` | 제거 |
| `gemini skills enable <name>` / `disable <name>` | 개별 토글. `--all` 지원 |

옵션: `--scope`(`user` 전역 기본 / `workspace` 프로젝트), `--path`(Git 저장소 내 하위 디렉터리), `--consent`(보안 확인 프롬프트 건너뛰기).

마켓플레이스 성격의 배포는 **확장(extension) 쪽**에 있다: [Gemini CLI extension gallery](https://geminicli.com/extensions/browse/), `/extensions explore`가 브라우저로 연다. 확장이 skill을 번들할 수 있다. 근거: 강 — `docs/extensions/index.md`, `docs/reference/commands.md`

보안: 원격 URL 설치 시 출처 확인(installation consent), 세션 중 트리거 시 활성화 확인(activation consent). 2단 동의. 근거: 강

### B-4. 설치·설정 경로

발견 계층(낮은 우선순위 → 높은 우선순위) — 근거: 강, `docs/cli/skills.md` + 소스 [`packages/core/src/skills/skillManager.ts`](https://github.com/google-gemini/gemini-cli/blob/v0.71.1/packages/core/src/skills/skillManager.ts) L60-100:

1. **Built-in** — Gemini CLI에 포함된 skill
2. **Extension** — 설치된 확장에 번들된 skill (`<extension>/skills/`)
3. **User** — `~/.gemini/skills/` 또는 별칭 `~/.agents/skills/`
4. **Workspace** — `.gemini/skills/` 또는 별칭 `.agents/skills/`

같은 티어 안에서는 **`.agents/skills/`가 `.gemini/skills/`보다 우선**한다. 이름이 겹치면 더 높은 티어가 이긴다. 근거: 강

워크스페이스 skill은 **폴더가 신뢰되지 않으면 로드되지 않는다**(소스 로그 원문: `"Workspace skills disabled because folder is not trusted."`). 근거: 강 — `skillManager.ts` L84-90

settings.json 키 — 근거: 강, `docs/reference/configuration.md` L2287-2298:

- `skills.enabled` (boolean, 기본 `true`, 재시작 필요)
- `skills.disabled` (array, 기본 `[]`, 재시작 필요)
- `admin.skills.enabled` (boolean) — 관리자용

### B-5. agentskills.io 스펙 준수 / 타 하니스 디렉터리

- **명시적으로 준수를 선언한다.** 문서 원문: `"Based on the Agent Skills open standard, a \"skill\" is a self-contained directory that packages instructions and assets into a discoverable capability."` 링크가 `https://agentskills.io`를 가리킨다. 근거: 강 — `docs/cli/skills.md`
- 형식: `SKILL.md` + YAML frontmatter의 `name`·`description`. 선택 리소스 디렉터리 `scripts/`, `references/`, `assets/`. 근거: 강 — `docs/cli/creating-skills.md`
- `.agents/skills/` 별칭의 의도를 문서가 직접 밝힌다: `"The .agents/skills/ alias provides an interoperable path for managing agent-specific expertise that remains compatible across different AI tools."` 근거: 강
- **`.claude/skills`는 읽지 않는다.** `packages/` 전체에서 `.claude` 참조는 **hooks 마이그레이션 한 곳뿐**이고(`packages/cli/src/commands/hooks/migrate.ts`, `.claude/settings.json` / `settings.local.json`을 읽어 변환), skill 디렉터리 참조는 0건. 근거: 강(소스 전수 확인)
  → 교차 호환 경로는 `.agents/skills`이고, Claude Code 자산 중 가져오는 것은 **hooks 설정만**이다.

## C. 커스텀 슬래시 명령·플러그인·확장

### C-1. 사용자가 파일로 명령을 정의하는 방법

**있다. 가장 정비된 형태다.** 근거: 강 — `docs/cli/custom-commands.md`

경로와 우선순위:

1. **사용자(전역)**: `~/.gemini/commands/`
2. **프로젝트(로컬)**: `<프로젝트 루트>/.gemini/commands/`

이름이 겹치면 **프로젝트 명령이 항상 이긴다**.

파일 형식: **TOML (v1)**, 확장자 `.toml`

| 필드 | 필수 | 설명 |
|---|---|---|
| `prompt` | 필수 | 모델에 보낼 프롬프트. 여러 줄 가능 |
| `description` | 선택 | `/help` 메뉴에 표시되는 한 줄 설명. 생략하면 파일명에서 자동 생성 |

이름 짓기와 네임스페이스 — 경로 구분자가 콜론으로 바뀐다:

- `~/.gemini/commands/test.toml` → `/test`
- `<project>/.gemini/commands/git/commit.toml` → `/git:commit`

인자 전달 문법:

| 문법 | 동작 |
|---|---|
| `{{args}}` (본문 안) | 사용자가 명령 뒤에 입력한 텍스트를 **그대로** 치환 |
| `{{args}}` (`!{...}` 블록 안) | **셸 이스케이프 후** 치환(명령 주입 방지) |
| `{{args}}` 없음 | 인자를 주면 입력한 전체 명령을 프롬프트 끝에 빈 줄 둘 뒤로 덧붙인다. 인자가 없으면 프롬프트를 그대로 전송 |
| `!{...}` | 셸 명령 실행 후 출력 삽입. 실행 전 **확인 대화상자**가 뜨고, 최종 해석된 명령을 보여 준다. 실패 시 stderr + `[Shell command exited with code 1]` 형태 상태줄이 삽입된다. 중괄호 균형이 맞아야 한다 |
| `@{...}` | 파일 내용 또는 디렉터리 목록 삽입. 이미지·PDF·오디오·비디오는 멀티모달 입력으로 인코딩. `.gitignore`·`.geminiignore` 반영. 워크스페이스 내 절대 경로 허용 |

처리 순서: `@{...}` → `!{...}` → `{{args}}`. 근거: 강

관리 명령: `/commands list`(사용자·프로젝트·활성 확장 모든 출처), `/commands reload`(사용자·프로젝트 + **MCP prompts** + 확장을 재시작 없이 재적재). 근거: 강 — `docs/reference/commands.md` L112-127

### C-2. 플러그인·확장 체계

**있다. 이름은 "extension"이다.**

문서 첫 줄 원문: `"Gemini CLI extensions package prompts, MCP servers, custom commands, themes, hooks, sub-agents, and agent skills into a familiar and user-friendly format."` 근거: 강 — `docs/extensions/index.md`

확장이 기여할 수 있는 것 — 근거: 강, `docs/extensions/reference.md`:

| 기여 항목 | 방법 |
|---|---|
| MCP 서버 | `gemini-extension.json`의 `mcpServers` 맵. `trust`만 미지원. `${extensionPath}` 변수 사용 권장. settings.json에 같은 이름이 있으면 settings.json이 우선 |
| 커스텀 명령 | `commands/` 하위 디렉터리에 TOML. `commands/deploy.toml` → `/deploy`, `commands/gcs/sync.toml` → `/gcs:sync` |
| Agent skills | `skills/` 디렉터리. `skills/security-audit/SKILL.md` → `security-audit` skill |
| Hooks | **`hooks/hooks.json`** (매니페스트가 아닌 별도 파일) |
| Sub-agents | `agents/` 디렉터리의 `.md` 파일 (preview 기능) |
| 컨텍스트 파일 | `contextFileName`(기본 `GEMINI.md`) |
| 테마 | `docs/extensions/reference.md` "Themes" 절 |
| Policy Engine 규칙 | 같은 문서 "Policy Engine" 절 |
| 도구 제외 | `excludeTools` 배열. `"excludeTools": ["run_shell_command(rm -rf)"]`처럼 명령 단위 제한 가능 |
| 플래닝 디렉터리 | `plan.directory`(기본 `~/.gemini/tmp/<project>/<session-id>/plans/`) |

매니페스트 파일: **`gemini-extension.json`** (확장 루트). 필드: `name`, `version`, `description`, `migratedTo`, `mcpServers`, `contextFileName`, `excludeTools`, `plan`. 근거: 강

설치 위치: **`<home>/.gemini/extensions`**. 근거: 강 — `docs/extensions/reference.md` L104-107

변수 치환(`gemini-extension.json`과 `hooks/hooks.json`에서): `${extensionPath}`, `${workspacePath}`, `${/}`(플랫폼별 경로 구분자). 근거: 강

터미널 명령 — 근거: 강:

| 명령 | 플래그 |
|---|---|
| `gemini extensions install <source>` | `--ref <ref>`, `--auto-update`, `--pre-release`, `--consent`, `--skip-settings` |
| `gemini extensions uninstall <name...>` | 여러 개 동시 |
| `gemini extensions disable <name>` | `--scope <user\|workspace>` |
| `gemini extensions enable <name>` | `--scope <user\|workspace>` |
| `gemini extensions update <name>` / `update --all` | |
| `gemini extensions new <path> [template]` | 템플릿 예: `mcp-server`, `context`, `custom-commands` |
| `gemini extensions link <path>` | 심볼릭 링크(개발용) |
| `gemini extensions list` | |
| `gemini extensions validate <path>` | 구조 검증 (`cli-reference.md`) |

대화형 `/extensions` 서브커맨드 — 소스에서 전수 확인(근거: 강 — [`packages/cli/src/ui/commands/extensionsCommand.ts`](https://github.com/google-gemini/gemini-cli/blob/v0.71.1/packages/cli/src/ui/commands/extensionsCommand.ts) L788-900):

`list`, `update`, `disable`, `enable`, `install`, `link`, `uninstall`(별칭 `delete`), `explore`, `reload`(별칭 `restart`), `config`

> 문서 불일치 주의: `docs/extensions/reference.md` L11-14는 `"commands like gemini extensions install are not supported within the CLI's interactive mode"`라고 적지만, **태그 `v0.71.1` 소스에는 `/extensions install`과 `/extensions uninstall`이 실제로 등록되어 있다**(위 링크). 문서 쪽 기술이 낡은 것으로 보인다. 근거: 강(소스) vs 강(문서) — 소스를 우선 취함.
>
> 다만 "모든 관리 조작(슬래시 명령 업데이트 포함)은 CLI 세션 재시작 후에야 적용된다"는 기술은 유효하며, 그 때문에 `/extensions reload`가 별도로 존재한다. 근거: 중
>
> 설치 시 확장을 **복사**한다. 원본 변경을 받으려면 `gemini extensions update`를 실행해야 한다. GitHub 설치에는 `git`이 필요하다. 근거: 강

충돌 해소: 확장 명령이 **가장 낮은 우선순위**다. 사용자·프로젝트 명령과 이름이 겹치면 확장 이름을 **점(`.`)으로** 접두한다(예: `/gcp.deploy`). 근거: 강 — `docs/extensions/reference.md` L346-351

### C-3. 커스텀 명령과 skill이 같은 체계인가

**따로다.** 서로 다른 파일 형식, 다른 디렉터리, 다른 관리 명령, 다른 호출 방식이다.

| | 커스텀 명령 | Agent Skill |
|---|---|---|
| 형식 | `*.toml` (`prompt` 필수) | `SKILL.md` + YAML frontmatter |
| 경로 | `~/.gemini/commands/`, `.gemini/commands/` | `~/.gemini/skills/`(`~/.agents/skills/`), `.gemini/skills/`(`.agents/skills/`) |
| 호출 | 사용자가 `/name` 입력 | 모델이 `activate_skill` 호출 + 사용자 동의 |
| 관리 | `/commands list`, `/commands reload` | `/skills ...`, `gemini skills ...` |
| 네임스페이스 | 디렉터리 → `:` 구분 | 없음(이름 충돌은 티어 우선순위로 해소) |

근거: 강(모든 행이 위 문서에서 직접 확인됨)

둘을 묶는 상위 단위가 **확장(extension)**이다. 하나의 확장이 `commands/`와 `skills/`를 동시에 담을 수 있다. 근거: 강

---

# 3. 두 하니스의 차이점 요약 (해석)

아래는 위 사실들을 바탕으로 한 **나의 해석**이다. 사실 기술이 아니라 발표용 대비 관점이다.

### 3-1. 설정 파일: TOML 단일 레이어 스택 vs JSON 4단 레이어

Codex는 `config.toml` 하나를 7단 레이어로 겹친다(CLI 플래그 → 프로젝트 `.codex/config.toml` → 프로필 → 사용자 `~/.codex/config.toml` → 클라우드 → 시스템 → 기본값). 특히 **프로젝트 config를 루트부터 현재 디렉터리까지 읽고 가장 가까운 것이 이기는** 모델이라, 모노레포에서 하위 디렉터리별 설정이 자연스럽다.

Gemini는 `settings.json` 4단(시스템 기본값 → 사용자 → 프로젝트 → 시스템 오버라이드)이고, **시스템 오버라이드가 최상위**다. 기업 관리자가 사용자 설정을 덮어쓰는 시나리오를 더 또렷하게 설계했다. JSON 스키마도 저장소에 공개해 에디터 자동완성이 된다.

둘 다 "신뢰된 폴더" 개념으로 프로젝트 범위 설정을 게이트한다.

### 3-2. MCP 전송: Codex는 SSE를 버렸고 Gemini는 셋 다 받는다

Codex는 **stdio + Streamable HTTP 둘뿐**이다(소스의 `enum McpServerTransportConfig`에 SSE 변이 자체가 없다). Gemini는 **stdio(`command`) + SSE(`url`) + Streamable HTTP(`httpUrl`)** 셋을 키 이름으로 구분한다. `gemini mcp add --transport sse`도 있다.

사용자 관점 함의: 레거시 SSE 서버를 붙여야 하면 Gemini가 바로 되고 Codex는 안 된다.

### 3-3. MCP "삼형제" 커버리지가 정반대로 갈린다

| | Codex | Gemini |
|---|---|---|
| Tools | O | O |
| **Resources** | **사용자 UI 없음** (멘션 항목에 resource 없음, 모델 도구도 없음) | **`@server://resource/path` 멘션 + 자동완성 + `/mcp` Resources 섹션 + `list_mcp_resources`/`read_mcp_resource` 도구** |
| **Prompts** | **지원 없음** (`prompts/list` 호출 코드 자체가 없음) | **prompt 이름이 그대로 슬래시 명령. `--key=value`와 위치 인자 모두 지원** |

이게 둘의 가장 큰 사용자 체감 차이다. **Gemini CLI는 MCP 스펙을 거의 전면 구현**하고, **Codex는 tools 하나에 집중**한 뒤 나머지 확장성을 자체 plugin/skill 체계로 돌렸다. 발표에서 "MCP 표준 준수도"와 "자체 생태계 투자" 사이의 선택으로 대비시킬 수 있는 지점이다.

### 3-4. 인증: Codex는 헤드리스를 챙기고 Gemini는 브라우저를 요구한다

Codex: `codex mcp login <name> --no-browser` → URL 출력 → 수동으로 리다이렉트 URL 붙여넣기. SSH·컨테이너에서 쓸 수 있다. 토큰은 config에 직접 쓰지 않고 `bearer_token_env_var`, `env_http_headers`, `http_headers_helper`(헤더 JSON을 출력하는 로컬 명령)로 **비밀값을 파일 밖에** 둔다.

Gemini: 로컬 브라우저와 `http://localhost:<random-port>/oauth/callback` 수신이 **필수**이고, 문서가 헤드리스·X11 없는 SSH·컨테이너에서 동작하지 않는다고 못 박는다. 반면 **Google ADC와 서비스 계정 가장(`service_account_impersonation`)**을 지원해 GCP/IAP 환경에서는 Codex보다 강하다.

즉 "원격 터미널 친화성"은 Codex, "GCP 통합"은 Gemini다.

### 3-5. 도구 승인: 설정 중심 vs 대화상자 중심

Codex는 `default_tools_approval_mode`(`auto`/`prompt`/`writes`/`approve`) + `enabled_tools`/`disabled_tools` + 도구별 `approval_mode`로 **설정 파일에서 선언**하는 성격이 강하고, 기본값이 `auto`다.

Gemini는 **매번 대화상자**가 기본이고 그 자리에서 "Always allow this tool / Always allow this server"로 허용 목록을 키운다. 선언적 통제는 Policy Engine으로 분리했다(`--allowed-tools`는 deprecated).

전자는 "미리 정해 두고 조용히 돌린다", 후자는 "그때그때 보여 주고 쌓아 간다"에 가깝다.

### 3-6. Skill 호출: `$` 멘션으로 직접 부르기 vs 모델만 활성화

이것도 큰 차이다.

- Codex: 사용자가 `$skill-name`으로 **직접 부를 수 있고** `/skills` 선택기도 있다. 암시적 호출은 `allow_implicit_invocation`으로 끌 수 있다.
- Gemini: `activate_skill`은 **에이전트 전용**이고 문서가 수동 호출 불가를 명시한다. 사용자가 보는 건 활성화 동의 프롬프트(이름·목적·접근할 디렉터리)다. 대신 **활성화할 때마다 묻는** 동의 모델이어서 "무엇이 왜 들어왔는지"가 더 투명하다.

Codex는 skill을 "슬래시 명령의 후계자"로 쓰고(그래서 직접 호출이 필수), Gemini는 skill을 "모델이 꺼내 쓰는 전문성"으로만 쓴다. 용도 정의 자체가 다르다.

### 3-7. Skill 표준: Gemini는 agentskills.io를 명시, Codex는 모양만 같다

Gemini 문서는 `https://agentskills.io`를 직접 링크하며 "Agent Skills open standard 기반"을 선언하고, `.agents/skills/` 별칭의 목적을 "다른 AI 도구와의 호환"이라고 적는다.

Codex도 `.agents/skills`와 `SKILL.md`(`name`+`description`)를 쓰므로 **형식은 사실상 동일**하지만, 공식 문서에서 agentskills.io 준수를 선언하지는 않는다. 대신 자체 확장으로 `agents/openai.yaml`(`interface`/`policy`/`dependencies`)을 얹었다.

**둘 다 `.claude/skills`는 읽지 않는다.** 교차 호환의 실제 접점은 `.agents/skills`다.

### 3-8. 타 하니스 호환: Codex가 훨씬 적극적이다

Codex는 **플러그인 레이어에서** Claude Code와 Cursor를 직접 받아들인다:

- 매니페스트 탐색: `plugin.json`(agent-plugins.org 스키마) → `.codex-plugin/plugin.json` → `.claude-plugin/plugin.json` → `.cursor-plugin/plugin.json`
- 마켓플레이스: `.agents/plugins/marketplace.json`, `.agents/plugins/api_marketplace.json`, `.claude-plugin/marketplace.json`, `.cursor-plugin/marketplace.json`
- `/import`로 Claude Code의 설정·프로젝트·최근 대화를 가져오고, Claude Code 커스텀 명령은 **skill로 변환**한다(`source-command` 접두사, `$ARGUMENTS` 템플릿 인식)

Gemini가 Claude Code 자산에서 가져오는 것은 **hooks 설정 마이그레이션 하나뿐**이다(`.claude/settings.json`).

### 3-9. 커스텀 슬래시 명령: Gemini가 압도적으로 풍부하고, Codex는 이 길을 접었다

Gemini의 TOML 커스텀 명령은 네임스페이스(`/git:commit`), `{{args}}` 원문/이스케이프 이중 치환, `!{...}` 셸 실행 + 확인 대화상자, `@{...}` 파일·멀티모달 삽입까지 갖춘 **작은 템플릿 언어**다. `/commands reload`로 재시작 없이 반영된다.

Codex는 이 기능(`~/.codex/prompts/*.md` + `$1`~`$9`/`$ARGUMENTS`)을 **deprecated 처리**했고, 더 나아가 **태그 `rust-v0.173.0` 소스에서는 해당 로더를 찾지 못했다**. 남은 것은 ① skill ② `/presets`(config.toml의 `[tui.quick_dials]`에 `input`/`label`로 저장하는 번호 슬롯)다. 파일로 버전 관리하며 팀과 공유하는 용도로는 Gemini가 훨씬 낫고, Codex는 그 역할을 skill(저장소에 커밋 가능)로 옮겼다.

> 이 항목은 발표에서 조심할 지점이다. Codex 공식 문서에는 custom prompts 페이지가 아직 남아 있어 "있다"고 말하기 쉽지만, deprecated 표기 + 소스에 로더 부재를 함께 보면 **사실상 걷힌 기능**으로 보는 편이 맞다. (로더 부재는 grep 전수 확인이라 강, "동작하지 않는다"는 결론은 실행 검증을 하지 않았으므로 중)

### 3-10. 확장 번들의 범위: 거의 같은 곳으로 수렴했다

| 기여 가능 항목 | Codex plugin | Gemini extension |
|---|---|---|
| Skills | O | O (`skills/`) |
| MCP 서버 | O | O (`mcpServers`, `trust` 제외) |
| Hooks | O | O (`hooks/hooks.json`) |
| 커스텀 명령 | 자료에 없음 (커스텀 명령 자체가 걷혔으므로) | O (`commands/*.toml`) |
| Sub-agents | 별도 `/agents`·`/subagents` 체계 | O (`agents/*.md`, preview) |
| 테마 | 별도 `/theme` | O |
| 앱/커넥터 | O | 자료에 없음 |
| 브라우저 확장 | 중(문서 언급) | 자료에 없음 |

둘 다 "skill + MCP + hooks를 한 번에 설치하는 번들"로 수렴했다. 다른 점:

- **배포 모델**: Codex는 ChatGPT와 공유하는 universal plugin directory + 마켓플레이스 탭(계정 로그인과 엮인다. API 키 로그인에서는 일부 플러그인이 OAuth 제약으로 못 쓰인다). Gemini는 GitHub URL / 로컬 경로 직접 설치 + 공개 갤러리로, **계정에 묶이지 않는다**.
- **CLI 노출**: Gemini는 `gemini extensions {install,uninstall,enable,disable,update,new,link,list,validate}`를 문서에 전부 적어 두었다. Codex의 `codex plugin {add,list,remove,marketplace}`는 소스에만 있고 공식 문서에 안 나온다 — 현재 Codex는 **TUI `/plugins` 브라우저를 1차 경로로 밀고 있다**는 신호로 읽힌다.
- **적용 시점**: 둘 다 설치 후 새 세션/재시작이 필요하다. Gemini는 `/extensions restart`와 `/commands reload`, `/skills reload`, `/mcp reload`처럼 **부분 재적재 명령을 잘게 제공**한다. Codex는 그런 reload 명령이 보이지 않는다.

### 3-11. 한 줄 정리

- **Gemini CLI** = MCP 스펙 전면 구현(tools/resources/prompts) + 파일 기반 커스텀 명령이 강력 + 확장 체계를 CLI로 투명하게 노출. 다만 OAuth는 브라우저 필수. 커스텀 명령과 skill은 끝까지 별개 체계.
- **Codex CLI** = MCP는 tools에 집중(SSE·resources·prompts 없음)하되 헤드리스 OAuth와 비밀값 분리에 공들였고, 커스텀 명령을 접어 **skill 하나로 수렴**시키는 중. 타 하니스(Claude Code·Cursor) 플러그인 호환과 `/import`가 두드러진다. 사용자가 `$`로 skill을 직접 부른다.
