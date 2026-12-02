# Claude Code — 사용자 관점 MCP·Skills·명령·플러그인 (직접 확인)

- 근거: 공식 문서 code.claude.com/docs/en 의 `mcp.md`, `skills.md`, `plugins.md`, `plugin-marketplaces.md`, `llms.txt`. 2026-12-02에 받음.
- 전부 공식 문서 직접 확인이므로 근거 강도 **강**. 버전 요구가 문서에 적힌 항목은 함께 적었다.
- Claude Code는 비공개 소스다. 내부 구현 경로는 쓰지 않았다.

## A. MCP

| 항목 | 내용 | 근거 |
|---|---|---|
| 추가(원격 HTTP) | `claude mcp add --transport http <name> <url>`. 헤더는 같은 명령에 옵션으로 | mcp.md "Option 1" |
| 추가(SSE) | `claude mcp add --transport sse <name> <url>`. HTTP로 먼저 시도하고 서버가 거부하면 SSE로 자동 전환(v2.1.265+) | mcp.md "Option 2" |
| 추가(stdio) | `claude mcp add [options] <name> -- <command> [args...]`, 환경변수는 `--env KEY=VALUE` | mcp.md "Option 3" |
| 추가(WebSocket) | 있음. OAuth와 `--transport` 플래그는 지원하지 않음 | mcp.md "Option 4" |
| JSON으로 추가 | `claude mcp add-json`. `type`에 `streamable-http`를 `http`의 별칭으로 받음 | mcp.md |
| 목록·상세·삭제 | `claude mcp list`, `claude mcp get <name>`, `claude mcp remove <name> --scope <scope>` | mcp.md |
| 세션 안 UI | `/mcp` 패널. 서버별 상태, 도구 개수, 실패 사유(`Issue:` 행), 서버 끄기 토글, 인증 시작 | mcp.md |
| 상태 표기 | `✘ Failed to connect`, `⊘ Disabled for this project (re-enable via /mcp)`, `not configured`(url 빈 값) 등 | mcp.md |
| 설정 범위 3개 | local(기본, `~/.claude.json`의 프로젝트 항목, 비공유) · project(`.mcp.json`, git으로 공유) · user(`~/.claude.json`, 내 모든 프로젝트) | mcp.md "MCP installation scopes" |
| 주의 | MCP의 "local scope"는 `~/.claude.json`이고, 일반 설정의 local(`.claude/settings.local.json`)과 다른 파일 | mcp.md 주석 |
| 인증 | HTTP 전송에서 OAuth 2.0. `/mcp` 패널 또는 `claude mcp login <name>`. 탐색은 RFC 9728 → RFC 8414 | mcp.md "Authenticate with remote MCP servers" |
| 인증 세부 | DCR과 CIMD 지원. 사전 등록 client id는 `--client-id`·`--callback-port`. scope 고정은 `oauth.scopes`. 탐색 우회는 `authServerMetadataUrl`. token endpoint는 https만(localhost 예외) | mcp.md |
| 인증 제약 | `claude -p`와 Agent SDK 실행에서는 OAuth 흐름을 돌릴 수 없음 — 대화형으로 먼저 로그인해야 함. `headers.Authorization`을 설정하면 OAuth로 넘어가지 않음 | mcp.md |
| 도구 승인 | 일반 권한 체계(permission mode·`/permissions` 규칙)를 그대로 씀. 서버 작성자가 도구에 `_meta["anthropic/requiresUserInteraction"]: true`를 달면 모든 모드에서 매번 프롬프트를 띄우고 "다시 묻지 않기"를 주지 않음 | mcp.md "Require approval for a specific tool" |
| 출력 한도 | 기본 25,000토큰(`MAX_MCP_OUTPUT_TOKENS`), 10,000토큰 넘으면 경고 표시, 50,000자 넘으면 파일로 빼고 경로만 남김. HTTP·SSE 응답 하나가 16 MiB 넘으면 실패 | mcp.md "MCP output limits and warnings" |
| resources | `@` 멘션으로 붙임. 형식 `@server:protocol://resource/path`. `@` 입력 시 파일과 함께 자동완성에 나옴. `claude -p`에서는 평문으로 남음 | mcp.md "Use MCP resources" |
| prompts | 슬래시 명령으로 노출. `/` 메뉴에 `/servername:promptname (MCP)`로 표기되고 `/mcp__servername__promptname`으로도 실행. 인자는 공백 구분 | mcp.md "Use MCP prompts as commands" |
| MCP skills | 서버가 skill도 제공(공개 베타, v2.1.331+). 이름은 `<server>:<skill>`, 예 `/docs:pdf report.pdf`. 커넥터·플러그인 서버는 접두사가 붙음 | mcp.md "Use skills from MCP servers" |
| MCP skill 권한 | auto 모드에서는 분류기가 판단해 프롬프트 없음. Manual·acceptEdits에서는 프롬프트. 규칙 예: `Skill(mcp__docs__*)`를 deny/ask/allow | mcp.md "Approvals for MCP skills" |
| MCP skill 제약 | MCP skill은 `allowed-tools`, `hooks`, `model`, `paths` 등 frontmatter를 무시하고, `!` 명령과 `@` 참조, `${CLAUDE_*}` 치환이 동작하지 않음 | skills.md "Skill features that don't apply" |

