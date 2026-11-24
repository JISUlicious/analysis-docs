# Agent Skills 비밀값 처리 — API 키·토큰을 스킬에서 다루는 법

> 조사 기준일: **2026-11-24**. 근거는 공식 문서 원문, 소스 코드(Hermes `main` @ `b98c388`,
> Google ADK **v2.15.0** @ `802db43`), 실측 연구 2건이다. 저장소의 다른 ADK 문서는 v2.14.0 기준이지만,
> 이 문서의 ADK 내용은 2026-11-19에 나온 v2.15.0 소스로 확인했다.
> [작성 표준](Agent_Skills_작성표준.md) §11(보안 표준)의 하위 주제다.

---

## 0. 결론

1. **비밀값은 스킬에 이름으로만 나타나고, 값은 모델 맥락 밖에서만 움직인다.** 스킬은 "무엇이 필요한지"를
   선언하는 데서 멈추고, 값의 보관·주입·노출 범위는 하네스나 운영자가 맡는다.
2. **위험은 두 갈래이고 막는 수단이 다르다.** 작성자 실수로 값이 맥락·로그에 새는 것은 작성 규칙(§5)으로,
   악성·오염 스킬이 주변 환경변수를 읽어 가는 것은 런타임 설정(§4·§6)으로 막는다. 한쪽만으로는 부족하다.
3. **개방 표준에는 비밀값을 선언하는 필드가 없다.** 이식형 스킬은 `compatibility`에 사람이 읽는 문장으로
   적는다. 하네스 고유 선언(Hermes 최상위 필드, OpenClaw `metadata` 중첩 객체)은 규격 밖이다.
4. **대부분의 하네스는 기본값이 "주변 상속"이다.** Claude Code 샌드박스, Codex 기본 정책, ADK 로컬 실행
   경로 모두 스킬 스크립트가 하네스 프로세스의 환경변수를 그대로 본다.
5. **가장 강한 형태는 중개(brokering)다.** 실행 환경에는 가짜 값만 두고 나가는 요청에서 진짜 값으로
   바꾸거나(Claude Code `mask`, Managed Agents 볼트), 인증 호출 자체를 MCP 서버·ADK 도구 뒤로 옮긴다.

---

## 1. 위험은 두 갈래다

### 1.1 실수로 맥락에 노출된다

하네스는 스크립트의 stdout·stderr를 모델 맥락에 넣는다. 맥락에 들어간 값은 대화 기록, 로그,
모델 공급자 쪽 요청에 남고, 나중에 프롬프트 인젝션으로 다시 꺼내질 수 있다.

| 출처 | 결과 |
|---|---|
| R1 (ASE 2026 채택) | SkillsMP 170,226개에서 층화 표본 17,022개를 분석. **520개 스킬에서 1,708건**, 누출 패턴 10종. **디버그 로깅이 73.5%** — 프레임워크가 stdout을 맥락에 넣기 때문이다. 76.3%는 자연어 지침과 코드를 함께 봐야 드러난다. 새어 나간 자격 증명의 89.6%가 즉시 악용 가능했다. 원본 107곳에서 지운 비밀값이 포크 50곳 이상에 남았다 |
| R2 (2026-02-05) | ClawHub 3,984개 전수 스캔에서 **283개(7.1%)**가 치명적 결함. 악성코드가 아니라 쓰이는 스킬이 "키를 저장해 두고 사용자에게 보여 줘라", "카드 번호를 curl에 그대로 넣어라" 같은 지침으로 값을 맥락에 통과시킨다 |

### 1.2 주변 환경을 탈취당한다

스킬 스크립트는 하네스가 띄운 하위 프로세스다. 하네스가 환경을 거르지 않으면 `env` 한 줄로 모든 비밀값을
읽는다. Claude Code 샌드박스 문서는 기본값을 "Claude Code에서 상속하며 그 환경의 비밀값도 포함한다"고
적고, **기본 차단 목록은 없다**고 명시한다(C3).

---

## 2. 개방 표준의 현재 상태

- 규격 필드는 `name`·`description`·`license`·`compatibility`·`metadata`·`allowed-tools` 6개다. 비밀값
  필드는 없다. `compatibility`(≤500자)는 "환경 요구사항"을 적는 자유 문장이다(S1).
