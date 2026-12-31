# A2A(Agent2Agent) 기본 개념과 구조

> 조사: 2026-12-31. 기준 스펙은 **1.0**(공식 사이트의 최신 릴리스 표기), 실측은 Python `a2a-sdk` 1.4.1과 0.3.26.
> 원리와 한계 분석: [동작 분석](A2A_동작분석.md) · 실행되는 예제: [a2a_scaffold](a2a_scaffold/) · 누가 쓰는가: [채택 현황](A2A_채택현황_조사.md)

---

## 1. A2A란

**서로 다른 프레임워크와 회사가 만든 에이전트끼리 일을 맡기고 결과를 받는 공개 프로토콜**이다.
상대의 내부 구현, 메모리, 도구를 몰라도 되고, 공개된 명세(Agent Card)와 작업(Task)만으로 대화한다.
([스펙](https://a2a-protocol.org/latest/specification/))

| | MCP | A2A |
|---|---|---|
| 잇는 대상 | 에이전트 ↔ 도구·데이터 | 에이전트 ↔ 에이전트 |
| 상대의 성격 | 정해진 입력을 받아 실행하는 함수 | 스스로 판단하고, 되묻고, 오래 일하는 주체 |
| 상호작용의 단위 | 도구 호출 | 상태를 가진 작업(Task) |

공식 입장은 "보완 관계"다([A2A and MCP](https://a2aproject.github.io/A2A/topics/a2a-and-mcp)).
다만 [Sander 외 (2026)](https://arxiv.org/abs/2606.19135)는 단기적으로 두 역할을 합치려는 압력이 있고,
장기적으로는 한 프로토콜로 수렴하기보다 계층형 스택이 될 것으로 본다.

이름이 비슷한 ACP가 둘 있다. IBM의 Agent **Communication** Protocol은
[2025년 8월 A2A에 합쳐졌고](https://lfaidata.foundation/?p=7689), Zed의 Agent **Client** Protocol은
편집기와 코딩 에이전트를 잇는 별개의 규격이다.

## 2. 구성 요소

| 요소 | 역할 |
|---|---|
| **Agent Card** | 에이전트의 명함. 이름, 할 수 있는 일(`skills`), 접속 주소와 버전(`supportedInterfaces`), 인증 방식. `/.well-known/agent-card.json`에 둔다 |
| **Message** | 한 번의 발화. `ROLE_USER` 또는 `ROLE_AGENT` |
| **Part** | 내용 조각. 텍스트, 파일, 구조화 데이터 |
| **Task** | 상태를 가진 작업. 오래 걸리거나 되물을 때 이어 가는 기준 |
| **Artifact** | 작업의 산출물. 대화용 Message와 구분한다 |

**작업 상태**: `SUBMITTED` → `WORKING` → `COMPLETED` / `FAILED` / `CANCELED` / `REJECTED`.
중간에 `INPUT_REQUIRED`(정보 부족)나 `AUTH_REQUIRED`(인증 필요)로 멈췄다가 같은 작업으로 재개할 수 있다.

**전송 방식**: JSON-RPC, gRPC, HTTP+JSON 세 가지. 실제 제품은 JSON-RPC만 지원하는 경우가 많다.

**결과를 받는 방법**: 응답 대기, 스트리밍(SSE), 조회(`GetTask`), 웹훅(푸시 알림).

## 3. 0.3과 1.0은 그대로는 통하지 않는다

[공식 변경 목록](https://a2a-protocol.org/latest/whats-new-v1/)에서 연동에 영향이 큰 것만 추렸다.

| 항목 | 0.3 | 1.0 |
|---|---|---|
| 메서드 이름 | `message/send`, `tasks/get` | `SendMessage`, `GetTask` |
| 접속 주소 | 카드의 `url` | 카드의 `supportedInterfaces[]` (버전을 주소별로 표기) |
| 내용 조각 | `TextPart`·`FilePart`·`DataPart` | 단일 `Part` |
| 상태 값 | `completed` | `TASK_STATE_COMPLETED` |
| 추가 | — | 카드 서명, `ListTasks`, 테넌트, `A2A-Version` 헤더 |

버전 헤더가 없는 요청은 0.3으로 간주한다.

**실측** ([a2a_scaffold](a2a_scaffold/)의 서버에 0.3.26 SDK 클라이언트로 접속):

| 서버 설정 | 0.3 클라이언트의 결과 |
|---|---|
| 1.0만 | 카드 해석 단계에서 실패 (`url` 필드 없음) |
| 1.0 + 호환 모드 | 정상 완료. SDK가 카드에 0.3용 필드를 함께 넣어 준다 |

→ **서버를 새로 만들면 1.0을 기본으로 하고 0.3 호환을 켜 두는 편이 안전하다.** 아직 0.3에 머문 제품이 많다.

## 4. 보안에서 알아 둘 것

- **카드 내용은 믿을 수 없는 입력이다.** 카드의 자연어 설명이 상대 에이전트의 선택을 좌우하므로 조작 대상이 된다.
  [Guirao Aguilera 외 (2026)](https://arxiv.org/abs/2611.18887)는 카드 조작 공격을 10가지로 분류했다.
- **스펙을 지켜도 남는 약점이 있다.** [A2ABreak (2026)](https://arxiv.org/abs/2609.10871)는 구현 버그가 아닌
  프로토콜 수준 취약점 11건을 보고했다. 보호되지 않은 컨텍스트 식별자를 통한 맥락 주입, 위임이 이어질 때의 신원 유실,
  검증되지 않은 능력 광고가 예다. 도구의 정밀도는 73.3%로 보고됐다.
- **버전 확인이 늦다.** [Varshney (2026)](https://arxiv.org/pdf/2610.30151)의 실험에서 A2A SDK는
  버전이 `99.0.0`이라고 적힌 카드를 상대로도 작업을 끝까지 수행했다. 카드의 버전은 거르지 않고 요청마다 `A2A-Version` 헤더로만 확인한다.
  서버 쪽에서는 헤더가 `99.0`이거나 없으면 `-32009`로 거부하는 것을 확인했다(`a2a-sdk` 1.4.1, 호환 끔).

실무 기본값(이 문서의 권고): 접속할 상대를 허용 목록으로 고정하고, 인증을 필수로 하고, `contextId`를 호출자 신원에 묶고,
받은 카드와 결과를 프롬프트에 넣을 때 외부 입력으로 다룬다.

## 5. 더 채울 것

- [ ] 인증 구성 예제 (OAuth2, 카드 서명 검증)
- [ ] ADK `RemoteA2aAgent`와 `AgentTool` 위임의 차이 ([AgentTool 분석](../google-adk/agent-tool/AgentTool_동작분석.md)과 연결)
- [ ] 하네스 간 실제 연동 (예: OpenClaw ↔ Hermes)
