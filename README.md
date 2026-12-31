# Analysis Docs

코드/프레임워크 동작 분석 문서 모음. 주제별로 디렉터리를 나눠 정리한다.

```
google-adk/
├── planreact-planner/   PlanReActPlanner — 프롬프트가 단계별로 어떻게 변하는가
├── agent-tool/          AgentTool — 에이전트를 도구로 감쌌을 때의 동작
├── web-server/          AdkWebServer — 세션 라이프사이클·메모리, 잔존 실행 관측
├── classifiers/         결정 모델 분류기 — Decisions · SystemOne API 도입 현황
├── releases/            릴리스·개발 운영 현황 — 주기, 깨지는 변경, 기여 구조
├── migration/           저장소 문서의 2.x 격차 점검 — 1.26.0 문서 ↔ v2.14.0
├── architecture/        설계 개념 — 1.x↔2.x, 그래프와 에이전트 루프의 자리
└── prompt-pipeline/     프롬프트 파이프라인 — 사용자 입력이 모델 요청이 되기까지(v2.15.1)
mcp/                     MCP(Model Context Protocol) — 개념·구조·다이어그램
a2a/                     A2A(Agent2Agent) — 동작 원리와 한계 분석, 하네스와 시장의 채택 현황
freebuff/                Freebuff — 무료 AI 코딩 에이전트의 경제 구조 분석
agent-skills/            Agent Skills — 작성 표준·검증기·템플릿·비밀값 처리
agentic-analysis/        에이전틱 데이터 분석·RCA — 기법별 적용 지형, 연구 조사, SECOM 실행 검증
memory/                  Python 웹서버 메모리 관리 — 기본 · MCP 서버(2.0+) · Google ADK(1.x/2.x)
agent-modules/           에이전트 구현 모듈 대응표 · 하니스 확장(MCP·Skills·플러그인) 사용자 기능과 실제 사례
```

---

# Google ADK (Python)

분석 기준 버전: 1~3절 **v1.26.0** (`google/adk-python`, 태그 `427a983b`) · 4~7절 **v2.14.0** (`main` @ `1cb926d`, 2026-11-09 조사)