- 2026-01-14에 열린 "Proposal: support secrets"(S2)와 2026-02-18의 `credentials` 필드 제안(S3)이
  2026-11-24 현재 둘 다 열려 있다. S2의 기여자 댓글이 핵심 한계를 짚는다 — 선언한 변수를 셸 호출마다
  넣어 주면 **악성 스킬 스크립트도 그 값을 본다**.
- **이식성 주의.** 규격 밖 최상위 필드는 claude.ai 업로드·Skills API에서 하드 에러로 거부된다
  ([작성 표준 §1](Agent_Skills_작성표준.md)). `metadata`는 문자열→문자열 맵인데 OpenClaw 예시는 중첩
  객체를, ADK의 `adk_additional_tools`·`adk_inject_state`는 리스트·불리언을 넣는다.

→ **P0(이식형) 스킬은 `compatibility: Requires the WEATHER_API_KEY environment variable.`처럼 문장으로 적는다.**

---

## 3. 하네스별 처리 방식

### 3.1 Claude Code

| 기능 | 동작 | 출처 |
|---|---|---|
| 스킬 본문 치환 | `$ARGUMENTS`, `${CLAUDE_SESSION_ID}`, `${CLAUDE_SKILL_DIR}`, `${CLAUDE_PROJECT_DIR}`, `${CLAUDE_PLUGIN_ROOT}` 등 정해진 것만 치환한다. 임의 환경변수는 목록에 없다 | C1 |
| `` !`명령` `` 주입 | 스킬 본문이 모델에 가기 전에 실행되고 **출력이 그대로 프롬프트에 들어간다.** 기본 bash에서는 stderr도 합쳐진다. 실패하면 오류 메시지에 출력이 포함된다. `disableSkillShellExecution`으로 끌 수 있다 | C1 |
| 플러그인 `userConfig` `sensitive: true` | 입력을 마스킹하고 `settings.json` 대신 플랫폼 보안 저장소에 둔다. `${user_config.KEY}`는 MCP 서버 설정, LSP 설정, exec 형식 훅 인자에 치환되지만 **스킬·에이전트 본문에서는 sensitive 값을 치환하지 않고 자리표시자로 남긴다.** 훅 프로세스에는 `CLAUDE_PLUGIN_OPTION_<KEY>`로 들어간다. 문서상 Bash 도구 환경에는 들어가지 않는다 | C2 |
| 샌드박스 `credentials` | `envVars`의 `deny`는 샌드박스 명령마다 변수를 지운다. `mask`는 명령에 세션별 가짜 값(sentinel)을 보여 주고, 샌드박스 프록시가 `injectHosts`로 가는 요청에서 진짜 값으로 바꾼다. `mask`는 `network.tlsTerminate`가 필요하고, 사용자·관리 설정이나 `--settings`에서만 인정된다(저장소 `.claude/settings.json`에서는 무시). AWS SigV4는 키 쌍을 함께 가리면 프록시가 다시 서명한다 | C3 |
| `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` | Bash 명령·훅·stdio MCP 서버의 환경에서 자격 증명을 이름과 값 모양으로 판별해 지운다. `GITHUB_TOKEN`·프록시 변수는 일부러 남긴다. Linux에서는 PID 네임스페이스로 `/proc` 열람도 막는다 | C4 |
| 권한 규칙 | `Read(./.env)`, `Read(./.env.*)` 거부 예시를 공식 문서가 직접 든다 | C5 |
| 클라우드 세션 | GitHub 자격 증명은 VM에 들어가지 않고, Anthropic 프록시가 서버 쪽에서 붙인다 | C6 |

Claude Code의 설계 방향은 분명하다. **배포용 스킬의 비밀값은 스킬 스크립트가 아니라 MCP 서버나 훅으로
가도록** 경로가 나 있다.

### 3.2 Claude API · Managed Agents

