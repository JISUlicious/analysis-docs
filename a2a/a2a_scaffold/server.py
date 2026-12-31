"""A2A 1.0 서버 최소 골격. LLM 없이 프로토콜 동작만 보여 준다.

실행: python server.py [--compat]   (--compat: 같은 주소에서 v0.3 요청도 받는다)
"""
import sys

import uvicorn
from a2a.helpers import new_task_from_user_message, new_text_part
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill
from starlette.applications import Starlette

RPC_PATH = "/a2a"


def build_card(base_url: str, compat: bool = False) -> AgentCard:
    versions = ["1.0", "0.3"] if compat else ["1.0"]
    return AgentCard(
        name="expense-agent",
        description="경비 신청을 접수한다. 금액이 없으면 되묻는다.",
        version="0.1.0",
        supported_interfaces=[
            AgentInterface(url=base_url + RPC_PATH, protocol_binding="JSONRPC", protocol_version=v)
            for v in versions
        ],
        capabilities=AgentCapabilities(streaming=True),
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        skills=[AgentSkill(id="file-expense", name="경비 접수", tags=["expense"],
                           description="경비 신청 한 건을 접수하고 접수 결과를 돌려준다.")],
    )


class ExpenseExecutor(AgentExecutor):
    """실제 에이전트를 붙일 자리. 하네스 호출은 execute() 안에 넣는다."""

    async def execute(self, context, event_queue):
        task = context.current_task
        if task is None:
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)
        updater = TaskUpdater(event_queue, task.id, task.context_id)
        await updater.start_work()

        text = context.get_user_input()
        if not any(ch.isdigit() for ch in text):
            await updater.requires_input(
                updater.new_agent_message([new_text_part("금액이 얼마인가요?")]))
            return
        await updater.add_artifact([new_text_part(f"접수 완료: {text}")], name="receipt")
        await updater.complete()

    async def cancel(self, context, event_queue):
        await TaskUpdater(event_queue, context.task_id, context.context_id).cancel()


def build_app(base_url: str, compat: bool = False) -> Starlette:
    card = build_card(base_url, compat)
    handler = DefaultRequestHandler(
        agent_executor=ExpenseExecutor(), task_store=InMemoryTaskStore(), agent_card=card)
    return Starlette(routes=[
        *create_agent_card_routes(card),
        *create_jsonrpc_routes(handler, RPC_PATH, enable_v0_3_compat=compat),
    ])


if __name__ == "__main__":
    # 인증이 없으므로 루프백에만 연다.
    uvicorn.run(build_app("http://127.0.0.1:9999", "--compat" in sys.argv),
                host="127.0.0.1", port=9999)