## B. Skills

| 항목 | 내용 | 근거 |
|---|---|---|
| **커스텀 명령과 통합** | 공식 문서가 "Custom commands have been merged into skills"라고 명시. `slash-commands.md` 주소가 `skills.md`로 리다이렉트되고, 색인의 skills 페이지 설명이 "Includes custom commands and bundled skills" | skills.md 머리말, llms.txt |
| 구 형식 | `.claude/commands/*.md`는 계속 동작. `name`과 `paths`를 뺀 같은 frontmatter를 지원. 같은 이름이면 skill이 이김 | skills.md |
| 목록 보기 | `/skills`(터미널·VS Code). `/`를 치면 메뉴에 나옴. `/skills`는 bundled skill을 빼고 보여 줌 | skills.md, mcp.md |
| 직접 호출 | `/skill-name`. 이름을 메시지 **맨 앞**에 두면 바로 실행. 평문 뒤에 두면 실행이 아니라 "그 메시지에서의 허용"이 됨 | skills.md "Where you write the skill's name" |
| 호출 주체 제어 | `disable-model-invocation: true`(사용자만) / `user-invocable: false`(모델만). 기본은 둘 다 가능 | skills.md "Control who invokes a skill" |
| 설치 위치 | Enterprise(관리 설정 디렉터리) · Personal `~/.claude/skills/<name>/SKILL.md` · Project `.claude/skills/` · Nested `<subdir>/.claude/skills/` · `--add-dir` 디렉터리 · Plugin `<plugin>/skills/`(이름이 `/plugin-name:skill-name`) · claude.ai 계정 동기화 | skills.md "Choose where skills load" |
| 이름 충돌 | Enterprise > Personal > Project. 같은 이름의 bundled·built-in 명령은 내 skill이 대체(별칭은 유지). added directory의 것은 `/<prefix>:<skill-name>`(v2.1.309+) | skills.md "Resolve skills that share a name" |
| 예약 이름 | `synced`, `anthropic-skills` | skills.md |
| 원격 세션 | Cowork·클라우드 세션은 로컬 `~/.claude/skills/`를 읽지 않고 claude.ai 계정에 활성화된 skill을 세션 시작 때 동기화. 관리 주소는 claude.ai/customize/skills/yours. 데스크톱 예약 작업은 로컬에서 돌아 로컬 skill을 읽음 | skills.md "Use skills in Cowork and cloud sessions" |
| 즉시 반영 | 디렉터리를 감시해 세션 중 편집이 반영됨. 안 되면 `/reload-skills` | skills.md "Edit a skill during a session" |
| 삭제 | 출처별로 다름: 디렉터리 삭제 / 플러그인 비활성 / claude.ai에서 끄기 / `disableBundledSkills`·`skillOverrides` 설정 | skills.md "Remove a skill" |
| 스펙 | `SKILL.md` + YAML frontmatter. agentskills.io 6필드 위에 Claude Code 확장 필드가 많음(`allowed-tools`, `hooks`, `paths`, `context`, `agent`, `disable-model-invocation` 등) | skills.md "Frontmatter reference", analysis-docs 작성표준 §1·§4.2 |
| bundled skills | CLI에 함께 오는 skill들. 문서가 `/doctor`, `/verify`, `/run-skill-generator`, `/simplify`, `/ship`, `/steward` 등을 예로 듦. `/verify`와 `/run-skill-generator`는 작업 결과를 프로젝트 skill 파일로 **기록**함(`.claude/skills/run-<name>/`) | skills.md "Bundled skills" |

