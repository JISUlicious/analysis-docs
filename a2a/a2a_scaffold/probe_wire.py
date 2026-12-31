"""통신 내용 캡처: A2A의 결과 수신 방식과 접근 통제를 실제 HTTP로 확인한다. LLM·외부 네트워크 불필요.

실행: python probe_wire.py   (결과는 ../A2A_동작분석.md 에 정리)
"""
import asyncio
import json
import time

import httpx
import uvicorn
from a2a.auth.user import User
from a2a.helpers import new_task_from_user_message, new_text_part
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import DefaultServerCallContextBuilder, create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import (BasePushNotificationSender, InMemoryPushNotificationConfigStore,
                              InMemoryTaskStore, TaskUpdater)
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import Response
from starlette.routing import Route

from server import build_card

URL = "http://127.0.0.1:9998"
HOOKS = []
SEEN_CONTEXTS = []


class SlowExecutor(AgentExecutor):
    """0.3초 간격으로 산출물을 두 조각 내보내는 느린 에이전트."""

    async def execute(self, context, event_queue):
        SEEN_CONTEXTS.append((context.call_context.user.user_name, context.context_id))
        task = context.current_task
        if task is None:
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)
        up = TaskUpdater(event_queue, task.id, task.context_id)
        await up.start_work()
        for i, chunk in enumerate(["앞부분 ", "뒷부분"]):
            await asyncio.sleep(0.3)
            await up.add_artifact([new_text_part(chunk)], artifact_id="report",
                                  append=i > 0, last_chunk=i == 1)
        await up.complete()

    async def cancel(self, context, event_queue):
        await TaskUpdater(event_queue, context.task_id, context.context_id).cancel()


class HeaderUser(User):
    """시험용: X-User 헤더를 그대로 믿는다. 실제 서비스에서는 인증 결과를 써야 한다."""

    def __init__(self, name):
        self._name = name

    is_authenticated = property(lambda self: bool(self._name))
    user_name = property(lambda self: self._name)


class HeaderContextBuilder(DefaultServerCallContextBuilder):
    def build_user(self, request):
        return HeaderUser(request.headers.get("x-user", ""))


async def hook(request: Request):
    HOOKS.append((dict(request.headers), await request.json()))
    return Response(status_code=200)


def app(http):
    card = build_card(URL)
    card.capabilities.push_notifications = True
    configs = InMemoryPushNotificationConfigStore()
    handler = DefaultRequestHandler(
        agent_executor=SlowExecutor(), task_store=InMemoryTaskStore(), agent_card=card,
        push_config_store=configs,
        push_sender=BasePushNotificationSender(httpx_client=http, config_store=configs))
    return Starlette(routes=[
        *create_agent_card_routes(card),
        *create_jsonrpc_routes(handler, "/a2a", context_builder=HeaderContextBuilder()),
        Route("/hook", hook, methods=["POST"])])


def params(text, config=None, **ids):
    p = {"message": {"messageId": text, "role": "ROLE_USER", "parts": [{"text": text}], **ids}}
    return p | ({"configuration": config} if config else {})


async def rpc(http, method, p, user="alice", version="1.0"):
    headers = {"X-User": user} | ({"A2A-Version": version} if version else {})
    r = await http.post(URL + "/a2a", json={"jsonrpc": "2.0", "id": 1, "method": method, "params": p},
                        headers=headers)
    return r.json()


async def stream(http, method, p):
    t0 = time.monotonic()
    async with http.stream("POST", URL + "/a2a", headers={"X-User": "alice", "A2A-Version": "1.0"},
                           json={"jsonrpc": "2.0", "id": 1, "method": method, "params": p}) as r:
        print("  content-type:", r.headers["content-type"])
        async for line in r.aiter_lines():
            if line.startswith("data:"):
                yield time.monotonic() - t0, json.loads(line[5:]).get("result", line)


def show(label, value):
    print(f"  {label}: {json.dumps(value, ensure_ascii=False)}")


def brief(reply):
    if "error" in reply:
        return {"error": reply["error"]["code"], "message": reply["error"]["message"]}
    task = reply["result"].get("task", reply["result"])
    return {"state": task["status"]["state"], "artifacts": len(task.get("artifacts", []))}


async def main():
    async with httpx.AsyncClient(timeout=10) as http:
        server = uvicorn.Server(uvicorn.Config(app(http), host="127.0.0.1", port=9998, log_level="critical"))
        running = asyncio.create_task(server.serve())
        while not server.started:
            await asyncio.sleep(0.02)

        print("[1] 응답 대기 (기본)")
        t0 = time.monotonic()
        full = await rpc(http, "SendMessage", params("a"))
        show(f"{time.monotonic() - t0:.2f}s 원문", full)
        done = full["result"]["task"]

        print("[2] 바로 받고 나중에 조회")
        t0 = time.monotonic()
        r = await rpc(http, "SendMessage", params("b", {"returnImmediately": True}))
        show(f"{time.monotonic() - t0:.2f}s", brief(r))
        await asyncio.sleep(0.9)
        show("0.9초 뒤 GetTask", brief(await rpc(http, "GetTask", {"id": r["result"]["task"]["id"]})))

        print("[3] 스트리밍")
        async for t, ev in stream(http, "SendStreamingMessage", params("c")):
            show(f"{t:.2f}s {next(iter(ev))}", next(iter(ev.values())))

        print("[4] 끊긴 뒤 다시 붙기")
        async for t, ev in stream(http, "SendStreamingMessage", params("d")):
            if "artifactUpdate" in ev:
                tid = ev["artifactUpdate"]["taskId"]
                break
        print("  첫 조각을 받고 연결을 끊음")
        async for t, ev in stream(http, "SubscribeToTask", {"id": tid}):
            kind = next(iter(ev))
            show(f"{t:.2f}s {kind}", brief({"result": ev[kind]}) if kind == "task" else
                 ev[kind].get("status", ev[kind].get("artifact")))

        print("[5] 웹훅")
        r = await rpc(http, "SendMessage", params("e", {"returnImmediately": True, "taskPushNotificationConfig": {
            "url": URL + "/hook", "token": "my-token"}}))
        await asyncio.sleep(1.0)
        for h, body in HOOKS:
            show(f"수신 token={h.get('x-a2a-notification-token')}", {k: list(v) for k, v in body.items()})

        print("[6] 끝난 작업에 메시지를 더 보내면")
        show("같은 taskId", brief(await rpc(http, "SendMessage", params("f", taskId=done["id"], contextId=done["contextId"]))))
        r = await rpc(http, "SendMessage", params("g", contextId=done["contextId"], referenceTaskIds=[done["id"]]))
        show("같은 contextId, 새 작업", brief(r) | {"새 id": r["result"]["task"]["id"] != done["id"]})

        print("[7] 다른 사용자(mallory)가 alice의 식별자를 쓰면")
        show("GetTask", brief(await rpc(http, "GetTask", {"id": done["id"]}, user="mallory")))
        SEEN_CONTEXTS.clear()
        show("alice의 contextId로 SendMessage", brief(await rpc(http, "SendMessage", params("h", contextId=done["contextId"]), user="mallory")))
        user, ctx = SEEN_CONTEXTS[0]
        show("실행기가 받은 값", {"user": user, "alice의 contextId와 같음": ctx == done["contextId"]})

        print("[8] 버전 헤더")
        for v in ("1.0", "0.3", "99.0", None):
            show(str(v), brief(await rpc(http, "GetTask", {"id": done["id"]}, version=v)))

        server.should_exit = True
        await running


if __name__ == "__main__":
    asyncio.run(main())
