# A2A 실측 코드

[기본 개념](../A2A_기본개념_구조.md)의 참조 구현. LLM과 API 키 없이 돈다.

```
server.py    Agent Card + 작업 처리. 실제 에이전트는 ExpenseExecutor.execute() 자리에 붙인다
verify.py    서버를 띄워 6개 항목을 검증
probe_wire.py  수신 방식 4종, 재접속, 접근 통제, 버전 확인의 통신 내용을 캡처
```

```bash
pip install -r requirements.txt
python verify.py
python probe_wire.py
```

`verify.py`: ① 카드 발견 ② 한 번에 완료 ③ 되묻기(`INPUT_REQUIRED`) ④ 같은 작업으로 재개 ⑤ 호환을 끄면 0.3 요청 거부 ⑥ 켜면 완료

2026-12-31, Python 3.13과 `a2a-sdk` 1.4.1에서 6개 모두 통과했다.
`probe_wire.py`의 결과는 [동작 분석](../A2A_동작분석.md)에 정리했다. 이 스크립트의 `X-User` 헤더 인증은 시험용이다.
⑤에서 SDK가 찍는 `Method not found` 로그는 의도한 결과다.

`python server.py --compat`으로 띄우면 `http://127.0.0.1:9999`에서 직접 불러 볼 수 있다.
**인증이 없으므로 외부에 열지 말 것.**