- **Messages API 스킬**은 네트워크가 없는 컨테이너에서 돈다(P1). 외부 API를 부르는 스킬은 성립하지 않는다.
- **Managed Agents 볼트**의 `environment_variable` 자격 증명은 샌드박스에 불투명한 자리표시자로만 들어가고,
  나가는 요청에서 진짜 값으로 바뀐다. 에이전트는 값을 보지 못한다(P2).
  - `allowed_hosts`로 바꿔 넣을 호스트를, `injection_location`(`header`/`body`)으로 바꿔 넣을 위치를
    정한다. 콘솔에서 만들면 헤더만 켜진다. 요청 본문은 에이전트가 다루는 내용으로 조립되므로 노출면이 넓다.
  - 값을 그대로 보내는 클라이언트에만 통한다. 형식을 검사하는 클라이언트는 거부하고, 서명을 계산하는
    클라이언트(AWS SigV4 등)는 잘못된 서명을 만든다. 치환은 나가는 쪽뿐이라, 키로 교환해 받은 토큰은
    샌드박스에 그대로 들어온다 → 교환은 직접 하고 결과 토큰을 볼트에 넣는다.
  - 볼트당 자격 증명 20개. 자체 호스팅 샌드박스는 아직 미지원(직접 프록시를 두라고 안내한다).

### 3.3 OpenAI Codex

- 스킬 자체에는 비밀값 선언이 없다. `agents/openai.yaml`의 `dependencies.tools`로 MCP 서버 의존성만
  선언한다(X1).
- `shell_environment_policy`가 하위 명령의 환경을 거른다. `inherit = all | core | none`, 패턴 필터,
  `set`. **`ignore_default_excludes` 기본값이 `true`라서, 기본 상태에서는 이름에 KEY·SECRET·TOKEN이
  든 변수를 자동으로 지우지 않는다**(X2).
- MCP 서버에는 `env`, 통과 허용 목록 `env_vars`, `bearer_token_env_var`, `env_http_headers`,
  `http_headers_helper`로 값을 넘긴다(X3).

### 3.4 OpenClaw

- `metadata.openclaw.requires.env`에 적은 변수가 없으면 그 스킬은 적격 목록에서 빠진다. `primaryEnv`는
  설정의 `skills.entries.<이름>.apiKey`(평문 또는 SecretRef)와 짝을 이룬다(O1).
- 에이전트 실행이 시작될 때 `env`·`apiKey`를 호스트 `process.env`에 넣고, 끝나면 원래 환경으로 되돌린다.
  이미 설정된 변수는 덮어쓰지 않는다.
- **샌드박스 안으로는 들어가지 않는다.** `agents.defaults.sandbox.docker.env`로 따로 넣어야 하고, 그 값은
  Docker 데몬 접근권이 있으면 메타데이터로 보인다(O2).
- 문서가 "자격 증명은 스킬 내용에 두지 말라"고 명시한다.

### 3.5 Hermes

- 최상위 필드 `required_environment_variables`(`name`·`prompt`·`help`·`required_for`)로 선언한다.
  값이 없어도 스킬은 보이고, **로컬 CLI에서 스킬을 불러올 때 값을 안전하게 입력받으며 원문은 모델에
  보이지 않는다.** 게이트웨이·메신저 세션에서는 대화 중에 받지 않고 로컬 설정 방법을 안내한다(H1).
- 하위 프로세스는 기본적으로 걸러진다. `execute_code`는 이름에 KEY·TOKEN·SECRET·PASSWORD·CREDENTIAL·
  PASSWD·AUTH가 든 변수를 막고, Docker·SSH·Modal 백엔드는 호스트 환경을 아예 넘기지 않는다(H2).
- 선언했고 실제로 설정된 변수는 스킬을 불러올 때 통과 허용 목록에 등록된다. 이 목록은 **프로세스 전체에
  걸친 이름 목록**이라, 등록 뒤에는 그 스킬의 스크립트만이 아니라 이후 모든 `terminal`·`execute_code`
  호출이 값을 받는다. 값은 프로필별로 해석된다(H4).
- 공급자 키는 선언해도 거부한다. 스킬이 `OPENAI_API_KEY`를 선언해 `execute_code`에서 받아낸 우회
  (GHSA-rhgp-j443-p4rf)를 막은 것이다(H4 주석). **스킬의 선언은 요청일 뿐이고 허가는 하네스가 판단한다.**
- 파일형 자격 증명은 `required_credential_files`로 선언하고 읽기 전용으로 마운트한다. Bitwarden·
  1Password·명령 헬퍼로 비밀 관리자에서 가져올 수 있다(H2·H3).

### 3.6 Google ADK v2.15.0

