"""골격 검증: 발견 · 작업 완료 · 되묻기와 재개 · v0.3 요청 처리. LLM과 외부 네트워크 불필요."""
import asyncio
import socket

import httpx
import uvicorn
from a2a.client import ClientConfig, ClientFactory
from a2a.helpers import get_artifact_text, get_message_text, new_text_message
from a2a.types import Role, SendMessageRequest, TaskState

from server import RPC_PATH, build_app

FAILED = []


def check(label, ok, detail=""):
    print(f"{'✅' if ok else '❌'} {label}" + (f" — {detail}" if detail else ""))
    if not ok:
        FAILED.append(label)


async def start(compat):
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    url = f"http://127.0.0.1:{sock.getsockname()[1]}"
    server = uvicorn.Server(uvicorn.Config(build_app(url, compat), log_level="error"))
    running = asyncio.create_task(server.serve(sockets=[sock]))
    while not server.started:
        if running.done():
            running.result()
        await asyncio.sleep(0.02)
    return url, server, running


async def send(client, text, task=None):
    message = new_text_message(text, role=Role.ROLE_USER)
    if task:
        message.task_id, message.context_id = task.id, task.context_id
    async for event in client.send_message(SendMessageRequest(message=message)):
        last = event
    return last.task


async def legacy_send(url):
    """v0.3 클라이언트가 보내는 요청 모양: 옛 메서드 이름, kind 필드, 버전 헤더 없음."""
    body = {"jsonrpc": "2.0", "id": 1, "method": "message/send", "params": {"message": {
        "kind": "message", "messageId": "m1", "role": "user",
        "parts": [{"kind": "text", "text": "택시비 12000원"}]}}}
    async with httpx.AsyncClient() as http:
        return (await http.post(url + RPC_PATH, json=body)).json()


async def main():
    url, server, running = await start(compat=False)
    async with httpx.AsyncClient() as http:
        card = (await http.get(url + "/.well-known/agent-card.json")).json()
    iface = card["supportedInterfaces"][0]
    check("① Agent Card 발견", iface["protocolVersion"] == "1.0", f"{card['name']} {iface['protocolBinding']}")

    client = await ClientFactory(ClientConfig(streaming=False)).create_from_url(url)
    done = await send(client, "택시비 12000원")
    check("② 한 번에 완료", done.status.state == TaskState.TASK_STATE_COMPLETED,
          get_artifact_text(done.artifacts[0]))

    asked = await send(client, "택시비 신청")
    check("③ 정보가 부족하면 되묻기", asked.status.state == TaskState.TASK_STATE_INPUT_REQUIRED,
          get_message_text(asked.status.message))
    resumed = await send(client, "12000원", task=asked)
    check("④ 같은 작업으로 재개", resumed.id == asked.id
          and resumed.status.state == TaskState.TASK_STATE_COMPLETED)
    await client.close()

    reply = await legacy_send(url)
    check("⑤ 호환 끔: v0.3 요청은 거부", "error" in reply, str(reply.get("error", {}).get("message")))
    server.should_exit = True
    await running

    url, server, running = await start(compat=True)
    reply = await legacy_send(url)
    state = reply.get("result", {}).get("status", {}).get("state")
    check("⑥ 호환 켬: v0.3 요청도 완료", state == "completed", str(state))
    server.should_exit = True
    await running
    raise SystemExit(1 if FAILED else 0)


if __name__ == "__main__":
    asyncio.run(main())
