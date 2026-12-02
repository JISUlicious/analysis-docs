"""Capture the LlmRequest that ADK 2.15.1 hands to the model, per LLM call.

No network: a scripted mock model records each request and replies from a script.
Usage: python probe_pipeline.py [plain|static]
"""
import asyncio, copy, json, sys
from typing import AsyncGenerator
from google.genai import types
from google.adk.agents import LlmAgent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.runners import InMemoryRunner
from google.adk.plugins.base_plugin import BasePlugin

CAPTURED = []

def part_view(p):
    if p.text is not None:
        return {"text": p.text}
    if p.function_call:
        return {"function_call": {"name": p.function_call.name, "args": p.function_call.args}}
    if p.function_response:
        return {"function_response": {"name": p.function_response.name, "response": p.function_response.response}}
    return {"other": str(p)[:80]}

def snapshot(req: LlmRequest, label: str):
    decls = []
    for t in (req.config.tools or []):
        for d in (getattr(t, "function_declarations", None) or []):
            decls.append(d.name)
    return {
        "label": label,
        "model": req.model,
        "system_instruction": req.config.system_instruction,
        "tools": decls,
        "contents": [{"role": c.role, "parts": [part_view(p) for p in (c.parts or [])]} for c in req.contents],
    }

class ScriptedModel(BaseLlm):
    script: list = []
    def __init__(self, **kw):
        super().__init__(**kw)
    async def generate_content_async(self, llm_request: LlmRequest, stream: bool = False) -> AsyncGenerator[LlmResponse, None]:
        n = len(CAPTURED) + 1
        CAPTURED.append(snapshot(llm_request, f"call {n} (framework output)"))
        # What the Gemini adapter would add before sending (BaseLlm helper).
        after = copy.deepcopy(llm_request)
        self._maybe_append_user_content(after)
        if len(after.contents) != len(llm_request.contents):
            CAPTURED[-1]["gemini_adapter_appends"] = [part_view(p) for p in after.contents[-1].parts]
        reply = self.script.pop(0)
        yield LlmResponse(content=reply)

class TracePlugin(BasePlugin):
    def __init__(self):
        super().__init__(name="trace")
        self.log = []
    async def on_user_message_callback(self, *, invocation_context, user_message):
        self.log.append("on_user_message")
        return None
    async def before_run_callback(self, *, invocation_context):
        self.log.append("before_run")
    async def before_agent_callback(self, *, agent, callback_context):
        self.log.append(f"before_agent:{agent.name}")
    async def before_model_callback(self, *, callback_context, llm_request):
        self.log.append("before_model")
    async def after_model_callback(self, *, callback_context, llm_response):
        self.log.append("after_model")
    async def before_tool_callback(self, *, tool, tool_args, tool_context):
        self.log.append(f"before_tool:{tool.name}")
    async def after_tool_callback(self, *, tool, tool_args, tool_context, result):
        self.log.append(f"after_tool:{tool.name}")
    async def after_agent_callback(self, *, agent, callback_context):
        self.log.append(f"after_agent:{agent.name}")
    async def after_run_callback(self, *, invocation_context):
        self.log.append("after_run")

def get_weather(city: str) -> dict:
    """도시의 현재 날씨를 돌려준다."""
    return {"city": city, "weather": "맑음", "temp_c": 21}

def fc(name, args):
    return types.Content(role="model", parts=[types.Part(function_call=types.FunctionCall(name=name, args=args))])

def txt(s):
    return types.Content(role="model", parts=[types.Part(text=s)])

async def main(mode: str):
    model = ScriptedModel(model="scripted-model")
    model.script = [fc("get_weather", {"city": "서울"}), txt("서울은 맑고 21도입니다."), txt("천만에요.")]
    faq_model = ScriptedModel(model="scripted-model")
    faq_model.script = [txt("환불은 구매 후 7일 안에 가능합니다."), txt("다른 질문이 있으면 말씀하세요.")]
    faq = LlmAgent(name="faq_agent", description="자주 묻는 질문 담당", model=faq_model,
                   instruction="FAQ에 답한다.")
    if mode == "transfer":
        model.script = [types.Content(role="model", parts=[types.Part(text="환불 담당에게 넘길게요."),
                         types.Part(function_call=types.FunctionCall(name="transfer_to_agent", args={"agent_name": "faq_agent"}))]),
                        txt("(root 응답)")]
    kw = dict(
        name="weather_agent",
        description="날씨 질문 담당",
        model=model,
        instruction="사용자 이름은 {user_name}이다. 날씨는 반드시 도구로 확인한다.",
        tools=[get_weather],
        sub_agents=[faq],
    )
    if mode == "static":
        kw["static_instruction"] = types.Content(role="system", parts=[types.Part(text="너는 친절한 날씨 비서다. (정적 지침 — 캐시 대상)")])
    root = LlmAgent(**kw)
    plugin = TracePlugin()
    runner = InMemoryRunner(agent=root, app_name="probe", plugins=[plugin])
    sess = await runner.session_service.create_session(app_name="probe", user_id="u1", state={"user_name": "홍길동"})
    msgs = ["환불 규정이 뭐야?", "또 물어봐도 돼?"] if mode == "transfer" else ["서울 날씨 알려줘", "고마워"]
    for i, msg in enumerate(msgs, 1):
        plugin.log.append(f"--- turn {i}")
        async for ev in runner.run_async(user_id="u1", session_id=sess.id,
                                         new_message=types.Content(role="user", parts=[types.Part(text=msg)])):
            pass
    sess = await runner.session_service.get_session(app_name="probe", user_id="u1", session_id=sess.id)
    events = [{"author": e.author, "parts": [part_view(p) for p in (e.content.parts if e.content else [])]} for e in sess.events]
    print(json.dumps({"mode": mode, "calls": CAPTURED, "callback_order": plugin.log, "session_events": events},
                     ensure_ascii=False, indent=1))

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "plain"))