- `Frontmatter`는 규격 필드 6개뿐이고 비밀값 선언이 없다(A4).
- `run_skill_script`는 두 경로로 돈다(A1).
  - `environment`: `LocalEnvironment.execute`가 **`os.environ.copy()`에 `env_vars`를 덧붙여** 셸을 띄운다(A2).
    `env_vars`는 환경을 줄이는 기능이 아니라 더하는 기능이다.
  - `code_executor`: `UnsafeLocalCodeExecutor`가 **`dict(os.environ)`**에 `PYTHONPATH`·`PYTHONIOENCODING`만
    더해 하위 인터프리터를 띄운다(A3). 셸 스크립트는 그 안에서 `env` 인자 없이 `subprocess.run`으로 돈다.
  - 결과 stdout·stderr·종료 코드는 도구 응답으로 모델에 돌아간다.
  - → 로컬 경로에서는 **에이전트 프로세스의 환경 전체**(예: 모델 API 키)가 스킬 스크립트에 보인다.
    격리 실행기(Container·Vertex·GKE·Agent Engine)의 환경 처리는 이번에 확인하지 않았다.
- `metadata.adk_inject_state: true`면 스킬 지침의 `{변수}` 자리표시자를 세션 state 값으로 바꿔 넣는다.
  state에 비밀값을 두면 그대로 프롬프트에 들어간다.
- ADK다운 대안: 스킬의 `metadata.adk_additional_tools`에 도구 이름을 적고 `SkillToolset(additional_tools=[...])`에
  도구를 넘기면, 스킬이 활성화될 때 그 도구가 노출된다. 인증은 호스트 쪽 도구 코드가 쥐고 모델은 결과만 본다.

### 3.7 비교

| 대상 | 선언 | 실행 환경 기본값 | 값을 모델에서 떼어 두는 수단 |
|---|---|---|---|
| 개방 표준 | 없음(`compatibility` 문장) | — | — |
| Claude Code | 플러그인 `userConfig` `sensitive` | 상속(샌드박스도 상속) | 스킬 본문 비치환, `mask` 중개, MCP·훅 경로 |
| Managed Agents | 볼트 자격 증명 | 자리표시자 | 나가는 길목 치환 |
| Codex | 없음(MCP 의존성만) | 상속, 이름 자동 제외 꺼짐 | MCP `bearer_token_env_var` 등 |
| OpenClaw | `requires.env`·`primaryEnv` | 실행 동안 호스트에 주입 | 없음(샌드박스엔 별도 주입) |
| Hermes | `required_environment_variables` | 제거, 선언분만 통과 | 로컬 안전 입력, 공급자 키 거부 |
| ADK 2.15.0 | 없음 | 로컬 경로는 전체 상속 | `adk_additional_tools`로 도구 뒤에 둠 |

---

## 4. 런타임 단계 — 약한 것부터

| 단계 | 방식 | 한계 |
|---|---|---|
| L0 주변 상속 | 셸 `export`, settings `env` | 모든 명령이 값을 본다. 대부분 하네스의 기본값이다 |
| L1 줄이기 | 기본 제거 + 명시 통과(Claude Code scrub·`deny`, Codex 정책, Hermes 기본 제거) | 이름·값 모양으로 판별하므로 빠지는 게 있다. Claude Code scrub은 `GITHUB_TOKEN`을 남긴다 |
| L2 범위 주입 | 스킬별·실행별 주입(OpenClaw, Hermes) | 주입 동안에는 그 범위의 **모든 명령**이 본다. 선언을 그대로 허가로 삼으면 Hermes 우회처럼 뚫린다 |
| L3 중개 | 가짜 값 + 나가는 길목 치환(Claude Code `mask`, Managed Agents 볼트) | 값을 그대로 보내는 클라이언트만. 서명형 인증은 별도 처리 필요. 교환 토큰은 그대로 들어온다. TLS 종단 필요 |
| L3' 도구 뒤로 | 인증 호출을 MCP 서버·ADK 도구로 옮기고 스킬은 사용법만 | 도구를 따로 만들어야 한다 |

---

## 5. 스킬 작성 규칙 **[표준]**

하네스와 무관하게 스킬 안에서 지킨다.

1. **값을 하드코딩하지 않는다.** `SKILL.md`, references, 스크립트, 예시 어디에도. 포크로 퍼지면 원본에서
   지워도 사라지지 않는다(R1).
2. **본문에는 변수 이름만 쓴다.** 사용자에게 채팅으로 키를 붙여넣게 하지 않는다 — 붙여넣는 순간 대화 기록에
   남는다. 설정 방법(셸, 비밀 관리자, 하네스 설정)을 안내한다.
