# Aider / Amp — 사용자 관점 기능 조사

조사일: **2026-12-02**
관점: 사용자가 **화면에서 보고 입력하는 것**(명령 이름, 설정 파일 경로, 설정 키, UI 라벨). 내부 구현 구조는 다루지 않는다.
근거 강도: **강** = 공식 문서 또는 태그 고정 소스에서 직접 확인 / **중** = 간접적으로만 확인 / **약** = 추론.

---

## 0. 조사 대상과 근거 출처

### Aider (공개 소스)

| 항목 | 값 |
|---|---|
| 저장소 | `Aider-AI/aider` |
| 조사 태그 | `v0.86.0` (최신 release, published 2025-08-09) |
| 커밋 SHA | `a4be6ccd87ebaa59b361f3f028d116ce1761b626` |
| 공식 문서 | https://aider.chat/docs — 저장소 `aider/website/docs/` 가 이 사이트의 원본이라 태그 고정 상태로 읽었다 |
| 소스 공개 | 공개 (Apache-2.0) |

저장소 활동 상태(참고): 태그 목록 상위는 `v0.86.3.dev`, `v0.86.2`, `v0.86.2.dev`, `v0.86.1`, `v0.86.1.dev`. `main`의 마지막 커밋은 `5dc9490b` (2026-05-22, "Merge pull request #5173 … add opus-4-5"). 즉 조사일 기준 약 6개월간 새 커밋이 없고, 정식 release는 2025-08-09의 `v0.86.0`이 마지막이다. archived 상태는 아니며 open issue는 2,015개. (근거: `gh api repos/Aider-AI/aider`, `/tags`, `/commits`, `/releases/latest` — **강**)

### Amp (비공개 소스)

