# A2A 채택 현황 — 하네스와 시장

> 조사: 2026-12-31.
> 방법: 공식 문서와 논문을 읽고, 하네스와 SDK는 **npm·PyPI에 배포된 패키지를 내려받아 직접 검사**했다.
> 배경 지식: [기본 개념과 구조](A2A_기본개념_구조.md)

---

## 0. 요약

1. **에이전트를 만드는 도구(SDK·프레임워크)와 클라우드에는 거의 다 들어왔다.** 2026-12-19에는 OpenAI Agents SDK도 합류했다.
2. **코딩 하네스는 갈린다.** Gemini CLI, Qwen Code, OpenClaw, Hermes는 지원한다. Claude Code, Codex CLI, opencode에서는 내장 지원을 찾지 못했다.
3. **지원 발표에 비해 공개된 사용 흔적은 적다.** 도메인 3,610만 개를 조사한 연구가 찾은 유효한 Agent Card는 310개다.
4. **버전이 나뉘어 있다.** 1.0이 나온 지 아홉 달이 지났지만 SAP, Gemini Enterprise, Strands, CrewAI는 아직 0.3 기준이다.

## 1. 경과

| 시점 | 사건 | 출처 |
|---|---|---|
| 2025-04-09 | Google이 50여 개 파트너와 공개 | [Google](https://developers.googleblog.com/en/a2a-a-new-era-of-agent-interoperability/) |
| 2025-08-29 | IBM의 ACP가 A2A에 합류 | [LF AI & Data](https://lfaidata.foundation/?p=7689) |
| 2026-03-12 | 1.0 공개, 첫 안정판 | [변경 목록](https://a2a-protocol.org/latest/whats-new-v1/), 날짜는 [2차 자료](https://www.testmuai.com/blog/a2a-protocol-v1/) |
| 2026-04-09 | 지원 조직 150개 이상 발표 | [Linux Foundation](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year) |
| 2026-08 | MCP가 있는 Agentic AI Foundation에 합류 (Growth 단계) | [A2A 블로그](https://a2a-protocol.org/latest/blog/2026/08/27/a-new-chapter-for-a2a-joining-the-agentic-ai-foundation/) |
| 2026-10-01 | A2A CLI 공개. Claude Code, Cursor, Codex는 Agent Skill로 연결 | [A2A 블로그](https://a2a-protocol.org/latest/blog/2026/10/01/introducing-a2a-cli/) |

다음 버전 1.1은 작업 이력 규칙 정비가 중심이고, 양방향 스트리밍과 코딩 하네스 연동이 [로드맵](https://a2a-protocol.org/latest/roadmap/)에 있다.

## 2. 코딩 에이전트와 개인용 하네스

"서버"는 남의 요청을 받는 쪽, "클라이언트"는 남에게 맡기는 쪽이다.

| 하네스 (검사 버전) | 내장 지원 | 방향 | 비고 |
|---|---|---|---|
| Gemini CLI (0.74.1) | 있음 | 클라이언트, 별도 패키지로 서버 | [원격 서브에이전트](https://geminicli.com/docs/core/remote-agents/). 서버 패키지는 스스로 실험적이라고 밝히며 0.3 SDK(`@a2a-js/sdk` 0.3.11)를 쓴다 |
| Qwen Code (0.35.0) | 있음 | 서버 코드 확인 | `qwen serve`에 `/a2a/v1` 경로를 등록하는 1.0 코드가 있다. README에는 안내가 없어 정식 기능인지는 미확인 |
| OpenClaw (2026.12.24) | 있음 | 양방향 | [1.0 채널 플러그인](https://docs.openclaw.ai/channels/a2a). 작업 이어 가기와 취소는 안 된다 |
| Hermes Agent (문서 기준) | 있음 | 양방향 | [1.0](https://hermesagent.com/docs/user-guide/messaging/a2a). 클라이언트 도구는 기본으로 꺼져 있다. PyPI의 0.19.0(7월)에는 아직 없다 |
| Claude Code (2.1.358) | **찾지 못함** | — | [기능 요청](https://github.com/anthropics/claude-code/issues/104852)이 열려 있고, 10월 28일 사본까지 공식 답변 없음 |
| Codex CLI (0.180.0) | **찾지 못함** | — | [기능 요청](https://github.com/openai/codex/issues/58146)이 열려 있고, 10월 30일 사본까지 공식 답변 없음 |
| opencode (1.19.6) | **찾지 못함** | — | |
| GitHub Copilot CLI (1.0.129) | 판정 불가 | — | 실행 파일에서 비교용 MCP 문자열도 나오지 않아 이 방법으로는 알 수 없다 |

"찾지 못함"의 근거: 리눅스 x64 실행 파일에서 `agent2agent`, `agent-card.json` 등을 검색해 0건이었고,
같은 방법으로 MCP 문자열은 검출됐다. 없음을 완전히 증명하지는 못한다.

**해석**: 코딩 하네스는 대개 자기 안의 서브에이전트에 일을 나누고 바깥 도구는 MCP로 붙인다. 다른 회사의 에이전트에
일을 맡길 일이 적으니 A2A의 우선순위가 낮다고 볼 수 있다. 반면 OpenClaw와 Hermes는 상시 켜져 있는 개인 비서라 서로 부를 이유가 있다.
이 문단은 관찰에서 끌어낸 추론이며, 각 회사가 밝힌 이유는 아니다.

## 3. 에이전트 SDK와 프레임워크

배포 패키지의 의존성과 코드로 확인했다. PyPI 링크에서 의존성을 볼 수 있다.

| SDK | A2A | 스펙 버전 |
|---|---|---|
| [Google ADK](https://pypi.org/project/google-adk/) 2.17.1 | 서버와 클라이언트. [v2.14.0에서 stable](../google-adk/releases/v2.14.0_릴리스_개발운영_현황.md) | 0.3과 1.0 (`a2a-sdk>=0.3.4,<2`) |
| [OpenAI Agents SDK](https://pypi.org/project/openai-agents/) 0.30.0 | 선택 설치. 양방향, 서버 쪽은 [12월 19일 병합](https://github.com/openai/openai-agents-python/pull/6670) | 1.0 |
| [LangGraph Agent Server](https://docs.langchain.com/langsmith/server-a2a) (`langgraph-api` 0.20.7) | 서버 엔드포인트. 오픈소스 `langgraph` 본체에는 없음 | 1.0 + 0.3 메서드 이름. 일부 응답 형식은 0.3 |
| [Microsoft Agent Framework](https://pypi.org/project/agent-framework-a2a/) | 양방향. A2A 패키지는 베타 | 1.0 |
| [Pydantic의 FastA2A](https://pypi.org/project/fasta2a/) 2.1.5 | 서버 | 1.0 |
| [AG2](https://pypi.org/project/ag2/) 1.4.5, [BeeAI](https://pypi.org/project/beeai-framework/) 0.1.87, [Agno](https://pypi.org/project/agno/) 3.3.6 | 선택 설치 | 1.x SDK |
| [Mastra](https://mastra.ai/docs/connections/a2a.md) 1.91.0 | 지원 | 0.3과 1.0 |
| [CrewAI](https://pypi.org/project/crewai/) 1.15.56 | 선택 설치 | **0.3** (`~=0.3.10`) |
| [Strands Agents](https://pypi.org/project/strands-agents/) 1.71.0 | 선택 설치 | **0.3** (`<0.4.0`) |
| [Claude Agent SDK](https://pypi.org/project/claude-agent-sdk/) 0.2.205, [smolagents](https://pypi.org/project/smolagents/) 1.26.2 | 찾지 못함 | — |

## 4. 클라우드와 기업용 제품

| 제품 | 상태 | 스펙 버전과 제약 |
|---|---|---|
| Microsoft Foundry [호출 도구](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent), [수신 엔드포인트](https://learn.microsoft.com/en-ie/Azure/foundry/agents/how-to/enable-agent-to-agent-endpoint) | **정식(GA)** | 1.0 정식, 0.3 미리보기. 수신 쪽은 텍스트만, 스트리밍 없음 |
| Microsoft [Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) | 연결 기능 제공 | 문서에 등급과 버전 표기 없음 |
| [AWS Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-a2a-protocol-contract.html) | A2A 서버 호스팅 제공 | 문서 예시는 0.3. [SDK](https://pypi.org/project/bedrock-agentcore/)에는 1.0용 옵션이 따로 있다 |
| Google [Gemini Enterprise](https://docs.cloud.google.com/gemini/enterprise/docs/register-and-manage-an-a2a-agent) | **미리보기** | 0.3. 1.0 에이전트는 호환 패키지가 필요 |
| Google [Agent Registry](https://docs.cloud.google.com/agent-registry/register-agents?hl=en) | 등록 지원 | 0.3과 1.0 |
| [SAP Joule](https://architecture.learning.sap.com/docs/ref-arch/76ec36) | 일부 기능은 아직 정식 전 | 0.3, 텍스트만 |
| [ServiceNow](https://www.servicenow.com/docs/r/intelligent-experiences/a2a-protocol.html) | 외부 에이전트 연결 | 0.3. Premium Chat을 켜면 1.0 |
| [Salesforce Agentforce](https://www.salesforce.com/blog/agent-interoperability/) | 지지와 기여 표명 | 제품 등급은 확인하지 못함 |

프로토콜을 만든 Google의 Gemini Enterprise가 0.3 미리보기이고, Microsoft Foundry가 1.0을 정식으로 제공한다는 점이 눈에 띈다.

## 5. 실제로 쓰이는가

**쓰인다는 근거**
- 재단이 이름을 밝힌 사례: Huawei(HarmonyOS 비서 Celia와 앱 내 에이전트), Tencent WeChat, PayPal의 에이전트 결제.
  ([AAIF](https://aaif.io/blog/a2a-joins-aaif))
- Python SDK 다운로드가 월 [약 1,475만 회](https://pypistats.org/packages/a2a-sdk)다.

**아직 이르다는 근거**
- [Guirao Aguilera 외 (2026)](https://arxiv.org/abs/2611.18887): 등록 도메인 3,610만 개에서 유효한 1.0 카드 **310개**.
  사내망, 인증 뒤, 하위 도메인의 에이전트와 0.3 전용 카드는 빠졌을 수 있으므로 전체 사용량이 아니라 **공개된 에이전트의 하한**으로 읽어야 한다.
- MCP Python SDK는 월 [약 4억 2,930만 회](https://pypistats.org/packages/mcp)로 A2A의 약 29배다.
  둘 다 자동 설치와 간접 의존이 섞인 수치라 사용자 수의 비율은 아니다.
- "150개 조직"은 지원을 표명한 수이지 운영 중인 수가 아니다. 재단 자료에도 운영 배포 건수는 없고,
  공급망·금융 분야 운영 사례는 기업 이름 없이 언급된다.

**쓰지 않은 자료**: [A2A 저장소 이슈 #1755](https://github.com/a2aproject/A2A/issues/1755)는 "실제 준수율이 거의 0"이라고 주장하지만,
스펙에 없는 옛 메서드(`tasks/send`)로 시험했다는 지적을 받았고 수치도 스레드 안에서 바뀌어 근거에서 뺐다.
시장 점유율이나 도입률 조사는 방법이 공개된 것을 찾지 못했다.

## 6. 언제 쓸 것인가 (권고)

| 상황 | 선택 |
|---|---|
| 한 팀, 한 프레임워크 안에서 역할 나누기 | 프레임워크의 서브에이전트. A2A는 필요 없다 |
| 에이전트가 도구나 데이터를 쓴다 | MCP |
| 다른 팀·회사·프레임워크의 에이전트에 오래 걸리는 일을 맡긴다 | **A2A** |
| Claude Code나 Codex에서 A2A 에이전트를 부른다 | A2A CLI와 Agent Skill, 또는 A2A 호출을 감싼 MCP 서버 |

서버는 1.0으로 만들고 0.3 호환을 켠다. 이유와 실측은 [기본 개념 3절](A2A_기본개념_구조.md#3-03과-10은-그대로는-통하지-않는다)에 있다.

## 7. 다시 확인할 것

- Claude Code와 Codex의 기능 요청에 공식 답변이 달리는지
- CrewAI, Strands, Gemini Enterprise, SAP의 1.0 전환
- Copilot CLI와 Cursor의 지원 여부 (이번에 확인하지 못함)