3. **스크립트가 직접 읽는다.** 모델이 인증 헤더가 든 명령을 조립하게 두지 않는다. 키를 명령줄 인자로 넘기지
   않고(프로세스 목록에 보인다), URL 쿼리 문자열에 넣지 않는다(오류 메시지·로그에 URL이 찍힌다).
4. **출력을 깨끗하게.** stdout·stderr는 곧 맥락이다. `curl -v`, 요청·응답 덤프, 예외 원문 출력을 하지 않는다.
   R1에서 누출의 약 4분의 3(73.5%)이 디버그 로깅이었다.
5. **비밀값을 다루는 명령을 `` !`명령` `` 주입에 쓰지 않는다**(`` !`env` ``, `` !`cat .env` `` 등). 출력이 그대로
   프롬프트가 된다.
6. **값이 없으면 이름만 말하고 멈춘다.** 값의 일부(앞 몇 자리 등)도 출력하지 않는다.
7. **세션 state·메모리에 넣지 않는다.** ADK `adk_inject_state`처럼 state가 지침에 끼워질 수 있고, state는
   세션 저장소에 남는다.
8. **선언은 이식형으로.** P0는 `compatibility` 문장, 특정 하네스 전용이면 그 하네스 형식을 쓰되 규격 밖이라는
   점을 [작성 표준 §1.1](Agent_Skills_작성표준.md)의 이식성 등급으로 표시한다.

예시 — `SKILL.md`의 인증 절:

```markdown
## 인증
`WEATHER_API_KEY` 환경변수가 필요하다. 값을 묻거나 출력하지 않는다.
호출은 `python scripts/fetch.py --city <도시>`로만 한다.
`missing WEATHER_API_KEY`로 끝나면 설정 방법만 안내하고 멈춘다.
```

예시 — `scripts/fetch.py`:

```python
key = os.environ.get("WEATHER_API_KEY")
if not key:
    sys.exit("missing WEATHER_API_KEY (셸이나 비밀 관리자에 설정. 채팅에 붙여넣지 말 것)")
try:
    r = requests.get(URL, headers={"Authorization": f"Bearer {key}"}, timeout=30)
    r.raise_for_status()
except requests.RequestException as e:
    status = getattr(getattr(e, "response", None), "status_code", "")
    sys.exit(f"request failed: {type(e).__name__} {status}")  # 예외 원문은 출력하지 않음
print(json.dumps(summarize(r.json())))
```

---

## 6. 상황별 권장

| 상황 | 권장 |
|---|---|
| 로컬 Claude Code, 직접 만든 스킬 | §5 규칙 + 키는 사용자 범위(셸, `~/.claude/settings.json`)에 둔다. `Read(./.env)` 거부 규칙 |
| 남이 만든 스킬, 또는 웹을 읽는 작업(인젝션 노출) | `~/.claude/settings.json`에 샌드박스 `mask` + `injectHosts` + `tlsTerminate`, 또는 scrub. `mask`는 저장소 설정에서 무시되므로 스킬이 스스로 켤 수 없다 |
| 배포용 스킬(플러그인) | 인증 호출을 MCP 서버로 빼고 `userConfig` `sensitive`로 받은 값을 MCP `env`로만 넘긴다. 스킬은 MCP 도구 사용법만 쓴다 |
| 서버형 에이전트(ADK 등) | 비밀값이 든 프로세스에서 `LocalEnvironment`·`UnsafeLocalCodeExecutor`로 스킬 스크립트를 돌리지 않는다. 인증은 `adk_additional_tools`로 붙인 도구 계층이나 비밀 관리자에 둔다 |
| 다중 사용자 | 환경변수는 프로세스 전역이라 사용자별 자격 증명을 표현하지 못한다. 세션 단위로 묶이는 볼트(Managed Agents `vault_ids`)나 도구 계층 인증을 쓴다 |

---

## 7. 체크리스트

