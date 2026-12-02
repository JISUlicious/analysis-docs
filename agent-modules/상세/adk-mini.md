# Google ADK v2.15.1 · mini-swe-agent v2.4.6 모듈 대응 (직접 확인)

- ADK: google/adk-python, 태그 v2.15.1 (2026-11-25), 커밋 4798b7f. 경로 기준 `src/google/adk/`. 링크 접두 https://github.com/google/adk-python/blob/v2.15.1/src/google/adk/
- mini-swe-agent: SWE-agent/mini-swe-agent, 태그 v2.4.6 (2026-07-23), 커밋 a83fcae. 링크 접두 https://github.com/SWE-agent/mini-swe-agent/blob/v2.4.6/src/minisweagent/
- 조사일 2026-11-26. 모두 [코드] (직접 읽음).

## ADK v2.15.1

| 모듈 | 유무 | 이름 | 파일 | 핵심 인터페이스 |
|---|---|---|---|---|
| M1 Model client | ○ | BaseLlm, Gemini, LiteLlm, AnthropicLlm, registry, _fallback_model | models/base_llm.py, models/lite_llm.py, models/anthropic_llm.py, models/registry.py, models/_fallback_model.py | `BaseLlm.generate_content_async(llm_request: LlmRequest, stream: bool) -> AsyncGenerator[LlmResponse]` |
| M2 Loop·Runner | ○ | Runner, BaseLlmFlow | runners.py, flows/llm_flows/base_llm_flow.py (`run_async`의 `while True` + `_run_one_step_async`) | `Runner.run_async(user_id, session_id, new_message) -> AsyncGenerator[Event]` |
| M3 Session 저장 | ○ | BaseSessionService, InMemory/Sqlite/Database/VertexAi SessionService, Session, State | sessions/base_session_service.py 외 | `create_session / get_session / list_sessions / append_event(session, event)` |
| M4 Context 조립 | ○ | request processor(instructions, contents, identity…) | flows/llm_flows/prompt/_instructions.py, flows/llm_flows/context/_contents.py | `BaseLlmRequestProcessor.run_async(invocation_context, llm_request)` 체인. LlmAgent.instruction/global_instruction/static_instruction |
| M5 Context 관리 | ○ | EventsCompactionConfig, LlmEventSummarizer, compaction | apps/_configs.py, apps/compaction.py, apps/llm_event_summarizer.py, flows/llm_flows/context/_compaction.py | App(events_compaction_config=...) — 이벤트 구간을 LLM 요약 이벤트로 대체 |
| M6 Tool | ○ | BaseTool, FunctionTool, BaseToolset, 배치 실행기 | tools/base_tool.py, tools/function_tool.py, flows/llm_flows/tools/_batch_executor.py, _caller.py, _error_handler.py | `BaseTool(name, description)._get_declaration() -> FunctionDeclaration`, `run_async(*, args, tool_context)`. 한 응답의 여러 호출은 asyncio.gather로 병렬. 모델이 지어낸 도구 이름은 `{"error": ...}`(사용 가능한 도구 목록 포함)로 모델에 반환(before_tool 콜백이 먼저 답할 기회를 가짐). 도구 실행 중 예외는 on_tool_error 콜백이 응답을 주지 않으면 그대로 raise |
| M7 MCP client | ○ | McpToolset | tools/mcp_tool/mcp_toolset.py | `McpToolset(connection_params=Stdio/Sse/StreamableHTTP..., tool_filter=...)` → `get_tools()`가 MCP 도구를 BaseTool로 변환 |
| M8 Skills | ○ | SkillToolset, skills.models.Frontmatter | tools/skill_toolset.py, skills/ | `SkillToolset(skills=[...])` — ListSkills/SearchSkills/LoadSkill/UnloadSkill/LoadSkillResource/RunSkillScript 도구로 점진 로드 |
| M9 Memory | ○ | BaseMemoryService, InMemory/Sqlite/VertexAiMemoryBank/VertexAiRag | memory/base_memory_service.py 외, tools/load_memory_tool.py, tools/preload_memory_tool.py | `add_session_to_memory(session)`, `search_memory(app_name, user_id, query)` |
| M10 Planning | △ | BasePlanner, BuiltInPlanner(모델 thinking), PlanReActPlanner(프롬프트) | planners/ | `build_planning_instruction(...)`, `process_planning_response(...)` — todo 도구·상태 관리 없음 |
| M11 Sub-agent·Handoff | ○ | sub_agents + transfer_to_agent, AgentTool, Sequential/Parallel/LoopAgent, 2.x workflow 그래프 | tools/transfer_to_agent_tool.py, flows/llm_flows/agent_transfer.py, tools/agent_tool.py, agents/*_agent.py, workflow/ | handoff = `transfer_to_agent(agent_name)`, 도구형 = `AgentTool(agent)` |
| M12 Hook·Callback | ○ | 에이전트 콜백 6종, BasePlugin(전역) | agents/llm_agent.py, plugins/base_plugin.py, plugins/plugin_manager.py | before/after_{agent,model,tool}_callback, on_model_error/on_tool_error. 반환값이 있으면 해당 단계를 대체 |
| M13 Permission·Guardrail | △ | 전용 모듈 없음. 콜백·플러그인으로 구현, FunctionTool(require_confirmation=...) | tools/function_tool.py | before_tool_callback이 dict를 반환하면 도구 실행을 막고 그 값을 결과로 씀 |
| M14 Sandbox·실행 환경 | ○ | BaseCodeExecutor(BuiltIn, UnsafeLocal, Container, Gke, VertexAi, AgentEngineSandbox), BaseEnvironment(Local) | code_executors/, environment/ | `execute_code(invocation_context, code_execution_input) -> CodeExecutionResult` |
| M15 HITL | ○ | ToolConfirmation, request_confirmation 처리, LongRunningFunctionTool, get_user_choice | tools/tool_confirmation.py, flows/llm_flows/request_confirmation.py, tools/long_running_tool.py | `tool_context.request_confirmation(hint=..., payload=...)` → 사용자 응답 FunctionResponse로 재개 |
| M16 Checkpoint·Resume | ○ | ResumabilityConfig, resume 처리, rewind | apps/_configs.py, flows/llm_flows/core/_resume.py, runners.py(`rewind_async`), sessions/_rewind_utils.py | App(resumability_config=ResumabilityConfig(is_resumable=True)), `run_async(..., invocation_id=...)`로 중단된 호출 재개. 상태 원천은 세션 이벤트 |
| M17 Tracing | ○ | OpenTelemetry tracing·metrics | telemetry/tracing.py, telemetry/setup.py, plugins/logging_plugin.py | OTel span(invoke_agent, call_llm, execute_tool) |
| M18 Evaluation | ○ | AgentEvaluator, LocalEvalService, 평가지표(trajectory, response match, LLM judge, rubric…) | evaluation/agent_evaluator.py, evaluation/local_eval_service.py, evaluation/ | `AgentEvaluator.evaluate(agent_module, eval_dataset_file_path_or_dir)`, CLI `adk eval` |

목록 밖 별도 모듈: Artifacts(artifacts/ — 파일 저장소), Auth(auth/ — 도구 OAuth·자격증명), A2A(a2a/, agents/remote_a2a_agent.py), Live/양방향 스트리밍(live/, agents/live_request_queue.py), 모델 fallback(models/_fallback_model.py), context cache(agents/context_cache_config.py), 웹 서버·dev UI(cli/).

## mini-swe-agent v2.4.6 (최소 에이전트)

| 모듈 | 유무 | 이름 | 파일 | 핵심 인터페이스 |
|---|---|---|---|---|
| M1 Model | ○ | Model Protocol, LitellmModel 외 | __init__.py, models/litellm_model.py, models/utils/retry.py | `query(messages) -> dict` (재시도·비용 계산 포함) |
| M2 Loop | ○ | DefaultAgent (README: "Just some 100 lines") | agents/default.py | `run(task)`: `while True: step()`; `step = execute_actions(query())`; 마지막 메시지 role이 "exit"면 종료 |
| M3 Messages 저장 | △ | `self.messages` 리스트 + trajectory JSON 저장 | agents/default.py (`save`) | 매 step 뒤 `save(output_path)` — 재개 기능은 없음 |
| M4 Prompt 조립 | ○ | system_template / instance_template (Jinja) | agents/default.py, config/*.yaml | 메시지 2개(system, user)로 시작 후 누적 |
| M5 Context 관리 | × | 없음 (메시지 누적만) | — | — |
| M6 Tool | △ | 도구는 bash 하나 | models/utils/actions_toolcall.py (`BASH_TOOL`), actions_text.py(정규식 방식) | 호출 형식 오류는 FormatError → 오류 메시지를 user 메시지로 돌려줌. 연속 3회면 종료 |
| M7–M11 | × | MCP, Skills, Memory, Planning, Sub-agent 없음 | — | — |
| M12 Hook | △ | 메서드 override (`query` 주석: "Override to add hooks") | agents/default.py | — |
| M13 Permission·가드 | △ | step·비용·시간 한도, 형식 오류 한도 | agents/default.py (AgentConfig) | step_limit, cost_limit, wall_time_limit_seconds, max_consecutive_format_errors |
| M14 실행 환경 | ○ | Environment Protocol, LocalEnvironment, Docker, Singularity, extra(bubblewrap, swerex_modal…) | environments/ | `execute(action) -> {output, returncode, exception_info}`; 출력 첫 줄이 COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT이면 종료 |
| M15 HITL | △ | InteractiveAgent: human / confirm / yolo 모드, whitelist_actions | agents/interactive.py | confirm 모드에서 명령 실행 전 확인 |
| M16 Resume | × | — | — | — |
| M17 Tracing | △ | trajectory 파일 + inspector | run/utilities/inspector.py | — |
| M18 Evaluation | △ | SWE-bench 실행 스크립트(평가 채점은 외부 swebench 하니스) | run/benchmarks/swebench.py | — |