## C. 플러그인·마켓플레이스

| 항목 | 내용 | 근거 |
|---|---|---|
| 세션 안 UI | `/plugin` 패널에서 설치·활성·비활성. `/plugin marketplace add <경로 또는 저장소>`, `/plugin install <plugin>@<marketplace>`, `/plugin uninstall ...` | plugins.md, plugin-marketplaces.md |
| CLI | `claude plugin marketplace add`, `claude plugin install <name>@<marketplace>`, `claude plugin list`, `claude plugin details <name>`, `claude plugin validate <path>` | plugin-marketplaces.md |
| 기여 가능한 것 | 명령·skills·agents·hooks·output styles·MCP 서버 정의·LSP 정의·설정 | plugins.md |
| 마켓플레이스 | `.claude-plugin/marketplace.json`. 설치 id는 `<entry-name>@<marketplace>`이고 설정의 `enabledPlugins`에 기록됨. 매니페스트 이름이 skill 접두사가 됨 | plugin-marketplaces.md |
| skill 폴더를 플러그인으로 | 개인·프로젝트 skill 폴더에 `.claude-plugin/plugin.json`을 두면 `<name>@skills-dir` 플러그인으로 로드돼 자체 agents·hooks·MCP 서버를 가질 수 있음(프로젝트에서는 워크스페이스 신뢰 필요) | skills.md "Skill folder as a plugin" |
| 반영 | `.mcp.json`·`agents/`·`output-styles/` 변경은 `/reload-plugins` 필요 | skills.md 주석 |

## 해석 (발표용)

1. **Claude Code는 "커스텀 명령"을 별도 개념으로 두지 않는다.** 문서가 명령을 skills로 합쳤다고 못 박았다. 사용자 입장에서 `/명령`은 전부 skill이고, 차이는 frontmatter 두 필드(`disable-model-invocation`, `user-invocable`)로만 표현된다. 다른 하니스와 비교할 때 이 지점이 가장 크게 갈린다.
2. **같은 `/이름`이 네 곳에서 온다.** 로컬 skill, 플러그인 skill(`/plugin:skill`), MCP prompt(`/server:prompt (MCP)`), MCP skill(`/server:skill`). 사용자는 `/` 메뉴 하나로 보지만 출처마다 권한과 제약이 다르다.
3. **설정 범위가 MCP와 skills에서 서로 다르다.** MCP는 local·project·user 3범위이고 파일이 `~/.claude.json`과 `.mcp.json`으로 갈린다. skills는 enterprise·personal·project·nested·added·plugin·claude.ai 7곳이다. "어디에 두면 누가 보는가"가 두 체계에서 다르게 설계돼 있다.
4. **원격 세션이 로컬 설정을 안 읽는 것이 실무 함정이다.** 개인 skill만 로컬에 둔 사용자는 클라우드 예약 작업에서 "skill 없음"을 본다.