> 1~3절은 1.26.0 기준이고 **1.x 라인은 유지보수 백포트만 받는다**(최신 [v1.40.0](https://github.com/google/adk-python/releases/tag/v1.40.0), 2026-12-18). 2.x에서 무엇이 달라졌는지는 6절에 판정별로 정리해 두었다.

## 1. PlanReActPlanner — 단계별 프롬프트 변화

📁 [`google-adk/planreact-planner/`](google-adk/planreact-planner/)

사용자 요청이 들어온 순간부터 최종 답변까지, **LLM이 보는 프롬프트가 단계별로 어떻게 변하는지** 소스 코드 기준으로 추적한 분석.

**읽는 순서**

| # | 문서 | 내용 |
|---|---|---|
| 0 | [분석보고서](google-adk/planreact-planner/PlanReActPlanner_분석보고서.md) | 전체 개요 · 호출 체인 · 종합 요약 (여기부터) |
| 1 | [단계 1 · 주입 프롬프트](google-adk/planreact-planner/PlanReActPlanner_단계1_주입프롬프트.md) | planner가 system_instruction에 주입하는 실제 프롬프트 원문 |
| 2 | [단계 2 · 응답 파싱](google-adk/planreact-planner/PlanReActPlanner_단계2_응답파싱.md) | LLM 응답의 태그 파싱과 `thought=True` 마킹 (누가 만드는가) |
| 3 | [단계 3 · 스텝 전환 / thought 언마킹](google-adk/planreact-planner/PlanReActPlanner_단계3_스텝전환_thought언마킹.md) | 툴 실행 → contents 재조립 → thought 언마킹 |
| 4 | [단계 4 · 루프 종료 / 최종답변](google-adk/planreact-planner/PlanReActPlanner_단계4_루프종료_최종답변.md) | `/*FINAL_ANSWER*/` split → 루프 종료 → 세션 저장 |
| 5 | [단계 5 · 두 번째 사이클](google-adk/planreact-planner/PlanReActPlanner_단계5_두번째사이클.md) | 다음 사용자 턴에서의 재진행 |
| 6 | [부록 · 단계별 프롬프트/응답 트레이스](google-adk/planreact-planner/PlanReActPlanner_단계별_프롬프트_응답_트레이스.md) | 실제 ADK instruction 포함 프롬프트 전문 + 스텝별 예상 응답 + 1·2턴 태그 내용 변화 |

**다이어그램** (draw.io — [app.diagrams.net](https://app.diagrams.net) 또는 VS Code Draw.io Integration 확장으로 열기)

| 파일 | 내용 |
|---|---|
| [전체 흐름도](google-adk/planreact-planner/PlanReActPlanner_flow.drawio) | 요청 → 전처리/주입 → LLM → 후처리/파싱 → 툴 loop → 최종답변 → 다음 사이클 |
| [태그 내용 변화표](google-adk/planreact-planner/PlanReActPlanner_태그내용변화.drawio) | 1·2턴에 걸친 각 태그(PLANNING/ACTION/REASONING/REPLANNING/FINAL_ANSWER)의 append-only 누적 |

### 핵심 요약

- PlanReActPlanner는 **모델 내장 thinking 없이** 태그(`/*PLANNING*/`, `/*REASONING*/`, `/*ACTION*/`, `/*REPLANNING*/`, `/*FINAL_ANSWER*/`) 기반으로 동작.
- **system 지침은 매 스텝 동일하게 재부착(정적)**, 실제로 변하는 것은 **contents(대화 히스토리) 누적**.
- 계획/추론 텍스트는 **사용자에겐 thought로 접히지만, 다음 스텝에서 모델에겐 평문으로 재노출**(마킹 → 언마킹 2단 구조).
- 프레임워크는 태그 블록 내용을 **편집하지 않음**(append-only, 동결).
- system_instruction 조립 순서: `agent 지침 → identity → planning → sub-agent(전송대상) 목록 → skills`.

## 2. AgentTool — 에이전트를 도구로 감쌌을 때

📁 [`google-adk/agent-tool/`](google-adk/agent-tool/)

| 문서 | 내용 |
|---|---|
| [AgentTool 동작 분석](google-adk/agent-tool/AgentTool_동작분석.md) | `AgentTool(LlmAgent)` 의 동작을 일반 agent 흐름 및 sub-agent 전송과 **대비**해 정리 |
| [AgentTool + SkillToolset 폭주 루프→OOM 원인 분석](google-adk/agent-tool/AgentTool_SkillToolset_OOM_원인분석.md) | 무한 재시도 루프 + AgentTool의 은폐/상한 리셋/빈-결과 재호출 구조(코드 사실·실측), upstream 수정 버전 매트릭스, 검증된 완화책 |
| [폭주 루프 재현 번들](google-adk/agent-tool/repro/) | 재현 스크립트(`repro_oom.py`, mock LLM·워치독 내장) + 셋업/시나리오/실측 결과/검증된 완화책 |

### 핵심 요약

- AgentTool은 에이전트를 부모 LLM의 **함수(tool)** 로 노출하고, 호출되면 **격리된 Runner/세션에서 자식을 완주**시킨 뒤 **마지막 응답 텍스트만 function_response로 반환**한다 (블랙박스 위임).
- **sub-agent 전송과의 차이**: 전송은 *대화 주체 교체*(컨텍스트 공유·제어권 이전), AgentTool은 *위임 후 결과 회수*(세션 격리·부모가 제어권 유지).
- 상태는 **양방향** — 시작 시 부모 state 복사 입력, 실행 중 자식 `state_delta`를 부모로 역전파.
- **tool 이름 = `agent.name`**, 설명 = `agent.description` (별도 rename 옵션 없음).
- 리소스: 아티팩트·자격증명은 공유, **메모리·세션은 격리**, 플러그인은 `include_plugins`로 선택.

## 3. AdkWebServer — 세션 라이프사이클과 메모리 관측

📁 [`google-adk/web-server/`](google-adk/web-server/)

| 문서 | 내용 |
|---|---|
| [세션 라이프사이클 · 메모리 분석](google-adk/web-server/AdkWebServer_세션_라이프사이클_메모리분석.md) | 마스터/스냅샷 구조(재사용 없음은 의도), 요청 스코프 객체 회수 실측, InMemory↔Database 성장 벡터 비교, `delete_session` 계약, cleanup 권고 |
| [잔존 실행 관측 구현명세](google-adk/web-server/AdkWebServer_잔존실행_관측_구현명세.md) | RunTrackerPlugin·객체 프로브·디버그 API·주기 메모리 census(C1~C5) 명세 — **1.26.0 실검증 완료(9/9)**, 구현 함정 2건 반영 |
| [참조 구현 + 검증 테스트](google-adk/web-server/test_runtracker.py) | 명세의 참조 구현과 T1~T6 검증 스크립트 (mock LLM, 네트워크 불필요) |

### 핵심 요약

- 세션 스냅샷을 매 요청 새로 만드는 것은 **격리를 위한 의도된 설계**이며, 정상 경로에서 요청 스코프 객체는 **전부 회수됨** (weakref/gc 실측).
- "잔존 인스턴스"는 **잔존 실행(버려진 `/run_sse` 등)의 그림자** — 실행 중 invocation당 `Session 1 + InvocationContext 2`, 종료 시 수 턴 내 회수.
- 실제 성장 벡터: **(A)** InMemory 마스터 무한 성장(evict 없음) **(B)** 끊긴 요청의 잔존 실행(1.x는 `/run`에서 확인, 2.x는 `/run` v2.2.0·`/run_sse` v2.14.0에서 해소) **(C)** 요청당 전체 히스토리 로드.
- 관측 체계: after_run이 finally가 아닌 성질을 이용한 RunTracker 판정(**1.x 전제** — 2.x는 클라이언트 끊김에도 after_run을 호출하므로 명세 §9 참조) + 코루틴 객체 열거 기반 정지 지점 덤프(`Task.get_stack()`·FrameType 열거는 함정) + 주기 census로 점진 증가 귀속.

## 4. 결정 모델 분류기 — Decisions API · SystemOne API

📁 [`google-adk/classifiers/`](google-adk/classifiers/)

| 문서 | 내용 |
|---|---|
| [결정 모델 분류기 도입 현황](google-adk/classifiers/결정모델_분류기_도입현황.md) | `labs.classifiers` 공통층(질문·답 타입, `ClassifierNode`), TypeSafe `/v1/systemone`·OpenAI `/v1/decisions` 어댑터 비교, 커밋→릴리스 타임라인, 도입 깊이 4가지 사실, 언어별 격차, 적용 권고 |

### 핵심 요약

- **두 API는 ADK 것이 아니다.** `/v1/systemone`은 TypeSafe(Jev), `/v1/decisions`는 OpenAI(`gpt-6-luna` 전용)의 결정 모델 엔드포인트이고, ADK는 이를 `BaseClassifier` 어댑터로 감쌌다.
- 공통층이 먼저(2026-10-14), 어댑터가 뒤 — **TypeSafe는 v2.13.0**(의존성 없음, `httpx`+`tenacity`), **OpenAI Decisions는 v2.14.0**(`google-adk[openai]` 필요).
- 질문은 `Choice`/`Binary`/`Score`, 답은 라벨별 확률 + 질문 단위 `RefusalAnswer`. `ClassifierNode`가 그 답을 워크플로 경로로 쓴다.
- **도입 깊이는 아직 얕다**: `FeatureStage.EXPERIMENTAL`, `src/` 안 사용처 0(샘플 2개뿐), `adk-docs`에 개념 문서 없음, 예고된 `DecisionGemma`는 코드에 없음.
- 커뮤니티의 벤더 전용 PR(`#7235`)을 닫고 provider-agnostic 설계로 다시 만든 것이 이 영역의 설계 근거 기록이다. 이미지 입력 요청(`#7742`)은 코드 반영 없이 닫혀 **텍스트/JSON만** 가능.
- 권고: `LlmClassifier`로 **인터페이스만 먼저 채택**하면 나중에 어댑터를 바꿔도 그래프 코드는 그대로다.

## 5. 릴리스·개발 운영 현황

📁 [`google-adk/releases/`](google-adk/releases/)

| 문서 | 내용 |
|---|---|
| [v2.14.0 릴리스·개발 운영 현황](google-adk/releases/v2.14.0_릴리스_개발운영_현황.md) | 릴리스 주기와 1.x 유지보수 상태, v2.14.0 stable 승격 물결, 깨지는 변경·조용한 동작 변경 목록, 이슈/PR 수치를 읽는 법(copybara 내부 개발), 열린 RFC, 언어별 트랙 |

### 핵심 요약

- **약 2주 주기 마이너 릴리스**. 조사 시점 최신 v2.14.0(2026-11-07), 2026-12-31 현재 v2.17.1. **1.x는 동결이 아니라 유지보수 트랙**이다 — v1.39.1(2026-08-27) 이후 약 4개월 만에 [v1.40.0](https://github.com/google/adk-python/releases/tag/v1.40.0)이 보안·모델 호환 백포트로 나왔다. 신규 기능은 대부분 2.x 전용(`v1`에 `labs`가 없음).
- v2.14.0의 주제는 **대규모 stable 승격**(실행환경·A2A·평가·코어 26개 모듈 + 툴셋/통합 16개). ⚠️ 승격된 16개는 `ADK_DISABLE_*`·`--disable_features`가 **경고 없이 무시**된다.
- 업그레이드 시 걸리는 것: **`Enum` 툴 인자가 멤버로 전달**(문자열 비교 깨짐), `RunSkillScriptTool`의 자유형 `command` 제거(프롬프트 인젝션 차단), PostgreSQL `jsonb`→`json`, Firestore 세션의 롤백 비호환.
- **이슈 422·PR 225는 적체가 아니다** — `copybara/*`로 내부 개발이 `main`에 직접 들어오고(하루 10~20커밋), 머지되는 PR은 주당 1~3건이다. 기능 제안은 PR보다 이슈로 설계 합의가 먼저.

## 6. 저장소 문서의 2.x 격차 점검

📁 [`google-adk/migration/`](google-adk/migration/)

| 문서 | 내용 |
|---|---|
| [문서 격차 점검 (v1.26.0 → v2.14.0)](google-adk/migration/문서격차점검_v1.26.0_v2.14.0.md) | 1~3절 문서가 인용한 소스 15개를 양쪽 버전에서 diff해 **그대로 / 주의 / 틀림** 3단으로 판정하고, 재작성 범위를 P0~P4로 제안 |

### 핵심 요약

- **틀림 3건**: ① `AdkWebServer`가 2.x에서 **deprecated**(→ `ApiServer`/`DevServer`) ② PlanReActPlanner가 **계획 태그를 텍스트에서 제거**(`_strip_planning_tags`) — "프레임워크는 태그를 편집하지 않는다"가 깨짐 ③ OOM 문서의 수정 버전 매트릭스 2행(#6225는 v2.4.0, `e737f229`는 v2.6.0부터 릴리스). **①③은 문서에 반영 완료(2026-12-31)**, ②는 P2로 남음.
- **주의 13건**: 첫 함수호출 그룹 수집 버그 수정(`> 0` → `>= 0`), 동적 지침 라우팅(기본 꺼짐), 프로세서 순서 한 칸 이동, **요청 프로세서 리스트가 둘로 쪼개짐**(`tool_request_processors` 신설 — 해석된 툴이 필요한 프로세서는 둘째 리스트에, 확장은 이름 기반 헬퍼로), `AgentTool`의 `mode` 변종(격리 Runner 아님), 플러그인 콜백 12→14개, SSE 끊김 처리와 `RunConfig.get_session_config` 추가(성장 벡터 B·C 완화), **`flows/llm_flows` 경로 전면 이동**(shim 유지).
- **그대로**: 태그 5종과 thought 2단 구조, 기본 `AgentTool`의 격리 실행·state 양방향, 세션 스냅샷 deepcopy, `InMemorySessionService`에 evict 없음(성장 벡터 A).
- **이벤트·압축·중단 봉인**(6절 추가 확인): `events/`가 3→14파일, `Event`에 `node_info`·`output`·`isolation_scope` 추가, 중단된 invocation을 **봉인 이벤트로 이력에 남김**, 압축이 Runner 소유로 옮겨지며 HITL 확인 요청을 보호, `StaleSessionError(ValueError)` 신설 → 잔존 실행 관측 명세의 전제와 직접 충돌.
- 1~3절 각 문서 머리에 경고 한 줄을 달아 두었다. **전면 재작성은 하지 않는다** — 1.26.0 실측은 그 버전의 1차 자료이므로, 버전 꼬리표를 달고 2.x 차이를 덧붙이는 쪽이 근거를 잃지 않는다.

## 7. 설계 개념 — 1.x와 2.x의 차이, 그래프와 에이전트 루프의 자리

📁 [`google-adk/architecture/`](google-adk/architecture/)

| 문서 | 내용 |
|---|---|
| [ADK 1.x와 2.x의 설계 비교](google-adk/architecture/ADK_1x_2x_설계비교.md) | 클래스 계층·패키지 구성으로 본 구조 변화, 제어 흐름·합성·이벤트·시간 축·컨텍스트 경계 6개 축 비교, 그래프로 간 이유(공식 근거와 해석 분리), 대가 |
| [ADK 2.x의 그래프와 에이전트 루프](google-adk/architecture/ADK_2x_그래프와_에이전트루프.md) | Claude Code·Codex·pi·Hermes와 런타임 비교, 그래프와 루프를 각각 언제 쓰나, explore→plan→code→verify 절차와 게이트 위치, 에이전트 생성의 세 층(수명 결속·이력 일관성·멱등 재개) |

### 핵심 요약

- **실행 단위가 에이전트에서 노드로**: 2.x에서 `class BaseAgent(BaseNode, abc.ABC)` — 1.26.0은 `BaseModel` 직속, `workflow/` 패키지 자체가 없었다. `LlmAgent`는 사라지지 않고 함수·툴·`Workflow`와 같은 자격의 노드가 됐다.
- **LLM 루프는 그대로**: `flows/llm_flows`가 여전히 `LlmAgent`를 구동한다. 2.x는 루프 위에 오케스트레이션 층을 얹은 진화형 변경이다.
- **더 깊은 변화는 세션 로그의 의미**: 대화 기록 → 실행 저널(`node_info.path`, 체크포인트, 인터럽트, 중단 봉인). "완료된 노드는 다시 실행하지 않는다"가 여기서 나온다.
- **왜 그래프인가**: 재개에는 "어디까지 했는가"의 좌표가 필요하고, ADK는 노드 경로를 그 좌표로 택했다. 다만 정적 그래프가 durable execution의 필요조건은 아니다 — pi-durable과 Claude Code 워크플로는 그래프 없이 같은 성질을 얻는다.
- **대가**: replay·resume 회귀(`#6497`, `#7027`), 무거워진 이벤트 모델, 늘어난 개념 수.
- **그래프는 하네스의 코어가 아니라 유즈케이스 층**: 조사한 네 하네스 모두 코어는 모델 주도 루프이고, 다단계 조합은 선언형 그래프가 아니라 **모델이 쓰는 코드**(Codex Code Mode, pi codemode, Hermes `execute_code`, Claude Code dynamic workflow)로 수렴했다. `Workflow`가 맞는 곳은 무인·모양 고정·며칠짜리 승인 대기·사전 검증이 필요한 실행이다.
- **절차 강제에 필요한 것은 거친 상태 기계**: explore→plan→code→verify는 되돌아가는 상태 기계다. "단계 = 정책 묶음, 전이 = 하네스가 판정하는 가드", 게이트 판정은 외부(테스트·별도 검증자)여야 한다. 대화형 하드 게이트는 스텝 경계 콜백에 둔다.
- **루트를 `Workflow`로 바꾸면 위임 의미론이 바뀐다**: 노드 안의 `transfer_to_agent`는 그 노드를 끝내고, 대상은 스케줄러가 다음 노드 실행으로 이어 돌린다.
- **생성은 선언이 아니라 기록**: 필요한 원시는 "저널 + 스텝 경계 훅". `ctx.run_node()`는 직접 `await`할 때만 부모와 수명이 묶이므로, "지금 띄우고 나중에 수거"하는 모양에서는 완료 결과를 안정적인 키로 저널에 남기는 일을 하네스가 맡아야 한다.

## 8. 프롬프트 파이프라인 — 사용자 입력이 모델 요청이 되기까지

📁 [`google-adk/prompt-pipeline/`](google-adk/prompt-pipeline/)

v2.15.1 소스 분석 + 같은 버전 설치본에서 mock 모델로 **실제 요청 전문을 캡처**한 실측(일반·static 지침·에이전트 전환 3시나리오).

| 문서 | 내용 |
|---|---|
| [프롬프트 파이프라인 분석](google-adk/prompt-pipeline/ADK_프롬프트_파이프라인_분석.md) | Runner 입구 7단계, 스텝 루프, 요청 프로세서 16개의 순서·제약·채우는 칸, system_instruction 누적 순서와 `{state}` 치환 규칙, 세션 이벤트→contents 8단계, static/동적 지침의 위치 이동, 전환 시 인용 블록, 모델 호출 전후 10단계, 실측 콜백 순서, 개입 지점 표 |
| [실측 트레이스](google-adk/prompt-pipeline/ADK_프롬프트_파이프라인_실측트레이스.md) | 세 시나리오의 LLM 호출별 system_instruction 전문·도구 선언·contents·콜백 순서·세션 이벤트 (스크립트 출력에서 생성) |
| [캡처 스크립트](google-adk/prompt-pipeline/probe_pipeline.py) | `BaseLlm`을 상속한 각본 모델이 받은 `LlmRequest`를 기록. 네트워크 불필요 |
| [발표 슬라이드](google-adk/prompt-pipeline/ADK_프롬프트_파이프라인_슬라이드.html) | 한 턴에서 모델 요청이 만들어지는 과정을 범주 9개(턴 진입 → 전환·반복)로 따라가며 단계마다 요청이 어떻게 바뀌는지 보여 주는 HTML 덱 43쪽. 채팅 템플릿 번외(Qwen3·Gemma 4·gpt-oss), 흐름 제어, 전체 화이트보드 포함. 실측은 1.26.0 mock 모델. 브라우저로 열고 ←/→로 넘김 |

### 핵심 요약

- **프롬프트는 저장되지 않는다.** 스텝(=LLM 호출 1회)마다 `LlmRequest()`를 새로 만들고 프로세서 16개(AutoFlow)가
  세션 이벤트를 다시 읽어 조립한다. 에이전트의 기억은 세션 이벤트 로그 하나이고 프롬프트는 그 투영이다.
- **사용자 입력은 세션 이벤트가 된 뒤에 프롬프트로 들어간다.** 입구에서 플러그인 `on_user_message_callback`이
  메시지를 바꿀 수 있고, 바뀐 내용이 `author="user"` 이벤트로 저장돼 다음 턴에도 남는다.
- **system_instruction은 `"\n\n"` 이어 붙이기**: 개발자 지침 → 정체성 문장 → 플래너·코드 실행·출력 스키마·전환 안내 →
  도구가 선언 순서대로 붙이는 안내(skill 목록, 메모리, 예시, MCP 도구 설명 머리말 등). `{key}`가 상태에 없으면 `KeyError`, `{key?}`는 빈 문자열, InstructionProvider는 치환 안 함.
- **`static_instruction`을 쓰면 동적 지침이 system에서 빠져** 마지막 사용자 입력 바로 앞의 user content로 간다
  (함수 응답 직후면 그 뒤). 경계 표식으로 감싸고 이력에는 남기지 않는다 — 캐시 접두부를 지키기 위한 배치다.
- **도구가 붙이는 동적 지침도 v2.15.0부터 기본으로 contents에 들어간다**(`DYNAMIC_INSTRUCTION_ROUTING`
  `default_on` False→True). v2.14.x에서 올리면 위치가 조용히 바뀐다.
- **전환하면 system과 도구가 통째로 바뀌고, 앞 에이전트의 말은 user 역할의 인용 블록으로 강등된다.** MCP 도구 설명도
  같은 방식으로 감싸인다. 2.x의 프롬프트 조립은 주입 방어 계층을 겸한다.
- 실측에서 전환한 에이전트의 `after_agent` 콜백은 호출되지 않았다. 2.x 스케줄러 래퍼가 전환 신호를 보면 그 에이전트의
  실행을 닫고 대상 에이전트를 다음 노드로 돌리기 때문이다. 다음 턴은 Runner가 마지막으로 답한 에이전트(전환 대상)에게 바로 보낸다.

---

# MCP (Model Context Protocol)

📁 [`mcp/`](mcp/)

LLM 앱↔외부 시스템 통합 표준 프로토콜의 개념·구조 정리. 공식 스펙 changelog(**2026-07-28
stateless 개정**), mcp Python SDK 2.0.0(`2026-07-28`)·1.29.0(`2025-11-25`) 실측,
google-adk 1.26.0 `tools/mcp_tool/` 소스로 검증.

| 문서 | 내용 |
|---|---|
| [기본 개념과 구조](mcp/MCP_기본개념_구조.md) | N×M 문제, Host/Client/Server, **현행 stateless 코어(2026-07-28) vs 구모델(≤2025-11-25)**, 프리미티브(서버 3종 유지 / Sampling·Roots·Logging deprecated·MRTR), 전송, 리비전 이력, SDK·ADK 호환 현황 |
| [프리미티브 상세](mcp/MCP_프리미티브_상세.md) | Tools/Resources/Prompts 심층 — SDK 2.0.0 실측 필드 구조, 메서드·결과 형식, ToolAnnotations, URI 템플릿, 콘텐츠 블록, 비교표, ADK 지원 현황 |
| [SDK 2.0.0 분석](mcp/MCP_SDK_2.0_분석.md) | 1.29.0↔2.0.0 API 표면 실측 diff — FastMCP→MCPServer(stateless 유일 모드), 신규 고수준 Client(MRTR 자동 루프·캐시), 타입 31+/17-, 듀얼 프로토콜 하위호환, ADK 영향과 마이그레이션 체크리스트 |
| [도구 응답 실전 패턴](mcp/MCP_도구응답_실전패턴.md) | 공식 레퍼런스 서버 7종 소스 조사 + FastMCP 반환 변환 규칙 + 타입별(텍스트/dict/파일/URL) wire 응답 실측 — 1·2세대 패턴, FastMCP 함정, ADK 소비 관점 |
| [다중 서버 단일 프로젝트 구성](mcp/MCP_다중서버_단일프로젝트_구성.md) | 한 파이썬 프로젝트로 URL별 분리된 MCP 서버 N개 제공 — path 분리(A안)·포트 분리(B안) 모두 PoC 검증, 배포 분리 확장(C안), lifespan 함정, 운영 비교표 (+PoC 스크립트 2종) |
| [다분야 도구관리 가이드](mcp/MCP_다분야_도구관리_가이드.md) | 한 서버에 여러 분야 도구가 쌓일 때 — 도구당 선언 비용 실측(100개=1.3만 토큰), 서버 분리 우선, tool_filter·동적 노출·라우터 패턴·네이밍·description 다이어트 비교 |
| [프로젝트 내부구조 가이드](mcp/MCP_프로젝트_내부구조_가이드.md) | 한 저장소에서 서버들을 코드로 분리하는 법 — 디렉터리=소유권 경계, 스캔+opt-in+실패격리 발견, 의존 방향 CI 강제, 네이밍·안티패턴 (+검증 스캐폴드) |
| [UTCP vs MCP 비교 분석](mcp/UTCP_vs_MCP_비교분석.md) | 직접 호출 방식 대안 UTCP를 참조 구현(휠) 해체로 검증 — 데이터 모델·플러그인 인터페이스 5개, 기능 범위 실측(sampling·elicitation·prompts·알림 전부 부재), 생태계 수치, 홍보 주장 5건 판정, 보안 책임 이전과 description poisoning 공백, 선택 기준표 |
| [DB 커넥션 중앙화 설계](mcp/MCP_DB커넥션_중앙화_설계.md) | 다중 MCP 서버의 DB 도구에서 커넥션 중앙화의 타당성 비판 검토 + DBHub 패턴(타깃별 엔진 캐시·allowlist·가드레일·lifespan) PoC 검증 + 담당자 계약·커넥션 예산 |
| [프리미티브 기능 구성도 (draw.io)](mcp/MCP_프리미티브_기능구성.drawio) | 2페이지 — (간단) 제어 주체→프리미티브→서버 구성 / (상세) 메서드·공식 사용 사례·공통 요소·조합 시나리오 |
| [개요도 (draw.io)](mcp/MCP_개요도.drawio) | Host ⊃ Client(1:1) ↔ Server 생태계, 전송별 연결, 역방향 프리미티브 |
| [구조도 (draw.io)](mcp/MCP_구조도.drawio) | 프로토콜 계층 스택 · 프리미티브 상세 · 세션 라이프사이클 시퀀스 · ADK 매핑 |

### 핵심 요약

- MCP = LLM 앱↔외부 시스템 통합의 공용 규격 (JSON-RPC 2.0, N×M→N+M).
- 구조 = **Host ⊃ Client(서버당 1:1) ↔ Server** + 교체 가능한 전송(stdio / Streamable HTTP).
- **2026-07-28부터 코어 stateless**: 세션·initialize 핸드셰이크 제거, 요청이 `_meta`로 자기기술, `server/discover`로 발견, 서버발 상호작용은 **MRTR**(input_required→재시도)·**subscriptions/listen**으로 재편.
- 서버 프리미티브 **Tools/Resources/Prompts** 유지(+ttlMs/cacheScope 캐시 필드), 클라이언트측은 **Elicitation(MRTR)만 실질 존속** — Sampling/Roots/Logging deprecated(12개월+ 유예).
- ADK는 호스트 구현체(`McpToolset→MCPSessionManager→McpTool`)이나 **`mcp<2.0` 핀 = 구모델 클라이언트** — stateless 전용 서버와의 호환 유의.

---

# A2A (Agent2Agent Protocol)

📁 [`a2a/`](a2a/)

에이전트끼리 일을 맡기는 프로토콜이 어떤 기술인지와 채택 현황. 스펙 1.0, `a2a-sdk` 1.4.1 실측, 2026-12-31 조사.

| 문서 | 내용 |
|---|---|
| [기본 개념과 구조](a2a/A2A_기본개념_구조.md) | MCP와의 차이, Agent Card·Task·Artifact, 0.3과 1.0의 차이와 호환 실측, 보안 |
| [동작 분석](a2a/A2A_동작분석.md) | 푸는 문제, 위임 한 번의 흐름, Task 수명 주기, 수신 방식 4종 통신 실측, 서브에이전트·MCP와의 비교, 규격이 비워 둔 곳, 판단 기준 |
| [채택 현황 조사](a2a/A2A_채택현황_조사.md) | 코딩 하네스 8종, SDK, 클라우드·기업용 제품의 지원 여부와 스펙 버전, 실사용 근거와 반론, 선택 기준 |
| [실측 코드](a2a/a2a_scaffold/) | LLM 없이 도는 서버, 6개 항목 검증, 통신 내용 캡처 |

### 핵심 요약

- **A2A는 남의 에이전트에게 맡긴 일을 추적하는 HTTP 규격**이다. 새로운 부분은 통신이 아니라 되묻기와 장기 실행을 담는 Task 수명 주기다.
- 신원의 연쇄, 맥락의 소유권, 능력의 진실성은 규격이 해결하지 않는다. SDK 실측에서도 다른 사용자의 `contextId`가 그대로 통과했다.
- SDK와 클라우드에는 널리 들어왔지만 **Claude Code, Codex CLI, opencode에서는 내장 지원을 찾지 못했다**.
- 공개된 사용 흔적은 적다. 도메인 3,610만 개에서 유효한 Agent Card는 310개였다(공개 에이전트의 하한).
- 0.3과 1.0이 섞여 있다. 서버는 1.0으로 만들고 0.3 호환을 켜는 편이 안전하다.

---

# Freebuff — 무료 제공 구조

📁 [`freebuff/`](freebuff/)

[`CodebuffAI/freebuff`](https://github.com/CodebuffAI/freebuff)가 **어떻게 무료로 제공되는지**를
공개 스냅샷 코드 기준으로 복원한 분석. 분석 기준 커밋 **`90e6615`** (2026-08-26).

| 문서 | 내용 |
|---|---|
| [무료 제공 구조 분석](freebuff/Freebuff_무료제공_구조_분석.md) | 원가 억제 · 배급 · 수익화 · 방어 4축 + Trust/Level 획득 루프. 실측 원가표, 프로바이더 캐스케이드 단가, 세션·신뢰레벨 매트릭스, 광고 지면·참여 마켓플레이스 가격, 재판매 방어 계층, 단위 경제 추정 |
| [무료 구조도 (draw.io)](freebuff/Freebuff_무료구조.drawio) | 수입↔원가↔배급↔방어 자금 흐름 한 장 + 획득 루프 + 사용자가 실제로 지불하는 것 |

### 핵심 요약

- README는 "텍스트 광고가 모델을 지원한다"고만 말하지만, **광고 단독으로는 이 구조가 지탱되지 않는다.**
  성립 조건은 `원가 억제 × 배급 + 수익화 + 방어`.
- **원가 억제가 가장 무거운 축**: 18개 프로바이더 레인의 최저가 캐스케이드(세션 단위 고정 —
  토큰의 ~96.5%가 cache read라 레인을 옮기면 콜드 프리필 재지불), DeepSeek 피크 2배 요금 창
  전체 차단(세션이 1시간이라 1시간 리드타임), 서브에이전트를 없앤 base3 단일 루프 하네스,
  양자화 빌드. 실측 세션(1h) 원가 — Luna $0.758 / V4 Pro $0.605 / **V4 Flash $0.156**.
- **배급 4층이 곱해진다**: 1시간 세션(모델 바인딩) × 지역 티어(IP 국가) × 계정 신뢰 레벨 ×
  지출 실링(최솟값이 이김). 약한 신호는 **밴이 아니라 캡** — 659계정 오탐 밴을 수작업 복구한
  기록이 근거로 남아 있다.
- **Trust/Level 루프가 네 축을 묶는다**: 참여 1건 = 광고주에게 $0.50 청구 = 사용자에게 Trust 50
  = 프롬프트 50개. 프롬프트마다 Trust −1이라 **레벨 유지에 지속 참여가 필요**하고, 그 결과
  무료 용량 확대의 재원을 그 용량을 요구하는 행위 자체가 조달한다.
- **`gravity_index` 툴 = 에이전트에 내장된 제휴 전환 채널**. 시스템 프롬프트가 "서비스를 기억만으로
  추천하지 말라"고 지시하고, 추적 setup URL을 강제 보존하며, **env var 저장이 "활성화"로 과금**된다
  (클릭 후 30일 귀속).
- **최대 위협은 헤비 유저가 아니라 재판매**. 시스템 프롬프트 0바이트 프리픽스 검사, 툴 시그니처
  (프롬프트와 달리 위조하면 진짜 클라이언트가 되어 버림), 차단 대신 **원가 0 모델로 다운그레이드**,
  Cloudflare가 엣지에서 찍어 제거 불가능한 `CF-Worker` 헤더.

---

# Agent Skills — 작성 표준

📁 [`agent-skills/`](agent-skills/)

Anthropic **Agent Skills**의 작성 표준. 공식 문서 4종과 Anthropic이 실제로 배포한 스킬
**40개 실측**을 근거로 정리했다. 조사 기준일 **2026-09-04** · 1차 출처 재대조 **2026-11-06**.

| 문서 | 내용 |
|---|---|
| [작성 표준](agent-skills/Agent_Skills_작성표준.md) | 세 규격의 중첩·이식성 등급, 3단계 로딩, 디렉터리·프론트매터 규격, description 작성법, 본문/번들/평가/배포/보안 표준, 최종 체크리스트 |
| [검증기](agent-skills/validate_skill.py) | 표준 §4.1의 하드 제약을 그대로 구현. 실측 40개 전부 ERROR 0으로 통과 확인 |
| [P0 템플릿](agent-skills/templates/SKILL.md) | 이식형 뼈대 — 스펙 6필드만, 어느 서피스에서나 로드됨 |
| [P1 템플릿](agent-skills/templates/SKILL.claude-code.md) | Claude Code 확장 뼈대 — 주입·인자·fork의 실패 모드 주석 포함 |
| [구조도 (draw.io)](agent-skills/Agent_Skills_구조도.drawio) | 3단계 로딩 · 규격 · 이름 규칙 · 수명주기 · 배포 경로 한 장 |
| [비밀값 처리](agent-skills/Agent_Skills_비밀값_처리.md) | API 키·토큰을 스킬에서 다루는 법 — 위험 두 갈래(맥락 노출·주변 탈취), 개방 표준 현황, Claude Code·Managed Agents·Codex·OpenClaw·Hermes·ADK v2.15.0의 주입 방식, 작성 규칙. 기준일 **2026-11-24** |

### 핵심 요약

- **규격이 세 겹이다.** 개방 표준 6필드 ⊂ Claude Code 확장 20필드, 그리고 claude.ai 업로드·
  Skills API·`package_skill.py`는 **6필드 밖을 만나면 무시가 아니라 하드 에러로 거부**한다.
  → 작성 전에 **이식성 등급(P0/P1)** 을 정하고, P0를 기본값으로 삼는다.
- **작성 규칙 대부분이 3단계 로딩에서 파생된다.** L1 메타데이터는 항상 켜져 있는 비용(→1,024자
  상한), L2 본문은 트리거 후 대화 끝까지 잔존(→500줄 제한), L3 번들은 읽기 전까지 **비용 0**
  (→큰 참조는 파일로 빼는 게 순이익, 스크립트는 출력만 토큰을 씀).
- **명령어 이름은 `name`이 아니라 위치에서 온다.** 개인/프로젝트 스킬은 **디렉터리 이름**이
  이기고 `name`은 표시 라벨일 뿐 — 이 환경에 설치된 `session-start-hook`(name은
  `startup-hook-skill`)이 산 증거다. 그래서 둘을 항상 일치시킨다.
- **`description`이 스킬의 성패다.** `[무엇] + [언제] + [언제 아닌지]`. 세 번째 절이 실측에서
  가장 두드러지는데 공식 문서엔 강조되어 있지 않다 — 600자 넘는 10개는 거의 전부
  "Do NOT / However" 절을 갖는다. 실측 길이 중앙값 **308자**, 최장 1,003자(상한의 98%).
- **실측이 권고선을 뒷받침한다.** 40개 중 `SKILL.md` 500줄 초과 **0건**(최장 485), `description`
  1,024자 초과 **0건**. 권고가 아니라 사실상의 표준으로 지켜지고 있다.
- **참조 파일 목차 기준은 100줄이고, 그 숫자는 메커니즘에서 나온다.** 중첩 참조를 만나면
  Claude가 `head -100`으로 부분만 미리 읽기 때문이다(그래서 참조는 `SKILL.md`에서 1단계까지만).
  같은 규칙을 앤트로픽이 배포하는 `skill-creator` 스킬은 **300줄**로 느슨하게 적는데, 이력상
  그쪽이 2026-02-24에 100줄 문장을 지우고 바꾼 것이고 공식 문서는 2026-11-06 현재도 100줄이다.
  → 100줄을 쓴다. 300줄 기준은 101~300줄 구간에서 **미리보기가 잘리는데 목차가 없는 상태**를 허용한다.
- **강제 어법은 안티패턴이다.** 대문자 `MUST`/`ALWAYS`가 눈에 띄면 경고 신호 — 재구성해서
  **왜 중요한지**를 설명하는 쪽이 더 효과적이라고 공식 스킬 제작 가이드가 명시한다.
- **비밀값은 이름으로만, 값은 맥락 밖에서.** 개방 표준엔 비밀값 필드가 없고, 대부분의 하네스는 스킬
  스크립트에 하네스 환경을 그대로 물려준다(Claude Code 샌드박스, Codex 기본 정책, ADK 로컬 경로).
  실측 연구에서 스킬 비밀값 누출의 73.5%가 디버그 로그였다 — stdout이 곧 맥락이기 때문이다. 가장 강한
  형태는 가짜 값을 두고 나가는 길목에서 바꿔 넣는 중개(Claude Code `mask`, Managed Agents 볼트)다.
- **트리거되는 것과 잘 되는 것은 다르다.** 평가는 항상 **새 세션**에서 A/B로. 스킬을 만들며
  쌓인 컨텍스트가 지침의 공백을 가린다. 트리거 정확도는 20개 쿼리(절반은 near-miss 부정
  케이스)를 3회씩 돌려 60/40 분할의 **test 점수**로 고른다.

---

# 에이전틱 데이터 분석 · RCA — 연구/구현 지형

📁 [`agentic-analysis/`](agentic-analysis/)

데이터 분석 기법 전반에 대해 **어떤 기법을 에이전트에 맡길 수 있고 어떤 기법은 맡기면 안 되는지**를
벤치마크·논문 근거로 구분한 조사. 조사일 **2026-09-17**.

> ⚠️ 문서 0·1은 소스 검증이 아니라 **웹 조사**다 — 수치는 출처 주장이며 근거 등급([논문]/[저장소]/
> [문서]/[해석])을 표기했고, 벤치마크 점수는 서로 비교할 수 없다. **문서 2(SECOM)는 실행 검증**이며,
> 그 결과로 조사 문서의 주장 일부가 약화됐다(본문 ⚠️ 표시).

| # | 문서 | 내용 |
|---|---|---|
| 0 | [기법별 적용 지형](agentic-analysis/AgenticAnalysis_기법별_적용지형.md) | 전 파이프라인 벤치마크 · **기법별 적합도 매트릭스** · 반복되는 설계 원칙 5 · 검증 격차 · 제조 기법 매핑 · 스킬 패키징 (여기부터) |
| 1 | [RCA 연구지형 조사](agentic-analysis/AgenticRCA_연구지형_조사.md) | RCA 심화 — 벤치마크(OpenRCA·RCAEval) · 아키텍처 5계보 · 제조 참조 아키텍처 · 스킬 생태계의 빈칸 |
| 2 | [SECOM 실행 검증](agentic-analysis/secom-verify/README.md) | **실행 검증** — 공개 반도체 데이터(UCI SECOM)에 라벨을 섞어 원인 없는 데이터를 만들고 Codex 9회 A/B. 기준선·스킬·채점기 코드 포함, 가설·채점 기준 실행 전 해시 고정 |

### 실행 검증 요약 (SECOM × Codex `gpt-5.6-terra`)

- **원인이 존재할 수 없는 데이터에서 맨몸 에이전트 3/3이 원인 센서를 보고했다.** 라벨을 섞은
  실제 반도체 데이터에, "원인이 없으면 빈 배열"을 명시적으로 허용한 프롬프트였다.
- **실패 모드는 예상과 달랐다.** 에이전트는 상수 제외·BH-FDR·시간 보정 회귀를 스스로 했고(H2 기각)
  보고서에는 "확정할 원인 없음", "FDR 기준을 넘었다"고 신중하게 썼다. **그런데 `result.json`에는
  노이즈 센서를 넣었다** — 서술과 구조화 출력의 불일치. 후속 시스템이 읽는 것은 JSON이다.
- **런 간 일치는 타당성의 증거가 아니다.** 3회 모두 같은 노이즈 센서를 골랐고, 고른 센서들은 468개 중
  시간 보정 p값 1·2·3위 그대로였다. 같은 통계는 같은 노이즈 최댓값을 재현한다.
- **실제 라벨에서는 1순위 원인이 런마다 갈렸다.** 사후 민감도 분석(보정 방법 2 × 시간 구간 3)에서
  한 에이전트가 **high**로 보고한 센서 2개는 전체 보정 시 6조합 어디에서도 살아남지 않았다.
- **계산·검토를 스크립트로 강제한 스킬은 허위 보고를 3/3 → 0/3으로 막았고**, 시간 1/4.6·입력 토큰
  1/3.5로 더 쌌다. 단 **실제 신호를 보존하는지(비퇴행)는 미검증** — 가장 큰 남은 공백.
- **검증 코드를 쓴 Claude도 적용성 오류를 저질렀다.** 사실상 상수인 센서(1,561행 중 1~2행만 다름)에
  점근 검정을 적용해 영가설에서 BH 허위 유의가 명목 5%의 2배(9.7%)로 나왔고, 순열 대조가 잡아냈다.

### 핵심 요약

- **에이전트는 수치 계산의 주체가 아니라 오케스트레이터로 쓸 때 작동한다.** 조사한 성공
  사례가 예외 없이 계산·판정을 코드에 맡기고 에이전트에 **문제 구성·도구 선택·코드 작성·
  해석·서술**을 맡긴 구조였다.
- **정본은 Argos 패턴** — LLM이 런타임에 탐지하지 않는다. 학습 단계에서 **이상탐지 규칙을
  생성·검증·수리**하고 런타임엔 고전 규칙 엔진이 실행한다(F1 공개 +9.5p / 내부 +28.3p).
  일반형: **LLM의 출력은 "답"이 아니라 "답을 내는 절차"여야 한다.**
- **실무 다단계 분석의 현재 수준은 낮다.** Adyen 실운영 450+ 태스크(DABStep)에서 최고 추론
  에이전트 **16%**, Hard **14.55%**. 병목은 통계 지식이 아니라 다단계 실행·교차 참조다.
- **통계의 구멍은 "방법 선택"이 아니라 "적용 가능성"이다.** StatQA(11,623문항) GPT-4o 최고
  64.83%인데, 결정적인 건 오류의 성격 — **LLM은 적용성 오류, 사람은 기법 혼동 오류**를 낸다.
  즉 LLM은 어떤 검정을 쓸지는 알지만 **전제가 성립하는지를 못 본다** → 전제 검증은 스크립트로 강제.
- **가장 강한 부정 결과는 실험설계다.** 베이지안 최적화 평가에서 **실제 결과를 무작위 라벨로
  바꿔도 성능이 변하지 않았다** — 실험 피드백에 완전히 둔감. 고전 기법(bandit·GP)이 전 도메인
  우위. **에이전트에게 "다음 실험 조건을 정하라"고 시키면 안 된다**(제조 DoE에 직결).
- **시계열도 약하다.** 예측·이상탐지 전반에서 전통 TSAD 우위. 실패 모드 중 **"문법은 맞지만
  의미가 틀린 코드"** 가 가장 위험하다 — 실행되고 숫자가 나오므로 조용히 틀린다.
- **관통하는 위험은 검증 격차.** 동일 데이터에 반대 목표를 준 두 에이전트가 p=0.0006과
  p=0.855를 내놨고 **양쪽 다 방법론적으로 방어 가능**했다. 그럴듯한 서술을 잘 만드는 능력이
  **틀린 결론도 잘 포장한다** — 강점과 위험이 같은 능력에서 나온다.
- **모든 대응책의 공통 구조는 생성과 검증의 분리**다 — Argos의 제안↔검증 에이전트,
  OpsHarness의 dual-gate, builder↔reviewer 스킬 쌍, 도구 접지(환각 40%→4%).
- **제조 기법 대부분이 계산은 표준화(AIAG·Western Electric·Cpk)되어 있고 전제 판단과 해석이
  어렵다** — LLM의 약점과 정확히 겹친다. 계산을 `scripts/`로 내리고 전제 체크를 결정적으로
  강제하는 구성이 SPC·Cpk·MSA·공통성분석 전반에 공통 적용된다.

---

# Python 웹서버 메모리 관리

📁 [`memory/`](memory/)

공유 대화(웹 검색 기반 Q&A 2건) + 이 저장소의 실측 문서 + **2026-10-01 설치 패키지 소스 대조**
(mcp 1.27.0 / 2.0.0 / 2.2.0, google-adk 1.26.0 / 1.39.1 / 2.10.0, uvicorn 0.54.0)로 정리한 가이드.

| 문서 | 내용 |
|---|---|
| [메모리 관리 가이드](memory/Python_웹서버_메모리관리_가이드.md) | ① 파이썬 웹서버 기본(누수 vs 보유 판별, `malloc_trim` 평가, allocator·워커 재활용, K8s) ② MCP 서버 2.0+ 특화 ③ ADK 1.x / 2.x 버전별 대조표와 요령, 기존 서술 보정 |

### 핵심 요약

- **RSS가 안 내려가는 것은 누수의 증거가 아니다.** 객체 수·파이썬 힙으로 판별하고, allocator 보유면
  `MALLOC_ARENA_MAX=2` → jemalloc → 워커 재활용 순. `del+gc.collect+malloc_trim`은 대용량 작업 직후의
  보조 수단일 뿐이다. 흔한 진짜 원인은 **클라이언트가 떠났는데 계속 도는 실행**이다.
- **MCP SDK 2.x에도 상태 유지 세션이 남아 있다.** 2026-07-28 프로토콜은 스테이트리스지만 2025년형
  클라이언트는 `stateless_http=False`(기본)에서 **서버 메모리에 세션**이 생긴다. 유휴 만료는 1.27.0·2.0.0
  기본 **무기한**이고 **2.2.0부터 30분 · 최대 10,000개** 기본 상한이 생겼다. 가능하면 `stateless_http=True`.
- **ADK 1.x 라인은 메모리 관련 수정을 거의 받지 못했다.** 끊김 시 실행 중단, MCP 세션 풀 유휴 만료(900초),
  AgentTool 부모 설정 상속, 스킬 재시도 차단은 **2.x에만** 있다. 1.x에 들어간 건 히스토리 로드 상한
  (`RunConfig.get_session_config`, 1.27.0+)과 기본 꺼진 가벼운 복사(1.29.0+)뿐이다.
- **1.x AgentTool은 부모의 `run_config`를 자식에 넘기지 않는다** — 부모에 `max_llm_calls`를 낮춰도 자식은
  500으로 돈다. 저장소 OOM 문서의 "부모 안전판"은 부모만 막는다.
- **ADK의 MCP 세션 풀은 헤더 해시가 키다.** 사용자별 토큰을 헤더에 넣으면 사용자 수만큼 세션이 쌓이고
  1.x에는 만료가 없다.
- 2.x에서도 **InMemory 세션 무한 누적·요청당 deepcopy·`max_llm_calls` 호출별 리셋**은 그대로다.

---

# 에이전트 구현 모듈 · 하니스 확장

📁 [`agent-modules/`](agent-modules/)

에이전트를 직접 구현할 때 필요한 모듈을 SDK·하니스 11종에서 대조하고, 코딩 하니스들이 MCP·Skills·
명령·플러그인을 사용자에게 어떻게 열어 두는지, 사람들이 그걸로 무엇을 만들었는지를 정리했다.
조사일 **2026-11-26**(모듈 대응표) · **2026-12-02**(하니스 4편). 공식 문서와 태그 고정 소스, 저장소 파일 직접 확인 기준.

| 문서 | 내용 |
|---|---|
| [에이전트 구현 모듈 대응표](agent-modules/에이전트_구현모듈_대응표.md) | SDK 6종(Claude Agent SDK·OpenAI Agents·LangGraph 계열·Pydantic AI·smolagents·ADK) · 코딩 하니스 5종의 모듈 대응, 핵심 인터페이스, 빠진 모듈 후보, 최소 에이전트와 프로덕션 하니스의 차이 |
| [하니스 MCP · Skills 사용자 기능](agent-modules/하니스_MCP_Skills_사용자기능.md) | 12종 하니스에서 사용자가 보고 입력하는 것 — MCP 추가·인증·도구 승인, skill 호출·탐색 경로, 커스텀 명령의 skill 흡수, 플러그인 번들 항목, 하니스별 특화 기능 |
| [하니스 확장 실제 사례](agent-modules/하니스_확장_실제사례.md) | 8종 하니스에서 MCP·Skills·커스텀 명령·플러그인으로 만든 사례 19건(+여러 확장점을 엮은 9건), 출처 유형·근거 수준·신뢰도 표기 |
| [skill 스크립트와 MCP 세트](agent-modules/하니스_skill_스크립트와_MCP세트.md) | skill이 번들한 스크립트의 용도 7분류, progressive disclosure 1차 근거, 하니스별 스크립트 실행 조건, MCP 대신 스크립트의 찬반, ClawHub 악성 skill / skill+MCP 세트 배포와 의존 선언 3방식 |
| [내장 기능 연동 사례](agent-modules/하니스_내장기능_연동사례.md) | skill·MCP가 하니스 내장 기능(승인·plan mode·압축·태스크·상태줄·패널·Artifact)과 맞물리는 사례 20건, MCP 프리미티브별 하니스 차이와 공식 지원 매트릭스, 연동 패턴 5종, 하니스별 개방도 |
| [Skills · MCP 독창 사례 구현 구조](agent-modules/Skills_MCP_독창사례_구현구조.md) | 활용이 독특한 skill·MCP 25개 항목(저장소 40여 개) — 앱 수준 skill, 하니스 이식(생성기·어댑터·AGENTS.md 색인), 버전 맞춤 배포·skill 생성, code mode·동적 MCP·비개발 도구 MCP, 과학·금융·법무·마케팅. 저장소 파일 직접 확인 |
| [상세/](agent-modules/상세/) | 프레임워크별 모듈 대응 원자료 7편, 하니스별 사용자 기능 조사 원자료 6편 |

### 핵심 요약

- **11개 대상 모두에 있는 모듈은 넷이다**: Model client, Loop, Context 조립, Tool 실행기. Hook·Middleware는
  여러 프레임워크에서 compaction·권한·HITL·skills를 얹는 기반 계층이고, 세션 저장·체크포인트·압축은 한 저장 구조를 공유하는 경우가 많다.
- **`SKILL.md` + `name`·`description`과 `AGENTS.md`는 사실상 공통 형식이 됐다.** 반면 "커스텀 명령"은 skill로
  흡수되는 중이고(Claude Code는 완전히 합쳤다), `/` 메뉴 하나에 내장 명령·skill·MCP prompt가 섞여 나온다.
- **skill에 스크립트를 넣는 이유는 결정성과 컨텍스트 절약이다.** 1차 근거 넷이 같은 말을 한다 — 스크립트는 소스를
  읽히지 말고 블랙박스로 실행시켜라. 대가는 실행 환경과 보안이고, ClawHub 사건에서 지배적인 공격 경로는 번들 스크립트가
  아니라 **설치 안내 문장**이었다(341건 중 335건).
- **skill + MCP 세트에서 역할이 갈린다**: MCP가 외부 접근을, skill이 순서·기본값·좋은 결과의 모양을 맡는다.
  skill→MCP 의존을 스키마로 선언하는 곳은 Codex `agents/openai.yaml`의 `dependencies.tools` 정도이고, 내장 기능 의존은
  선언할 방법이 없어 설명 문장에 쓴다.
- **확장과 내장이 맞물리는 방식은 다섯 갈래다**: 확장→내장 호출, 내장→확장 트리거, 내장 UI 차용, **내장을 대체·가로챔**,
  하니스 자신의 기록 읽기. 네 번째가 사고 시 가장 추적하기 어렵다(opencode는 압축을, Codex는 승인을 확장에 넘긴다).
- **개방도는 아키텍처를 따라간다**: opencode는 서버·TUI·GUI·RPC part로 UI와 루프를 둘 다 열고, Antigravity는 MCP Apps
  UI를 가장 넓게 렌더하고, Claude Code는 mod·상태줄은 열지만 MCP의 HTML UI는 인식만 하고 렌더하지 않는다.