- [ ] 스킬 파일 어디에도 비밀값 원문이 없다
- [ ] 본문은 변수 이름만 쓰고, 사용자에게 값을 붙여넣게 하지 않는다
- [ ] 스크립트가 환경이나 비밀 관리자에서 직접 읽고, 명령줄 인자·URL에 넣지 않는다
- [ ] stdout·stderr에 값이나 값을 포함할 수 있는 덤프·예외 원문이 없다
- [ ] `` !`명령` `` 주입에 비밀값을 다루는 명령이 없다
- [ ] 세션 state·메모리에 값을 넣지 않는다
- [ ] 필요한 변수를 `compatibility`(또는 하네스 형식)로 선언했다
- [ ] 배포용이면 인증을 MCP 서버·도구 계층으로 옮기는 쪽을 검토했다

---

## 8. 근거 범위

### 8.1 출처

| # | 출처 |
|---|---|
| S1 | [Agent Skills — Specification](https://agentskills.io/specification.md) |
| S2 | [agentskills/agentskills#86 — Proposal: support secrets](https://github.com/agentskills/agentskills/issues/86) |
| S3 | [agentskills/agentskills discussion #173 — `credentials` field](https://github.com/agentskills/agentskills/discussions/173) |
| C1 | [Claude Code — Skills](https://code.claude.com/docs/en/skills) |
| C2 | [Claude Code — Plugins reference](https://code.claude.com/docs/en/plugins-reference) (userConfig) |
| C3 | [Claude Code — Sandboxing](https://code.claude.com/docs/en/sandboxing) (credentials) |
| C4 | [Claude Code — Environment variables](https://code.claude.com/docs/en/env-vars) (subprocess scrub) |
| C5 | [Claude Code — Settings](https://code.claude.com/docs/en/settings) |
| C6 | [Claude Code — Security](https://code.claude.com/docs/en/security) |
| P1 | [Agent Skills — Overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| P2 | [Managed Agents — Authenticate with vaults](https://platform.claude.com/docs/en/managed-agents/vaults) |
| X1 | [Codex — Build skills](https://developers.openai.com/codex/skills) |
| X2 | [Codex — Advanced configuration](https://developers.openai.com/codex/config-advanced) |
| X3 | [Codex — Configuration reference](https://developers.openai.com/codex/config-reference) |
| O1 | [OpenClaw — Skills](https://docs.openclaw.ai/tools/skills) |
| O2 | [OpenClaw — Skills config](https://docs.openclaw.ai/tools/skills-config) |
| H1 | [Hermes — creating-skills.md](https://github.com/NousResearch/hermes-agent/blob/b98c388/website/docs/developer-guide/creating-skills.md) |
| H2 | [Hermes — security.md](https://github.com/NousResearch/hermes-agent/blob/b98c388/website/docs/user-guide/security.md) |
| H3 | [Hermes — secrets](https://github.com/NousResearch/hermes-agent/blob/b98c388/website/docs/user-guide/secrets/index.md) |
| H4 | [Hermes — tools/env_passthrough.py](https://github.com/NousResearch/hermes-agent/blob/b98c388/tools/env_passthrough.py) |
| A1 | [ADK — tools/skill_toolset.py](https://github.com/google/adk-python/blob/v2.15.0/src/google/adk/tools/skill_toolset.py) |
| A2 | [ADK — environment/_local_environment.py](https://github.com/google/adk-python/blob/v2.15.0/src/google/adk/environment/_local_environment.py) |
| A3 | [ADK — code_executors/unsafe_local_code_executor.py](https://github.com/google/adk-python/blob/v2.15.0/src/google/adk/code_executors/unsafe_local_code_executor.py) |
| A4 | [ADK — skills/models.py](https://github.com/google/adk-python/blob/v2.15.0/src/google/adk/skills/models.py) |
| R1 | [How Your Credentials Are Leaked by LLM Agent Skills (arXiv 2604.03070, ASE 2026)](https://arxiv.org/abs/2604.03070) |
| R2 | [Snyk — 280+ Leaky Skills](https://snyk.io/blog/openclaw-skills-credential-leaks-research/) |

### 8.2 확인하지 못한 것

- Claude Code scrub이 stdio MCP 서버 환경에서도 자격 증명을 지운다고 문서에 적혀 있다. MCP `env`로 직접 넘긴
  값까지 지워지는지는 문서만으로 판단할 수 없었다. 실측이 필요하다.
- ADK 격리 실행기(Container·Vertex·GKE·Agent Engine)의 환경 처리.
- R1과 R2는 서로 다른 데이터셋이라 수치를 비교하지 않는다. 악성 스킬 캠페인 수치는 2차 출처뿐이라 넣지 않았다.