| 항목 | 값 |
|---|---|
| 배포 패키지 | `@sourcegraph/amp` → **`@ampcode/cli` 로 이름 변경됨** |
| 이름 변경 | 2026-05-14 공지, 구 이름은 deprecated alias이며 2026-06-15 제거 예정 (https://ampcode.com/news/npm-package-changes) |
| npm latest | `0.0.1796169676-g806283`, published `2026-12-02T00:26:22Z` (`@ampcode/cli`, 버전 1,548개) |
| 구 패키지 | `@sourcegraph/amp` latest 동일 버전 `0.0.1796169676-g806283` (published 2026-12-02T00:26:47Z), 버전 4,785개, description이 `Renamed to @ampcode/cli - see https://ampcode.com/news/npm-package-changes` |
| 공식 문서 | https://ampcode.com/manual, `https://ampcode.com/docs/<섹션>/<페이지>` (마크다운 원문: `https://ampcode.com/docs/markdown/<섹션>/<페이지>`), 색인 `https://ampcode.com/llms.txt`, 설정 스키마 `https://ampcode.com/cli-settings.schema.json`, 릴리스 노트 `https://ampcode.com/news/<slug>` |
| 소스 공개 | **비공개 소스.** 유출 소스·비공식 분석은 쓰지 않았다. npm은 `npm view`로 메타데이터만 확인했고 설치·실행하지 않았다 |

Amp 문서는 각 페이지에 `lastModified`가 붙어 있어 그대로 적는다: `customize/mcp` 2026-11-23, `customize/skills` 2026-10-21, `customize/plugins` 2026-11-25, `customize/agents-md` 2026-11-13, `cli` 2026-09-25, `cli/keybindings` 2026-09-16, `cli/settings` 2026-11-26, `tools` 2026-11-05. (**강**)

---

## 1. Aider

### A. MCP — **없음 (미지원)**

**결론: Aider v0.86.0에는 MCP 지원이 전혀 없다.** (**강**)

무엇을 확인했는지:

| 확인한 대상 | 결과 |
|---|---|
| 전체 트리 `grep -ril "mcp"` (`.git` 제외) | 유일한 히트가 `tests/fixtures/chat-history.md` 이고, 그 줄은 터미널 인라인 이미지의 base64 데이터(우연한 문자열 일치)다 |
| `*.py *.md *.yml *.yaml *.toml *.txt *.json` 에서 `mcp` / `model context protocol` (fixtures 제외) | 히트 0건 |
| `aider/commands.py` (슬래시 명령 정의 파일) | MCP 관련 `cmd_*` 메서드 없음. 전체 명령 42개 중 해당 항목 없음 |
| `aider/args.py` (CLI 옵션 정의) | `--mcp*` 류 옵션 없음 |
| `aider/website/docs/` (= aider.chat/docs 원본) | MCP 문서 페이지 없음. `config/` 하위는 `adv-model-settings.md, aider_conf.md, api-keys.md, dotenv.md, editor.md, model-aliases.md, options.md, reasoning.md` 뿐 |

즉 **설정 파일 경로·최상위 키·전송 방식(stdio/Streamable HTTP/SSE)·OAuth·도구 승인·MCP resources·MCP prompts 모두 해당 없음**이다. A.2~A.6은 전부 "해당 없음".

참고로 Aider는 LLM의 tool/function calling 자체를 범용으로 쓰지 않는다. `aider/coders/`의 `wholefile_func_coder.py`·`editblock_func_coder.py`가 `write_file`·`replace_lines` 같은 **편집 전용 함수 하나**를 쓰는 형태이고, 외부 도구를 모델이 골라 호출하는 구조가 아니다. (**중** — 코드에서 확인했으나 이는 구현 구조에 해당)

**미해결 이슈·논의** (`gh search issues`, `gh api` — **강**)

| 이슈 | 제목 | 상태 | 생성 | 반응/댓글 | 비고 |
|---|---|---|---|---|---|
| #2525 | Please add support for model context protocol from anthropic | **open** | 2024-12-03 | 👍 139 / 댓글 27 | label `enhancement`, 마지막 갱신 2026-09-10. 메인테이너(`paul-gauthier`) 댓글 없음 |
| #3658 | Feature request: Aider as a MCP server to attach to Claude Desktop | open | 2025-03-27 | — | Aider를 MCP **서버**로 노출하자는 반대 방향 요청 |
| #4506 | Add native MCP server and Agent Mode support to Aider CLI (as in AiderDesk) | open | 2025-09-09 | 댓글 3 | 서드파티 AiderDesk를 참조 |
| #5192 | Docs: third-party MCP proxy + runtime audit option (Vaara) for Aider's MCP support threads | open | 2026-05-26 | — | 서드파티 프록시 안내 제안 |

가장 오래되고 호응이 큰 #2525가 2년 넘게 열려 있고 메인테이너 응답이 없다는 점이, 사용자 관점에서 "현재도 미지원, 예정도 공표되지 않음"의 핵심 근거다.

#### 대신 쓰는 것 (사용자 관점)

MCP가 하던 역할(컨텍스트 주입 / 외부 도구 실행)을 Aider는 **사용자가 직접 치는 내장 명령**으로 대체한다. (**강**, `aider/website/docs/usage/commands.md`)

| 용도 | Aider에서 치는 것 |
|---|---|
| 편집 대상 파일 컨텍스트에 넣기 | `/add <파일>` |
| 읽기 전용 참고 자료 넣기 | `/read-only <파일>` (프롬프트 캐싱 대상) |
| 컨텍스트 현황 보기 / 빼기 | `/ls`, `/tokens`, `/drop`, `/reset` |
| 외부 명령 결과 넣기 | `/run <셸명령>` (별칭 `!`), `/test <셸명령>` (종료 코드 0이 아닐 때만 출력 추가) |
| git 조작 | `/git <git명령>`, `/commit`, `/diff`, `/undo` |
| 웹 내용 넣기 | `/web <URL>` (스크래이프 → 마크다운 변환 후 메시지로 전송) |
| 저장소 구조 | `/map`, `/map-refresh` |
| 린트 | `/lint` |

### B. Skills (Agent Skills) — **없음 (미지원)**

**결론: Agent Skills 개념이 전혀 없다.** (**강**)

무엇을 확인했는지:

- 전체 트리에서 `.claude/skills`, `agentskills`, `SKILL.md`, `agent skill` → 히트 0건
- `*.py *.md` 에서 `skill` → 히트는 전부 `benchmark/*.py`와 `aider/website/_posts/*.md`, `docs/benchmarks*.md`의 산문 표현("LLM code editing skill", "Code Editing Skill" 등 벤치마크 제목)이다. 기능으로서의 skill은 없다
- 따라서 목록 보기·직접 호출·슬래시 노출·설치·공유·설치 경로·agentskills.io 스펙 준수 — 전부 해당 없음

관련 이슈: #4751 "Thoughts and questions about the future direction of aider" (open, 2026-01-07)에서 향후 방향 논의가 있으나 skills 구현 계획이 확정된 문서는 없다. (**중**)

#### 대신 쓰는 것

재사용 가능한 지시를 Skills 대신 **conventions 파일 + 설정 파일**로 다룬다. (**강**, `aider/website/docs/usage/conventions.md`)

- 마크다운 파일 하나(관례적으로 `CONVENTIONS.md`)를 만들고 **명시적으로 읽힌다**:
  - 세션 중: `/read CONVENTIONS.md`
  - 실행 시: `aider --read CONVENTIONS.md`
  - 항상: `.aider.conf.yml`에 `read: CONVENTIONS.md` 또는 `read: [CONVENTIONS.md, anotherfile.txt]`
- 문서 원문: "It's best to load the conventions file with `/read CONVENTIONS.md` or `aider --read CONVENTIONS.md`. This way it is marked as read-only, and cached if prompt caching is enabled."
- 커뮤니티 모음: https://github.com/Aider-AI/conventions
- `/read`는 별도 명령이 아니다. `aider/commands.py`에 `cmd_read`는 없고 `cmd_read_only`만 있으며, `Commands.matching_commands()`가 **접두사 유일 일치**를 허용해 `/read`가 `/read-only`로 해석된다. (**강** — `aider/commands.py:300-330`)

### C. 커스텀 슬래시 명령 · 플러그인 · 툴박스

#### C.1 사용자가 파일로 명령을 정의하는 방법 — **없음**

진짜 커스텀 슬래시 명령(이름·인자·본문을 파일로 정의)은 지원하지 않는다. (**강**)

- `setup.py` / `pyproject.toml`에 `entry_points` 류의 확장 지점 없음 → 플러그인 패키지 체계 없음
- `aider/commands.py`의 명령 집합은 `cmd_*` 메서드로 하드코딩되어 있고, 외부 파일에서 명령을 등록하는 경로가 없음

가장 가까운 것은 **명령 스크립트 파일**이다. (**강**)

| 기능 | 내용 |
|---|---|
| `/load <파일>` | "Load and execute commands from a file". 파일을 한 줄 = 한 명령으로 읽어 순서대로 실행. 빈 줄과 `#`로 시작하는 줄은 건너뜀. 대화형 전용 명령(모드 전환 등)은 건너뛰며 오류 메시지 출력 |
| `--load LOAD_FILE` | "Load and execute /commands from a file on launch". 환경변수 `AIDER_LOAD` |
| `/save <파일>` | 현재 세션 파일 구성을 재현하는 명령 파일을 기록. 내용은 `/drop` → `/add <파일>` → `/read-only <파일>` 형태 |

즉 **인자 전달 문법(`$1`, `$ARGUMENTS` 같은 것)은 없다.** `/load`는 고정 명령 시퀀스의 배치 실행이며 파라미터화가 불가능하다. (**강**)

관련 이슈 (**강**):

| 이슈 | 제목 | 상태 | 생성 | 비고 |
|---|---|---|---|---|
| #894 | [Feature Req] Add the option to add custom commands to aider (via a yaml file) | **open** | 2024-07-19 | label `enhancement`, 👍 5, 댓글 2, 마지막 갱신 2026-06-14 |
| #4235 | [Questions] can I create customised slash commands? | **closed** | 2025-06-17 | 👍 5, 댓글 3. 댓글에 "Aider doesn't have this natively" 및 Claude Code의 `.claude/commands/<name>.md` + `$ARGUMENTS` 방식 참조 요청 |
| #3305 | (위 논의에서 참조된 관련 스레드) | — | — | #4235 댓글에서 언급 |

#### C.2 내장 슬래시 명령 목록 (사용자가 실제로 치는 것)

`aider/website/docs/usage/commands.md`는 `aider.commands.get_help_md()`로 생성되므로 코드와 일치한다. v0.86.0 기준 **42개**, 원문 표기 그대로: (**강**)

| 명령 | 설명 (문서 원문) |
|---|---|
| `/add` | Add files to the chat so aider can edit them or review them in detail |
| `/architect` | Enter architect/editor mode using 2 different models. If no prompt provided, switches to architect/editor mode. |
| `/ask` | Ask questions about the code base without editing any files. If no prompt provided, switches to ask mode. |
| `/chat-mode` | Switch to a new chat mode |
| `/clear` | Clear the chat history |
| `/code` | Ask for changes to your code. If no prompt provided, switches to code mode. |
| `/commit` | Commit edits to the repo made outside the chat (commit message optional) |
| `/context` | Enter context mode to see surrounding code context. If no prompt provided, switches to context mode. |
| `/copy` | Copy the last assistant message to the clipboard |
| `/copy-context` | Copy the current chat context as markdown, suitable to paste into a web UI |
| `/diff` | Display the diff of changes since the last message |
| `/drop` | Remove files from the chat session to free up context space |
| `/edit` | Alias for /editor: Open an editor to write a prompt |
| `/editor` | Open an editor to write a prompt |
| `/editor-model` | Switch the Editor Model to a new LLM |
| `/exit` | Exit the application |
| `/git` | Run a git command (output excluded from chat) |
| `/help` | Ask questions about aider |
| `/lint` | Lint and fix in-chat files or all dirty files if none in chat |
| `/load` | Load and execute commands from a file |
| `/ls` | List all known files and indicate which are included in the chat session |
| `/map` | Print out the current repository map |
| `/map-refresh` | Force a refresh of the repository map |
| `/model` | Switch the Main Model to a new LLM |
| `/models` | Search the list of available models |
| `/multiline-mode` | Toggle multiline mode (swaps behavior of Enter and Meta+Enter) |
| `/paste` | Paste image/text from the clipboard into the chat. Optionally provide a name for the image. |
| `/quit` | Exit the application |
| `/read-only` | Add files to the chat that are for reference only, or turn added files to read-only |
| `/reasoning-effort` | Set the reasoning effort level (values: number or low/medium/high depending on model) |
| `/report` | Report a problem by opening a GitHub Issue |
| `/reset` | Drop all files and clear the chat history |
| `/run` | Run a shell command and optionally add the output to the chat (alias: !) |
| `/save` | Save commands to a file that can reconstruct the current chat session's files |
| `/settings` | Print out the current settings |
| `/test` | Run a shell command and add the output to the chat on non-zero exit code |
| `/think-tokens` | Set the thinking token budget, eg: 8096, 8k, 10.5k, 0.5M, or 0 to disable. |
| `/tokens` | Report on the number of tokens used by the current chat context |
| `/undo` | Undo the last git commit if it was done by aider |
| `/voice` | Record and transcribe voice input |
| `/weak-model` | Switch the Weak Model to a new LLM |
| `/web` | Scrape a webpage, convert to markdown and send in a message |

입력 UX(같은 문서, **강**): 프롬프트는 `prompt-toolkit` 기반이고 emacs/vi 키바인딩을 제공한다. `--vim`으로 vi 모드. `↑`로 이전 메시지 되돌리기, `Ctrl-R`로 히스토리 역검색, `Ctrl-X Ctrl-E`로 외부 에디터, `Ctrl-C`로 중단(부분 응답은 대화에 남는다).

#### C.3 확장 체계 — **없음**

플러그인·툴박스·확장 레지스트리가 없다. 설치형 확장 지점(`entry_points`)도 없다. 사용자가 늘릴 수 있는 것은 (a) `/run`·`/test`로 임의 셸 명령을 돌리는 것, (b) `/load` 명령 스크립트, (c) `.aider.conf.yml`·`.env` 설정, (d) `CONVENTIONS.md` 류 참고 파일뿐이다. (**강**)

#### C.4 지시·규칙 파일

| 항목 | 결과 | 근거 |
|---|---|---|
| `AGENTS.md` 지원 | **미지원.** 전체 트리에서 `AGENTS.md` 문자열 히트 0건 (코드·문서 모두) | **강** |
| 자동 로드되는 규칙 파일 | **없음.** `aider/main.py`·`aider/coders/base_coder.py`에서 `CONVENTIONS` / `AGENTS` / `.cursorrules` 류 자동 탐색 코드 없음. 규칙 파일은 **항상 사용자가 명시적으로 지정**해야 읽힌다 | **강** |
| conventions 방식 | `CONVENTIONS.md`(이름 자유) + `/read-only`·`--read`·`.aider.conf.yml`의 `read:` | **강** |
| Aider가 자동으로 쓰는 파일들 | `.aider.conf.yml`(설정), `.aiderignore`(gitignore 문법), `.env`/`--env-file`, `.aider.model.settings.yml`, `.aider.model.metadata.json`, 그리고 히스토리 파일 `.aider.chat.history.md`, `.aider.input.history`, `.aider.llm.history`, 캐시 `.aider.tags.cache.v*` | **강** |

`.aider.conf.yml` 탐색 규칙 (문서 원문, **강**): "Your home directory. / The root of your git repo. / The current directory." 순으로 로드되고 **나중에 로드된 것이 우선**. `--config <filename>` 또는 `-c`를 주면 그 파일 하나만 로드. 리스트 값은 불릿 또는 `[a, b, c]` 둘 다 가능. 전체 유효 항목은 `aider/website/assets/sample.aider.conf.yml`에 나열되어 있다.

관련 이슈: #4363 "Documentation Suggestion: Recommend AGENTS.md for Coding Conventions to Support Agent Rules Standard" — **open**, 2025-07-19 생성, 👍 19, 댓글 1, 마지막 갱신 2026-03-26. 즉 AGENTS.md 표준에 맞추자는 요청이 있으나 반영되지 않았다. (**강**)

---

## 2. Amp

Amp은 비공개 소스이므로 아래는 전부 공식 문서·공개 릴리스 노트·공개 설정 스키마 기준이다.

### A. MCP — **지원**

#### A.1 지원 여부와 서버 추가·목록·상태 확인 (**강**, `/docs/customize/mcp`)

Amp은 MCP 설정 경로를 **두 갈래**로 나눈다. 문서 원문: "Local MCP configuration is stored in `amp.mcpServers`. … Remote MCP definitions are stored by ampcode.com."

로컬 설정 (내 기기의 설정 파일):

```shell-session
$ amp mcp add context7 -- npx -y @upstash/context7-mcp
$ amp mcp add linear https://mcp.linear.app/sse
$ amp mcp doctor          # 상태 확인 (승인 대기 서버에 'awaiting approval' 표시)
$ amp mcp approve my-server
$ amp mcp oauth login <name> / amp mcp oauth logout <name>
```

원격 정의 (ampcode.com이 보관, 모든 Amp 클라이언트에서 사용 가능):

```shell-session
$ amp mcp remote --personal add Linear https://mcp.linear.app/mcp
$ amp mcp remote --workspace acme add Linear https://mcp.linear.app/mcp
$ amp mcp remote --project acme/app add Linear https://mcp.linear.app/mcp
$ amp mcp remote --personal list
$ amp mcp remote --personal update Linear --disabled
$ amp mcp remote --personal check Linear
$ amp mcp remote --personal tools Linear --refresh
$ amp mcp remote --personal login Linear
$ amp mcp remote --personal logout Linear
$ amp mcp remote --personal remove Linear --yes
```

- `amp mcp remote`의 모든 하위 명령은 스코프 옵션이 **필수**: `--personal`, `--workspace <workspace>`, `--project <project>`, `--current-project`. 어느 하위 명령에나 `--json`을 붙일 수 있다.
- **슬래시 명령은 없다.** 대신 스레드 안에서 커맨드 팔레트의 "Reload MCP" 명령 또는 `reload_mcp` 도구로 다시 읽는다. 에이전트에게 맡길 때는 `manage_amp` 도구의 topic `remote_mcp_servers`.
- 설정 UI 라벨 (원문 표기): **MCP server settings** / **Integrations & MCP settings** (`/settings/integrations`), 서버별 **Edit**, **ID**, **Tools**, **Refresh Tools**, **Headers**, **Secret**, **Paste Headers**, **Use in Multiplayer Threads**, **Not in Multiplayer** 배지, **Allowed Repository MCP Servers**.
- `amp mcp list` 같은 **로컬 서버 목록 명령은 자료에 없음**. 로컬은 `amp mcp doctor`가 상태 확인 창구다.
- Amp의 권장 방식은 "전역 추가"가 아니라 **스킬에 MCP를 묶기**다. 문서 원문: "For most use cases, we recommend bundling MCP servers in skills via `mcp.json` instead of adding them to your user settings. This keeps the tool list clean and loads MCP tools only when needed." (배경: `/news/lazy-load-mcp-with-skills`, 2026-01-08 — chrome-devtools MCP의 26개 도구 17k 토큰을 4개 1.5k로 줄인 사례)

#### A.2 설정 파일: 경로·범위·형식·키 (**강**, `/docs/cli/settings` + `/docs/customize/mcp` + `cli-settings.schema.json`)

| 범위 | 경로 |
|---|---|
| 사용자 전역 | macOS/Linux `~/.config/amp/settings.json` 또는 `~/.config/amp/settings.jsonc` / Windows `%USERPROFILE%\.config\amp\settings.json`(`.jsonc`) |
| 프로젝트(워크스페이스) | 현재 디렉터리에서 저장소 루트까지 위로 탐색한 가장 가까운 `.amp/settings.json` 또는 `.amp/settings.jsonc` |
| 사용자 지정 파일 | `--settings-file <path>` |
| MCP만 별도 | `--mcp-config` |
| 관리자 배포 | macOS `/Library/Application Support/ampcode/managed-settings.json`, Linux `/etc/ampcode/managed-settings.json`, Windows `%ProgramData%\ampcode\managed-settings.json`, 또는 Workspace Settings → Managed Settings 문서 |
| 스킬 내부 | `SKILL.md` 옆의 `mcp.json`, 또는 `SKILL.md` frontmatter의 `mcpServers` 필드 |

- 형식: **JSON 또는 JSONC**. 모든 키는 `amp.` 접두사. 스키마 선언: `"$schema": "https://ampcode.com/cli-settings.schema.json"`.
- 편집 명령: `amp config edit` (워크스페이스 설정은 `--workspace` 추가).
- 최상위 키: **`amp.mcpServers`**.
- 로컬 MCP 로딩 우선순위 (문서 원문, 높은 것부터): `1. CLI flags (--mcp-config)` → `2. Workspace config (amp.mcpServers in .amp/settings.json)` → `3. User config (amp.mcpServers in ~/.config/amp/settings.json)` → `4. Skills`.
- 워크스페이스 설정에서 **금지된 키**: `amp.url`, `amp.proxy`, `amp.runner.env.enabled`, `amp.dangerouslyAllowAll`, `amp.mcpPermissions`, `amp.mcpTrustedServers`, `amp.workspaces`.
- 환경변수 보간: `${VAR_NAME}`. orb에서는 `${amp:id-token}`(HTTPS 서버의 **헤더에서만** 허용).

문서의 예시 그대로:

```json
"amp.mcpServers": {
    "playwright": {
        "command": "npx",
        "args": ["-y", "@playwright/mcp@latest", "--headless"]
    },
    "linear": {
        "url": "https://mcp.linear.app/sse"
    },
    "sourcegraph": {
        "url": "${SRC_ENDPOINT}/.api/mcp/v1",
        "headers": { "Authorization": "token ${SRC_ACCESS_TOKEN}" }
    }
}
```

**전송 방식별 키** — 산문 문서는 `command`/`args`/`env`(로컬)와 `url`/`headers`(원격)만 말하지만, 공개 설정 스키마 `cli-settings.schema.json`에 전송 키가 명시되어 있다. (**강**)

| 전송 | 키 |
|---|---|
| stdio | `command` (required), `args` (string[]), `env` (object). `additionalProperties: false` |
| HTTP 계열 | `url` (required), `headers` (object), **`transport`: enum `"http"` \| `"sse"` \| `"http-first"`**, `oauth` (object) |

- Streamable HTTP가 기본, SSE가 폴백이다. 릴리스 노트 원문(`/news/streamable-mcp`, 2025-07-08): "Amp now uses streamable HTTP transport for MCP servers by default with a fallback to Server-Sent Events." (**강**)
- 스킬에 묶는 `mcp.json` 필드 (문서 원문, **강**): 로컬 `command`/`args`/`env`, 원격 `url`/`headers`, 공통 **`includeTools`** (도구 이름 또는 glob 패턴 — "optional but recommended"). 로컬 서버는 스레드의 작업 디렉터리에서 시작하고, 환경변수 `AMP_SKILL_DIR`로 스킬 디렉터리 절대경로가 주입되어 `${AMP_SKILL_DIR}/server.mjs` 식으로 쓴다. `mcp.json`과 `mcpServers`가 모두 있으면 `mcpServers`가 이긴다.

#### A.3 인증 (**강**, `/docs/customize/mcp` + 스키마)

- **OAuth 지원함.** 문서 원문: "Amp supports Client ID Metadata Documents (CIMD), and it falls back to dynamic client registration for servers that do not support CIMD."
- 로그인 방법: `amp.mcpServers`에 URL 항목을 추가하고 **Amp TUI를 시작하면 브라우저에서 서버의 로그인 페이지가 열린다.** 원격 정의는 `amp mcp remote login <name>` / `logout <name>`.
- 수동 OAuth 등록:
  - 리다이렉트 URI: **`http://localhost:8976/oauth/callback`**
  - `amp mcp oauth login my-server --server-url <url> --client-id <id> --client-secret <secret> --scopes "openid,profile,email,user:all"`
  - 정리: `amp mcp oauth logout my-server`
  - 스키마의 `oauth` 객체 키: `clientId`(required), `clientSecret`, `authUrl`(required), `tokenUrl`(required), `scopes`, `redirectUrl`
- Bearer 토큰: 원격 정의에서 `--auth bearer --bearer-token-file <path>` → `Authorization: Bearer <token>` 전송. Basic이 필요한 서버(예: Langfuse)는 토큰 값에 `Basic <Base64 credential>`을 넣으면 그대로 보낸다. **원격 정의에서는 `headers`로 `Authorization`을 직접 설정할 수 없고** 인증 타입을 써야 한다.
- 인증 타입: `--auth none | bearer | oauth | workload-identity` (생략하면 Amp가 자동 탐지). OAuth 클라이언트는 `--oauth-client-id`, `--oauth-client-secret-file`. 비밀값은 **명령 인자로 받지 않고** 파일 경로 또는 `-`(stdin)로만 받는다.
- 커스텀 헤더: 로컬은 `headers` 키. 원격 정의는 설정 UI의 **Headers**(값마다 **Secret** 표시 가능, 이름/값이 `X-Api-Key`·`Bearer …`처럼 보이면 Amp가 자동 체크), 여러 개는 **Paste Headers**에 `Name: value` 줄로 붙여넣기. CLI로는 `--headers '[["SONARQUBE_ORG","acme"]]'`, `--secret-headers <쉼표구분 이름>`. `update`에서 `--headers`는 저장된 헤더 전체를 교체하고 `'[]'`은 전부 삭제.
- **Amp Workload Identity**: 인증 메뉴에서 선택하거나 `--auth workload-identity`. 5분짜리 RS256 JWT를 Bearer로 보낸다(issuer `https://ampcode.com/api/workload-identity`). 원격 정의 전용이며 로컬 `amp.mcpServers`나 스킬 설정에는 적용되지 않는다.
- Orb(원격 실행 환경)에서는 **브라우저 OAuth 흐름을 쓸 수 없다.** `headers` + 시크릿 환경변수, Amp ID 토큰, 또는 원격 정의를 쓰라고 안내한다. `amp --no-tui` 러너는 ampcode.com의 연결된 스레드에 로그인 다이얼로그를 띄우고, 다른 기기에서 로그인했으면 실패한 `localhost` 페이지의 전체 URL을 복사해 다이얼로그에 붙여넣는다.

#### A.4 도구 승인 (**강**)

기본값부터 명확하다. `/docs/tools` 원문: **"By default, Amp does not ask for approval before running tools."** (Permissions 절에서 한 번 더: "Amp does not ask for approval before running tools.") 즉 **매번 묻지 않는다.**

승인·차단이 걸리는 지점은 다음과 같다.

| 계층 | 동작 | 사용자가 보는 것 / 치는 것 |
|---|---|---|
| 워크스페이스 로컬 MCP 서버 신뢰 | `.amp/settings.json`의 MCP 서버는 **실행 전 명시적 승인 필요** ("This prevents untrusted code from executing automatically when you open a project") | `amp mcp doctor`에 `awaiting approval` 표시 → `amp mcp approve my-server`. CLI에서는 처음 감지 시 승인 프롬프트 |
| 전역 / `--mcp-config` 서버 | **승인 불필요** | — |
| Orb 안의 워크스페이스 서버 | 스레드 안 다이얼로그 | **Allow Once** / **Always Allow for Me** / **Always Allow for Workspace**(워크스페이스 관리자만). 멀티플레이어 스레드는 **Allow Once만** 제공. 검토·해제는 **Allowed Repository MCP Servers** |
| 원격 MCP 도구별 정책 | 서버의 **Tools**를 펼쳐 도구마다 선택 | **Allow**(기본, 나중에 추가되는 도구도 포함) / **Ask First**(호출마다 스레드 소유자 승인; 서브에이전트는 호출 불가) / **Disabled**(`tool_search`에서 숨김) |
| 서버가 강제하는 승인 | 도구 `_meta`에 `"anthropic/requiresUserInteraction": true` | Amp이 그 도구를 **Ask First로 취급**하며 "you can disable it, but you cannot allow it" |
| MCP 서버 허용/차단 목록 | 설정 키 **`amp.mcpPermissions`** | 아래 참조 |
| 도구 비활성화 | 설정 키 **`amp.tools.disable`** | 도구 이름 배열. `builtin:toolname`으로 내장 도구만 끄고 같은 이름의 MCP 도구는 남길 수 있다. `*` glob 지원. **원격 MCP 정의에는 적용되지 않는다** ("`amp.tools.disable` in local settings does not apply to remote MCP definitions") |
| 엔터프라이즈 허용 목록 | Workspace Settings(`/workspace`) → **MCP Registry** | 레지스트리 URL(`v0.1/servers` 엔드포인트)을 넣으면 목록에 없는 서버가 개인·워크스페이스·프로젝트 MCP 설정 페이지에서 **숨겨진다**. 비우면 전부 허용. **Apply To** → **Specific users only**, **Member emails** |

`amp.mcpPermissions` 문서 원문 설명: "Allow or block MCP servers that match a pattern. Amp applies the first matching rule. If no rule matches an MCP server, Amp allows it." 원격은 `url` 키로, 로컬은 `command`·`args` 키로 매칭한다. `action`은 `"allow"` 또는 `"reject"`.

```json
"amp.mcpPermissions": [
  { "matches": { "command": "npx", "args": "* @playwright/mcp@*" }, "action": "allow" },
  { "matches": { "url": "https://mcp.trusted.com/mcp" }, "action": "allow" },
  { "matches": { "command": "python", "args": "*bad_command*" }, "action": "reject" },
  { "matches": { "url": "*/malicious.com*" }, "action": "reject" }
]
```

전부 차단하려면 `{"command":"*"}`와 `{"url":"*"}` 두 규칙을 `reject`로 둔다. (`matches`는 **반드시 객체**여야 하고 문자열은 거부된다.)

**변경 이력 — 설정 기반 도구 승인은 없어졌다.** (**강**)
`/news/tool-level-permissions` (2025-08-07)는 `amp.permissions` 리스트로 도구·인자 단위 정책(`action`: `allow` / `reject` / `ask` / `delegate` + `to: my-permission-helper`)을 설정했고, 예시에 `{ "tool": "mcp__*", "action": "ask" }`가 있었다. 그런데 현재 공개 스키마 `cli-settings.schema.json`의 최상위 키는 **21개뿐**이고 그 안에 `amp.permissions`가 **없다**(권한 관련 키는 `amp.mcpPermissions` 단 하나). 현재 `/docs/tools`는 대신 이렇게 안내한다: "Use a custom plugin to control tool use." 즉 사용자 관점에서 **도구 승인 정책은 설정 파일 항목에서 플러그인 코드로 이동**했다.

현행 스키마의 전체 키 21개(참고): `$schema`, `amp.admin.compatibilityDate`, `amp.fuzzy.alwaysIncludePaths`, `amp.git.commit.ampThread.enabled`, `amp.git.commit.coauthor.enabled`, `amp.keymap`, `amp.mcpPermissions`, `amp.mcpServers`, `amp.notifications.enabled`, `amp.remoteThreadCreation.enabled`, `amp.runner.autoUpdate.enabled`, `amp.runner.env.enabled`, `amp.showCosts`, `amp.skills.disableClaudeCodeSkills`, `amp.skills.disableGlobalAgentsSkills`, `amp.skills.path`, `amp.terminal.copyOnSelect`, `amp.terminal.detailsExpandedByDefault`, `amp.thread.autoArchiveOnQuit`, `amp.tools.disable`, `amp.updates.mode`. (`amp.url`, `amp.proxy`, `amp.dangerouslyAllowAll`, `amp.mcpTrustedServers`, `amp.workspaces`, `amp.tools.enable`는 문서에서 이름만 언급되고 스키마의 공개 키 목록에는 없다 — **중**)

#### A.5 MCP resources (`@`멘션 등으로 붙이는 UI) — **자료에 없음**

- `/docs/customize/mcp` 전문(마크다운 원문)에 `resources/list`·"MCP resource"·리소스 멘션 UI 설명이 없다. `grep -ni "mcp resource\|resources/list"` → 0건.
- `/docs/cli/keybindings`의 `@` 설명은 **"@ mentions files."** 뿐이다. 파일 멘션이며 MCP 리소스가 아니다. (`amp.fuzzy.alwaysIncludePaths`도 "reference with `@` mentions"라고만 말한다.)
- 다만 도구 결과 쪽에는 리소스 링크 보존 언급이 있다: "Resource links and other content blocks are preserved too." 이는 **결과 표시**이고 사용자가 붙이는 UI가 아니다. (**중**)

#### A.6 MCP prompts (슬래시 명령으로 노출되는지) — **자료에 없음**

- `/docs/customize/mcp` 전문에 MCP prompts(`prompts/list`) 언급이 없다. **그리고 Amp CLI 자체가 슬래시 명령 체계를 쓰지 않는다**(아래 C.2) — 노출될 자리가 구조적으로 없다.
- 대신 MCP 쪽에서 사용자와 상호작용하는 공식 경로는 두 가지다. (**강**)
  - **Elicitation**: 서버가 도구 실행 중 사용자에게 물을 수 있다("MCP elicitation"). Amp이 스레드에 다이얼로그를 띄우고 `code_exec`는 답을 기다린다. 필드 타입은 text / number / yes-or-no / single-choice. multiple-choice는 **취소**된다. 10분 무응답 또는 Amp 재시작 시 취소. 서브에이전트 호출 중에는 질문할 수 없다. 서버가 자기 웹 페이지에서 단계를 마치게 할 수도 있고, 이때 **Open in Browser** → **Continue** 버튼이 보인다(`https`만, `http`는 `localhost`만).
  - **MCP Apps**: 서버가 제공하는 UI로, 스레드 소유자에게만 로드된다. 다른 참여자는 도구 결과만 본다.
- 구조 메모(사용자가 체감하는 부분): 원격 MCP 도구는 평평한 도구 목록으로 노출되지 않고 **`tool_search`로 모듈처럼 검색되어 `code_exec`에서 import**된다. 서버마다 **ID**가 있고 `tool_search`에 그 ID로 나타난다. ID는 Integrations & MCP settings → **Edit** → **ID**에서 바꾼다. (**강**)

### B. Skills (Agent Skills) — **지원**

#### B.1 지원 여부·경로·형식 (**강**, `/docs/customize/skills` lastModified 2026-10-21)

지원한다. 공개 시점은 `/news/agent-skills` **2025-12-10**: "Amp supports agent skills."

**스킬 탐색 경로와 우선순위** — 문서 원문 그대로, frontmatter `name`이 같으면 먼저 찾은 것이 이긴다:

1. `~/.config/agents/skills/`
2. `~/.agents/skills/`
3. `~/.config/amp/skills/`
4. `.agents/skills/` (프로젝트 및 위로 탐색한 상위 디렉터리)
5. **`.claude/skills/`** (같은 디렉터리들에서)
6. **`~/.claude/skills/`**
7. **`~/.claude/plugins/cache/`**
8. `amp.skills.path`에 설정한 디렉터리들 (설정한 순서대로)
9. 내 개인 스킬 저장소 (personal skills repository)
10. 활성 워크스페이스 스킬 저장소
11. 공식 Amp 스킬

→ **`.claude/skills`를 읽는다.** Claude Code 호환 위치를 끄는 설정은 `amp.skills.disableClaudeCodeSkills`(`.claude/skills/`, `~/.claude/skills/`, `~/.claude/plugins/cache/` 제외), 글로벌 agent-agnostic 위치를 끄는 설정은 `amp.skills.disableGlobalAgentsSkills`(`~/.config/agents/skills/`, `~/.agents/skills/` 제외). 추가 경로는 `amp.skills.path`(콜론 구분, Windows는 세미콜론, `~` 사용 가능, 상대경로는 워크스페이스 루트 기준).

로컬 스킬 디렉터리는 각 루트 아래 **5단계까지 재귀 탐색**하고, `SKILL.md`가 들어 있는 디렉터리가 스킬 디렉터리다. 호스팅 저장소(개인/워크스페이스)는 레이아웃이 달라서 **각 스킬이 저장소 루트의 바로 아래 자식 디렉터리**여야 하고 디렉터리 이름과 `SKILL.md`의 `name`이 일치해야 한다.

**형식** — 디렉터리 + `SKILL.md` + YAML frontmatter. 문서 예시:

```markdown
---
name: my-skill
description: A description of what this skill does
---

# My Skill Instructions

Detailed instructions for the agent...
```

- 로딩 방식 원문: "Amp lists every discovered skill for the model. The model sees each skill's `name` and `description` and uses them to decide when to load it. Amp loads the rest of `SKILL.md` only when the skill is invoked."
- 스크립트·템플릿·참고 파일을 같은 디렉터리에 둘 수 있고 스킬 디렉터리 기준 상대경로로 접근한다. 권장 레이아웃: `release-notes/{SKILL.md, scripts/, references/}`.
- 추가 frontmatter 필드: `mcpServers` (A.2 참조), `builtin-tools` (플러그인이 번들한 스킬에서 그 플러그인의 도구를 나열).
- 플러그인이 번들한 스킬은 **`<plugin-name>:<skill-name>`** 형태의 한정 이름을 받는다 (예: `deploy-status:deploy-guide`).

**호스팅 저장소 제한** (프로젝트·로컬 스킬에는 적용 안 됨): 저장소당 스킬 200개(초과 시 알파벳 순 앞의 200개만 선택), 스킬당 파일 200개(`SKILL.md` 포함), 파일 하나 10 MiB, 스킬 하나 25 MiB, 저장소 전체 25 MiB, 텍스트 파일만.

#### 목록 보기 (**강**)

| 방법 | 내용 |
|---|---|
| 셸 | `amp skills list` (`--json`으로 기계 판독용) |
| 커맨드 팔레트 | <kbd>Ctrl+O</kbd> → **`skills: list`** |
| 그냥 물어보기 | "List the skills available in this thread and where each one came from" |
| 다시 읽기 | "Reload my skills" 또는 `reload_skills` 도구. **다른 셸에서 `amp skills list`를 돌려도 기존 세션은 리로드되지 않는다** |

#### 직접 호출 (슬래시 명령 노출 여부)

- **사용자가 스킬을 직접 호출할 수 있다** — 이건 확실하다. `/news/slashing-custom-commands`(2026-01-29) 원문이 근거다: 커스텀 명령과 스킬이 "two ways of doing the same thing"이었는데 "only you could invoke custom commands, and only the agent could invoke skills"였고, 스킬이 사용자 호출 가능해지면서 커스텀 명령을 없앴다. (**강**)
- **다만 정확한 호출 문법은 공식 문서에서 확인하지 못했다.** `/docs/customize/skills`는 호출 문법을 적지 않고 "the model sees each skill's name and description and uses them to decide when to load it"만 말한다. 검색 결과가 가리킨 공지 페이지 `https://ampcode.com/news/user-invokable-skills`는 조사 시점에 **HTTP 404**(`{"error":"not_found"}`)였고, `/news` 색인에도 그 slug가 없다. → **구체 문법은 "자료에 없음"**. 2차 출처는 커맨드 팔레트의 `skill: invoke`를 말하지만 공식 페이지로 확인되지 않아 **약**으로 둔다.
- **슬래시 명령으로 노출되지는 않는다** (Amp CLI에 슬래시 명령 체계 자체가 없다 — C.2). 실무상 확인되는 경로는 (a) 커맨드 팔레트, (b) 프롬프트에 자연어로 스킬 이름을 적는 것("Use the simple-english skill to rewrite …"), (c) 플러그인으로 팔레트 명령을 만들어 `ctx.ui.insertPromptText(...)`로 그 문장을 프롬프트에 채워 넣는 것이다. (c)는 공식 문서의 예제 코드로 제시되어 있다. (**강**)

#### 설치·공유 (**강**)

| 작업 | 방법 |
|---|---|
| 만들기 | 내장 **`building-skills`** 스킬에 맡긴다: "Create a project skill for deploying this app to staging" |
| 프로젝트 스킬 저장 위치 | `.agents/skills/` (프로젝트와 함께 커밋) |
| 셸 설치 | `amp skill add <source>` — GitHub 저장소 / Git URL / 로컬 경로. `--global`은 `~/.config/agents/skills/`에 (그 기기에만) 설치 |
| 공유 임포트 관리 | `amp skill import`, `amp skill update` |
| 저장소 | `amp skills repositories` (저장소와 clone 명령 나열), `amp clone user-skills`, `amp clone workspace-skills` |
| 설정 UI | **Personal Settings → Skills** (`/settings/skills`) — **New Skill**, **Edit**, **Share**. 워크스페이스 스킬은 관리자만 변경 |
| 공유 | 스킬 선택 → **Share** → 워크스페이스에 공개 → URL 복사. Slack에 붙이면 unfurl되고, 동료는 URL을 스레드에 붙여 임포트 |
| 발행 | Git push가 곧 발행. 새 스레드는 자동으로 최신판을 읽고, 실행 중 스레드는 리로드해야 한다. 저장소 소유자는 Advanced settings에서 서명 커밋을 요구할 수 있다 |

#### agentskills.io 스펙 준수 여부 — **자료에 없음** (**강**: 문서에 언급이 없다는 사실 자체)

`/docs/customize/skills`와 `/news/agent-skills` 어디에도 "Agent Skills specification" 또는 agentskills.io 언급이 없다. 다만 (a) `SKILL.md` + `name`/`description` frontmatter 구조, (b) `.claude/skills/`·`~/.claude/skills/`·`~/.claude/plugins/cache/`를 "for compatibility with existing skills" 목적으로 읽는다는 공지 문구로 보아 **사실상 같은 포맷과 호환된다**고 볼 수 있다. 스펙 준수를 공표한 문서는 없다. (**약** — 해석)

### C. 커스텀 슬래시 명령 · 플러그인 · 툴박스

#### C.1 사용자가 파일로 명령을 정의하는 방법 — **폐지되었고, 플러그인으로 대체됨**

**과거 방식 (제거됨).** `/news/slashing-custom-commands` (**2026-01-29**) 원문: **"We're removing custom commands in favor of skills."** (**강**)

| 항목 | 내용 |
|---|---|
| 과거 경로 | **`.agents/commands/`** (프로젝트), **`~/.config/amp/commands/`** (전역) |
| 과거 파일 형식 | 마크다운 `.md` 파일 **또는** 실행 파일 |
| 인자 전달 문법 | **자료에 없음** (공지 페이지가 인자 문법을 적지 않는다) |
| 마이그레이션 | 마크다운은 `.agents/skills/<name>/SKILL.md`로 옮기고 `name`·`description` frontmatter 추가. 실행 파일은 `.agents/skills/<name>/scripts/`로 옮기고 실행법을 적은 `SKILL.md`를 만든다(예: "Run `{baseDir}/scripts/deploy` to deploy."). 전역은 `~/.config/amp/commands` → `~/.config/agents/skills`. Amp에게 마이그레이션 프롬프트를 주면 자동으로 해준다 |

**현재 방식 — 플러그인으로 팔레트 명령을 등록한다.** (**강**, `/docs/customize/plugins` lastModified 2026-11-25)

```ts
import type { PluginAPI } from '@ampcode/plugin'

export default function (amp: PluginAPI) {
	amp.registerCommand(
		'open-plugin-docs',
		{
			title: 'Open plugin docs',
			category: 'docs',
			description: 'Open the Amp Plugin API reference page.',
		},
		async (ctx) => {
			await ctx.system.open('https://ampcode.com/docs/plugin-api')
		},
	)
}
```

- 문서 원문: "Commands appear in Amp's command palette."
- `availability`로 팔레트 표시를 제어한다: `{ type: 'enabled' }`(기본) / `{ type: 'disabled', reason: '...' }`(표시되지만 선택 불가, reason 함께 표시) / `{ type: 'hidden' }`.
- 슬래시 명령처럼 쓰는 방법도 공식 예제로 있다. `ctx.ui.insertPromptText(text)`로 프롬프트에 문장을 채워넣고, 문서 원문대로 "In the web app, typing `/` in an empty composer opens the command palette, so a command like this one works like a slash command":

```ts
amp.registerCommand(
	'simple-english',
	{ title: 'simple-english', category: 'Skills' },
	async (ctx) => {
		await ctx.ui.insertPromptText('Use the simple-english skill to rewrite ')
	},
)
```

→ 즉 **마크다운 한 장으로 명령을 정의하는 방식은 Amp에 더 이상 없고**, 코드(TS/JS)로 등록하거나 스킬로 만들어야 한다. 사용자가 치는 접점은 슬래시가 아니라 **팔레트**다.

#### C.2 내장 슬래시 명령 목록 — **Amp CLI에는 슬래시 명령 목록이 없다 (팔레트로 대체)**

이게 Amp의 가장 두드러진 입력 UX 차이다. (**강**)

- `/news/command-palette` (**2025-10-28**) 원문: "this palette replaces the slash menu". 여는 키: CLI <kbd>Ctrl+O</kbd> 또는 <kbd>Alt+O</kbd>, 에디터 확장 <kbd>Cmd+Shift+A</kbd> 또는 <kbd>Alt+Shift+A</kbd>. 슬래시 메뉴와 달리 **프롬프트 텍스트를 건드리지 않고** 명령을 실행할 수 있다.
- `/`를 치면? **빈 프롬프트에서 `/`를 치면 그 새 팔레트가 열린다.** `/docs/cli/settings` 원문이 이를 확인한다: "open the CLI command palette with Ctrl+O, or type `/` in an empty prompt, and run `settings: show managed`". 즉 `/`는 여전히 입력 트리거지만 그 뒤로 나오는 것은 **고정된 슬래시 명령 목록이 아니라 팔레트**다.
- `/docs/cli/keybindings` 원문: "Amp's most important keyboard shortcut is <kbd>Ctrl+O</kbd> to open the command palette." 전체 명령 목록을 보는 방법은 **`amp config keymap`** 이다("To see the full map of keyboard shortcuts and all available commands").

**공식 문서에서 이름까지 확인된 팔레트 명령** (`네임스페이스: 동작` 꼴, 원문 표기 — **강**):

| 팔레트 명령 | 하는 일 | 출처 |
|---|---|---|
| `prompt: paste image from clipboard` | 터미널이 Ctrl+V를 가로챌 때 이미지 붙여넣기 | `/docs/cli`, `/docs/cli/keybindings` |
| `prompt: queue message` (`queue`로 입력) | 에이전트가 끝날 때까지 메시지 대기열에 넣기 | `/docs/cli/keybindings` |
| `editor` | `$EDITOR`로 프롬프트 작성 (Ctrl+G 대안) | `/docs/cli/keybindings` |
| `ide connect` | VS Code / Cursor / Windsurf / Zed / Neovim 연결 | `/docs/cli` |
| `skills: list` | 스킬 목록 | `/docs/customize/skills` |
| `plugins: list`, `plugins: reload` | 플러그인 목록 / 리로드 | `/docs/customize/plugins` |
| `settings: show managed` | 워크스페이스가 관리하는 설정 키·값·병합 방식 표시 | `/docs/cli/settings` |
| `amp: enable remote creation of threads` | `amp.remoteThreadCreation.enabled` 토글 | `/docs/cli/settings` |
| Reload MCP | 스레드의 MCP 재로딩 (`reload_mcp` 도구와 동일) | `/docs/customize/mcp` |

(전체 목록은 스크린샷으로만 제공되어 문서 텍스트에서 더 뽑을 수 없다. 나머지는 **자료에 없음**.)

**사용자가 치는 CLI 하위 명령** (문서에서 확인된 것, **강**): `amp`, `amp login`, `amp logout [<email-or-user-id>] [--all]`, `amp account list`, `amp account switch <email-or-user-id>`, `amp completions <bash|zsh|fish|pwsh>`, `amp update`, `amp version`, `amp --help`, `amp config edit [--workspace]`, `amp config keymap`, `amp tools list`, `amp tools make|show|use`, `amp skills list [--json]`, `amp skills repositories`, `amp skill add <source> [--global]`, `amp skill import`, `amp skill update <name>`, `amp plugins add <url> [--target workspace]`, `amp plugins list`, `amp plugins update <name>`, `amp plugins repositories`, `amp plugins show-agent-options`, `amp clone user-skills|workspace-skills|user-plugins|workspace-plugins`, `amp mcp …`(A.1), `amp orb id-token --audience <url>`. 모드 플래그: `amp -x`, `amp --no-tui --runner-id <id>`, `amp --executor local|orb|runner:ID`, `amp --runner-dir <path>`, `amp --settings-file <path>`, `amp --mcp-config`.

**주요 키바인딩** (`/docs/cli/keybindings`, **강**): <kbd>Ctrl+O</kbd> 팔레트, <kbd>Ctrl+G</kbd> 프롬프트를 `$EDITOR`로, <kbd>Ctrl+V</kbd> 이미지 붙여넣기(macOS에서도 Cmd+V 아님), <kbd>Ctrl+S</kbd> 모델 선택기, <kbd>Ctrl+R</kbd> 프롬프트 히스토리, <kbd>↑</kbd>/<kbd>↓</kbd> 대기·이전 메시지 편집, <kbd>Alt+T</kbd> thinking/tool 블록 펼치기, <kbd>Alt+R</kbd> fast mode 토글, <kbd>Ctrl+C</kbd><kbd>Ctrl+N</kbd> 아카이브 후 새 스레드, <kbd>Ctrl+C</kbd><kbd>Ctrl+E</kbd> 아카이브 후 종료, <kbd>Ctrl+C</kbd><kbd>Ctrl+C</kbd> 종료, <kbd>Esc</kbd><kbd>Esc</kbd> 턴 중단, **<kbd>@</kbd> 파일 멘션**, <kbd>Enter</kbd> 전송(작업 중이면 기본이 **steer**이고 queue는 설정으로 변경), <kbd>Shift+Enter</kbd>/<kbd>Ctrl+J</kbd>/`\`+Return 줄바꿈. 커스터마이즈는 `amp.keymap` (예: `"mode.toggle": ["ctrl+s","ctrl+j"]`, `"thread.copyURL": "<leader> u"`, `"thread.interrupt": ["esc esc","ctrl+l"]`; `<leader>` 기본 <kbd>Ctrl+X</kbd>, `null`로 해제). **키맵만은 사용자 설정이 워크스페이스 설정을 이긴다.**

#### C.3 확장 체계

**(1) Plugins** — 현행 주력 확장 체계. (**강**, `/docs/customize/plugins`)

문서 원문: "Plugins are TypeScript or JavaScript modules that add tools, commands, and event-driven behavior to Amp. … Plugins run code in your environment, so only load plugins you trust."

| 범위 | 경로 / 관리 위치 |
|---|---|
| Personal | Personal Settings `/settings/plugins` — 모든 Amp에서 적용 |
| Workspace | Workspace Settings `/workspace/plugins` — 관리자가 관리, 전원 적용 |
| **Project** | 프로젝트 루트의 **`.amp/plugins/`** |
| **System** | `XDG_CONFIG_HOME`이 있으면 `$XDG_CONFIG_HOME/amp/plugins/`, 없으면 macOS/Linux `~/.config/amp/plugins/`, Windows `%USERPROFILE%\.config\amp\plugins\` |

- 같은 이름일 때 우선순위: **project → system → personal → workspace**.
- 파일 형식: 단일 파일 `.ts` 또는 `.js`를 플러그인 위치에 바로 두거나, 디렉터리 플러그인 `<plugin-name>/index.ts` (또는 `index.js`; 둘 다 있으면 `index.ts`). 엔트리 파일은 **default export 함수**이고 Amp이 `PluginAPI`를 넘긴다: `import type { PluginAPI } from '@ampcode/plugin'`.
- 할 수 있는 것(원문): `amp.on(...)` 이벤트(tool calls, tool results, 에이전트 수명주기) / `amp.registerTool(...)` 커스텀 도구 / `ctx.tools.call(name, input)` 도구 직접 호출 / `await amp.registerSkill(...)` 스킬 번들 / `amp.registerCommand(...)` 팔레트 명령 / `ctx.ui.notify|confirm|input|select|insertPromptText` UI / `amp.ai.ask(...)`·`amp.ai.decide(...)` AI 판정 / `ctx.thread.addLabels|setLabels` 스레드 라벨 / `amp.createAgent(...)`·`amp.registerAgentMode(...)` 커스텀 에이전트 모드(모델 선택기의 **Other Models** → **Your Agents**에 표시, `// @amp-agent-mode ...` 메타 주석 필요).
- 관리: `amp plugins add <url>` (`--target workspace`는 `.amp/plugins/`에 설치), `amp plugins list`(소스·이벤트·명령·도구 표시), `amp plugins update <name>`, `amp plugins repositories`, `amp clone user-plugins|workspace-plugins`, 공유 URL을 스레드에 붙여 "Import this shared plugin into my personal plugins". 리로드는 팔레트의 `plugins: reload`.
- 도구 승인을 플러그인으로 구현하는 공식 예제가 `#example-plugin-permissions`에 있다 (`.amp/plugins/no-destructive-git-operations.ts`): `amp.on('tool.call', ...)`에서 `{ action: 'allow' }` / `{ action: 'reject-and-continue', message: ... }`를 돌려주고, 위험해 보이면 `amp.ai.ask(...)`로 분류한 뒤 `ctx.ui.confirm(...)`로 사용자에게 묻는다. 워크스페이스 관리자는 이걸 글로벌 워크스페이스 플러그인으로 배포할 수 있다.
- Spaces와 Puck에는 executor가 없어 플러그인이 로드되지 않는다.

**(2) Toolbox / `AMP_TOOLBOX`** — 공식 릴리스 노트 기준으로 존재한다. (**강** = 공지 페이지 원문 / **중** = 현행 여부)

| 항목 | 내용 | 출처 |
|---|---|---|
| 환경변수 | **`AMP_TOOLBOX`** — 디렉터리 경로를 담는다. 여러 개를 콜론으로 이어 붙일 수 있고 **앞쪽이 우선**("Order matters: prefer tools in the repo over global tools") | `/news/toolboxes` (2025-08-29), `/news/more-tools-for-the-agent` (2025-10-22) |
| 예시 값 | `export AMP_TOOLBOX="$PWD/.amp/tools:$HOME/.config/amp/tools"` | `/news/more-tools-for-the-agent` |
| 도구 형태 | 디렉터리 안의 **실행 파일**(UNIX 스타일 프로그램). 시작 시 Amp이 `TOOLBOX_ACTION=describe`로 실행 → 도구가 `name`·`description`·`args`를 담은 JSON을 stdout에 쓰고 그것이 시스템 프롬프트에 들어간다. 에이전트가 호출하면 `TOOLBOX_ACTION=execute`로 다시 실행하고 **호출 인자는 stdin으로** 넘긴다 | `/news/toolboxes` |
| CLI | `amp tools make` (템플릿에서 예제 도구 생성), `amp tools show` (설명·입력 스키마 확인), `amp tools use` (실행/테스트), `amp tools list` (내장 도구 목록) | `/news/more-tools-for-the-agent`, `/docs/tools` |

현행 여부 주의 (**중**): 현재 Amp 매뉴얼 사이드바와 `/docs/markdown/tools`에는 **toolbox 항목이 없고** `AMP_TOOLBOX`도 등장하지 않는다(`/docs/tools`는 `amp tools list`만 언급). 커스텀 도구를 다루는 현행 문서 페이지는 Plugins(`amp.registerTool`)다. 공식 릴리스 노트에서 toolbox 제거를 공표한 문서는 찾지 못했으므로 **"공지에는 있으나 현행 문서에 반영되지 않음"**으로 적는 것이 정확하다. (서드파티 `amp-contrib` 저장소는 스스로 "not built-in Amp features"라고 밝히므로 근거로 쓰지 않았다.)

**(3) 그 밖에 사용자가 보는 확장 접점** (**강**): `@ampcode/plugin` 타입 참조는 `/docs/plugin-api`. 플러그인 호스팅 저장소 제한은 파일 10 MiB / 플러그인 25 MiB / 저장소 25 MiB(초과 시 push는 성공해도 로드되지 않는다).

#### C.4 지시·규칙 파일 — `AGENTS.md` **지원**

(**강**, `/docs/customize/agents-md` lastModified 2026-11-13)

| 파일 / 범위 | 내용 |
|---|---|
| `AGENTS.md` (cwd, 상위 디렉터리, 서브트리) | cwd(또는 에디터 워크스페이스 루트)와 **상위 디렉터리(`$HOME`까지)의 `AGENTS.md`는 항상 포함**. 서브트리의 `AGENTS.md`는 **에이전트가 그 서브트리의 파일을 읽을 때 포함** |
| 사용자 전역 | `$HOME/.config/amp/AGENTS.md`, `$HOME/.config/AGENTS.md` — 있으면 항상 포함 |
| 시스템 전역 | `/etc/ampcode/AGENTS.md`, `/Library/Application Support/ampcode/AGENTS.md`, `%ProgramData%\ampcode\AGENTS.md` |
| 웹앱 개인 전역 | Settings → **Instructions** → **Global AGENTS.md** |
| 워크스페이스 전역 | Workspace Settings → **Instructions** → **Global AGENTS.md** (관리자). 서브에이전트·Puck·raw custom agents에는 적용되지 않음 |
| 폴백 파일명 | 원문: "If no `AGENTS.md` exists in a directory, but a file named `AGENT.md` (without an `S`) or `CLAUDE.md` does exist, that file will be included." → **`CLAUDE.md`를 폴백으로 읽는다**(단 `AGENTS.md`가 이미 있으면 그 디렉터리에서는 읽지 않는다) |
| 우선순위 | "Amp includes workspace guidance before personal and repository guidance." 나머지 전체 순서는 **자료에 없음** |
| 끄기 | `AMP_IGNORE_GUIDANCE_FILES` — 콜론(`:`) 구분 glob 목록, 절대경로에 매칭, 구분자는 `/`, `**`로 디렉터리 횡단. 예: `AMP_IGNORE_GUIDANCE_FILES="$HOME/.config/amp/AGENTS.md:$HOME/.config/AGENTS.md" amp -x "do the thing"`. `'*'`로 전부 무시. 무시된 파일도 도구로 명시적으로 읽는 건 가능 |
| 다른 파일 끌어오기 | agent 파일 안에서 **`@`멘션**: `See @doc/style.md and @specs/**/*.md.` 상대경로는 멘션한 파일 기준, `@~/some/path`는 홈 디렉터리, **절대경로는 미지원**, 코드 블록 안의 멘션은 무시, glob 지원 |
| 조건부 적용 | 멘션된 파일의 YAML frontmatter에 **`globs`**를 두면 Amp이 그 glob에 맞는 파일을 읽었을 때만 포함된다 (예: `globs: ['**/*.ts','**/*.tsx']`). glob은 `./`·`../`로 시작하지 않으면 암묵적으로 `**/`가 붙는다 |
| 생성 | `AGENTS.md`가 없으면 Amp이 만들어 주겠다고 제안한다. "Update AGENTS.md based on what I told you in this thread"처럼 부탁해도 된다 |

Claude Code 에이전트로 돌리는 스레드에도 개인·워크스페이스 Global AGENTS.md가 적용된다.

---

## 3. 두 하니스의 성격 차이 (해석)

아래는 위 사실들에 대한 **나의 해석**이다.

**Aider는 "사용자가 컨텍스트를 손으로 조립하는 편집기"다.** 42개 슬래시 명령 대부분이 컨텍스트 관리(`/add`, `/read-only`, `/drop`, `/ls`, `/tokens`, `/reset`)와 git(`/commit`, `/diff`, `/undo`)에 쓰인다. 외부 세계와 닿는 지점은 `/run`·`/test`·`/git`·`/web` 네 개로 끝이고, 그조차 사용자가 매번 명령을 쳐야 열린다. 모델이 스스로 도구를 골라 쓰는 루프가 없으니 MCP·Skills가 끼어들 자리도 없다. 확장은 명령 시퀀스 배치(`/load`)와 설정 파일(`.aider.conf.yml`)과 참고 문서(`CONVENTIONS.md`)뿐이고, **자동으로 읽히는 규칙 파일이 하나도 없다**는 점이 성격을 잘 드러낸다. 규칙조차 사용자가 `--read`로 지목해야 들어간다. 저장소가 2026-05 이후 멈춰 있고 MCP 요청 이슈(#2525, 👍 139)가 2년 넘게 메인테이너 응답 없이 열려 있다는 사실은, 이것이 과도기 상태가 아니라 **그 설계에 머문 결과**로 읽힌다.

**Amp은 반대쪽 극단, "관리되는 에이전트 플랫폼"이다.** 기본값이 "도구 실행 전에 묻지 않음"이고, 사용자가 손대는 곳은 개별 호출 승인이 아니라 **정책**이다: `amp.mcpPermissions` 규칙, 도구별 Allow/Ask First/Disabled, 워크스페이스 서버 신뢰 승인(`amp mcp approve`), 엔터프라이즈 MCP Registry 허용 목록, 관리자 배포 `managed-settings.json`. 확장 체계도 "파일 한 장"이 아니라 코드와 저장소다 — 플러그인은 TypeScript 모듈이고, 스킬·플러그인은 개인/워크스페이스 **Git 저장소**에 발행되며 push가 곧 배포다. 흥미롭게도 Amp은 **MCP를 전역에 추가하는 것을 권하지 않는다**("we recommend bundling MCP servers in skills via `mcp.json`"). 토큰 비용 때문에 MCP를 스킬 안으로 밀어넣고 `includeTools`로 깎는 것이고, 원격 MCP 도구는 평평한 목록이 아니라 `tool_search`/`code_exec`로 꺼내 쓴다. 즉 Amp에서 MCP와 Skills는 별개 기능이 아니라 **Skills가 MCP의 로딩 단위**가 되어 있다. 또 하나 특이한 선택은 입력 UX다. 2025-10-28에 슬래시 메뉴를 **커맨드 팔레트**(<kbd>Ctrl+O</kbd>)로 바꾸고, 2026-01-29에는 커스텀 슬래시 명령 자체를 없애며 스킬로 흡수했다. 그 결과 Amp에는 "내장 슬래시 명령 목록"이라는 것이 존재하지 않는다. `/`는 여전히 치지만 그건 팔레트를 여는 트리거이고, `skills: list`·`plugins: reload`·`settings: show managed`처럼 `네임스페이스: 동작` 꼴 항목을 고르게 된다.

**MCP·Skills를 아예 안 하는 하니스는 사용자에게 어떻게 보이는가.** 겉보기에는 오히려 단순하고 예측 가능해 보인다. 배울 것은 슬래시 명령 목록 하나뿐이고, 설정 파일은 `.aider.conf.yml` 하나, 서버·토큰·OAuth·승인 정책·허용 목록 같은 개념이 없다. 서버가 죽어서 도구가 사라지는 일도, 도구 정의가 컨텍스트를 먹어 모델이 헤매는 일도 없다. 대가는 **일이 늘어난다는 것**이다. Jira 티켓이나 Figma 파일이나 사내 로그를 보여주려면 사용자가 직접 복사해 오거나 `/run`으로 긁어와야 하고, 반복 작업을 "스킬"로 굳혀 두었다가 이름으로 부르는 것이 불가능해 매번 같은 지시를 다시 적거나 `/load` 스크립트를 손으로 유지해야 한다. 팀원과 작업 방식을 공유하는 단위도 설치 가능한 패키지가 아니라 "저장소에 커밋한 마크다운 파일 + 그걸 `--read`로 읽으라는 구두 합의"에 머문다. 그리고 미지원이 **"안전해서"가 아니라 "없어서"**라는 점이 중요하다. `/run`은 임의 셸 명령을 실행하고 `--yes-always`는 모든 확인을 건너뛰므로, Amp가 `amp.mcpPermissions`나 승인 다이얼로그로 다루는 위험이 Aider에서는 **아예 다뤄지지 않는다**. 사용자 관점의 차이는 "기능이 적다"가 아니라, **확장과 통제를 하니스에 맡길 수 있는가, 아니면 사용자 머리와 손에 남는가**다.

---

## 4. 근거 링크 모음

### Aider (태그 고정 `v0.86.0` / `a4be6ccd87ebaa59b361f3f028d116ce1761b626`)

- 내장 명령 목록: https://github.com/Aider-AI/aider/blob/v0.86.0/aider/website/docs/usage/commands.md · https://aider.chat/docs/usage/commands.html
- 명령 정의 코드: https://github.com/Aider-AI/aider/blob/v0.86.0/aider/commands.py
- CLI 옵션 정의: https://github.com/Aider-AI/aider/blob/v0.86.0/aider/args.py · 문서 https://github.com/Aider-AI/aider/blob/v0.86.0/aider/website/docs/config/options.md
- conventions: https://github.com/Aider-AI/aider/blob/v0.86.0/aider/website/docs/usage/conventions.md · https://aider.chat/docs/usage/conventions.html · 모음 https://github.com/Aider-AI/conventions
- YAML 설정: https://github.com/Aider-AI/aider/blob/v0.86.0/aider/website/docs/config/aider_conf.md · 샘플 https://github.com/Aider-AI/aider/blob/v0.86.0/aider/website/assets/sample.aider.conf.yml
- 이슈: [#2525](https://github.com/Aider-AI/aider/issues/2525) · [#3658](https://github.com/Aider-AI/aider/issues/3658) · [#4506](https://github.com/Aider-AI/aider/issues/4506) · [#5192](https://github.com/Aider-AI/aider/issues/5192) · [#894](https://github.com/Aider-AI/aider/issues/894) · [#4235](https://github.com/Aider-AI/aider/issues/4235) · [#4363](https://github.com/Aider-AI/aider/issues/4363)

### Amp (공식 문서·공개 릴리스 노트만)

- 매뉴얼: https://ampcode.com/manual · 문서 색인 https://ampcode.com/llms.txt
- MCP: https://ampcode.com/docs/customize/mcp (원문 https://ampcode.com/docs/markdown/customize/mcp)
- Skills: https://ampcode.com/docs/customize/skills (원문 .../markdown/customize/skills)
- Plugins: https://ampcode.com/docs/customize/plugins · Plugin API https://ampcode.com/docs/plugin-api
- Global Plugins & Skills: https://ampcode.com/docs/customize/global-plugins-and-skills
- AGENTS.md: https://ampcode.com/docs/customize/agents-md
- Tools: https://ampcode.com/docs/tools
- CLI: https://ampcode.com/docs/cli · 키바인딩 https://ampcode.com/docs/cli/keybindings · 설정 https://ampcode.com/docs/cli/settings
- 설정 JSON 스키마: https://ampcode.com/cli-settings.schema.json
- 엔터프라이즈 MCP 허용 목록: https://ampcode.com/docs/enterprise/mcp-registry-allowlist
- 릴리스 노트: https://ampcode.com/news/streamable-mcp (2025-07-08) · https://ampcode.com/news/tool-level-permissions (2025-08-07) · https://ampcode.com/news/mcp-permissions (2025-08-25) · https://ampcode.com/news/toolboxes (2025-08-29) · https://ampcode.com/news/more-tools-for-the-agent (2025-10-22) · https://ampcode.com/news/command-palette (2025-10-28) · https://ampcode.com/news/agent-skills (2025-12-10) · https://ampcode.com/news/lazy-load-mcp-with-skills (2026-01-08) · https://ampcode.com/news/slashing-custom-commands (2026-01-29) · https://ampcode.com/news/npm-package-changes (2026-05-14)
- npm 메타데이터: `npm view @ampcode/cli` / `npm view @sourcegraph/amp` (설치·실행하지 않음)
- 확인 실패: https://ampcode.com/news/user-invokable-skills → HTTP 404 (`{"error":"not_found"}`), `/news` 색인에도 없음

## 변경 이력

- 2026-12-02: Aider v0.86.0과 Amp(비공개 소스, 공식 문서 기준) 조사 최초 작성
