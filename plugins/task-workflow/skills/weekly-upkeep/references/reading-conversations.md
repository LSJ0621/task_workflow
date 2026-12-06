# 대화 기록에서 사용자 말 뽑기

주 1회 정리의 "읽는다" 단계에서 쓴다. 세션 기록은 `~/.claude/projects/<폴더 이름>/<세션 id>.jsonl`에 있다. 한 줄이 JSON 하나다.
세션 기록에는 도구 결과와 시스템이 넣은 글이 훨씬 많다. 다 읽으면 양이 너무 많으니 사용자가 친 말만 뽑는다. 앞뒤가 필요한 곳만 그 세션 파일에서 더 읽는다.

## 명령

`SINCE`에 "지난 실행 뒤"의 날짜를 넣는다. 그날부터 지금까지 사용자가 친 말이 세션별로 묶여 나온다. 한 세션 안에서는 시각 순서다.

```bash
SINCE=2025-03-02
python3 - "$SINCE" <<'PY'
import glob, json, os, re, sys
from datetime import datetime
since, me, seen = sys.argv[1], os.environ.get("CLAUDE_CODE_SESSION_ID", ""), set()
for path in sorted(glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl")), key=os.path.getmtime):
    sid, rows, scheduled = os.path.basename(path)[:-6], [], False
    if sid == me or datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d") < since:
        continue
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "user":
            src, body = d, (d.get("message") or {}).get("content")
        elif d.get("type") == "attachment" and (d.get("attachment") or {}).get("type") == "queued_command":
            src, body = d["attachment"], d["attachment"].get("prompt")
        else:
            continue
        origin = src.get("origin") or {}
        scheduled = scheduled or origin.get("subkind") == "scheduled-trigger" or d.get("turnOrigin") == "scheduled"
        if origin.get("kind") != "human" or src.get("isMeta") or d.get("uuid") in seen:
            continue
        seen.add(d.get("uuid"))
        if isinstance(body, list):
            body = "\n".join(b.get("text") or "[그림]" for b in body if isinstance(b, dict))
        text = re.sub(r"<(system-reminder|artifact-view-context|side-sessions-event|bash-input|bash-stdout|bash-stderr)\b.*?</\1>", "", body or "", flags=re.S).strip()
        when = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
        if text and when[:10] >= since:
            rows.append("%s | session:%s | %s\n%s\n" % (when, sid, os.path.basename(os.path.dirname(path)), text[:1500]))
    if rows and not scheduled:
        print("\n".join(rows))
PY
```

나오는 꼴은 아래와 같다. 첫 줄은 그 말이 나온 때(이 컴퓨터의 시각), 세션 id, 세션 폴더 이름이다. 그 아래가 사용자가 친 글이다.

```
2025-03-04 14:02 | session:3f2a9c1e-0b7d-4e55-9a10-6c2d8e4f1b73 | -Users-me-dev-budget-app
그래서 뭘 고르라는 거야?
```

메시지 수는 출력에서 `| session:`이 든 줄을 세면 된다.

## 이 명령이 기대는 것 (2026-12-06에 실제 세션 기록으로 확인)

| 가르는 것 | 세션 기록의 칸 |
| :- | :- |
| 사용자가 친 글 | `type`이 `user`이고 `origin.kind`가 `human`이고 `isMeta`가 없다. 글은 `message.content`(글자열이거나 `text`·`image` 블록의 목록) |
| 에이전트가 일하는 중에 사용자가 친 글 | `type`이 `attachment`, `attachment.type`이 `queued_command`, `attachment.origin.kind`가 `human`. 글은 `attachment.prompt`. `user` 줄로는 따로 남지 않는다 |
| 도구 결과 | `type`이 `user`인데 `origin`이 없고 `content`에 `tool_result` 블록이 있다. 뺀다 |
| 시스템이 넣은 글(스킬 본문, 알림, 서브에이전트가 끝났다는 글) | `isMeta`가 참이거나 `origin.kind`가 `task-notification`, `peer`다. 뺀다 |
| 예약 실행 세션 | `origin.subkind`가 `scheduled-trigger`이거나 `turnOrigin`이 `scheduled`인 줄이 있다. 그 세션은 통째로 뺀다 |
| 사용자가 `!`로 친 셸 명령과 그 출력 | `origin.kind`가 `human`인데 글이 `<bash-input>`, `<bash-stdout>`, `<bash-stderr>` 묶음뿐이다. 묶음을 지우면 글이 비어 빠진다. 명령이지 에이전트에게 한 말이 아니다 |
| 이 세션 자신 | 파일 이름이 환경 변수 `CLAUDE_CODE_SESSION_ID`와 같다. 뺀다 |
| 이어서 연 세션에 복사된 같은 글 | `uuid`가 같다. 한 번만 싣는다 |
| 그 말이 나온 때 | `timestamp`(UTC). 이 컴퓨터의 시각으로 바꿔 찍는다 |

- 서브에이전트의 기록은 `<세션 id>/subagents/` 아래에 따로 있어서 위 명령이 읽지 않는다. 거기에는 사용자가 친 글이 없다.
- 사용자가 친 글 앞에 앱이 끼워 넣는 묶음(`<system-reminder>`, `<artifact-view-context>`, `<side-sessions-event>`)은 지운다.
- `<wake …>` 묶음은 사용자가 다른 화면에서 이 세션에 보낸 말이다. 안의 `<message from="human">`이 사용자 말이다.
- `<pasted_content …>`는 사용자가 붙여 넣은 글이다. 사용자가 한 말이 아니라 자료다.
- 글 하나는 1,500자에서 자른다. 붙여 넣은 긴 글 때문이다. 잘린 말을 `사용자 말:`에 옮겨야 하면 그 세션 파일에서 전체를 읽는다.
- 사용자가 대화하던 세션에서 "이번 주 정리 돌려"라고 해서 돌았으면 그 세션의 말은 이 명령에 나오지 않는다. 그 세션의 지적은 지금 대화에서 직접 본다.
- 예약 실행 세션에서 사용자가 이어서 한 말도 같이 빠진다. 주 1회 정리의 세션에서 사용자가 한 말은 그 자리에서 `leave-memo`로 남기므로 다시 읽지 않아도 된다.

## 안 될 때

앱이 바뀌면 칸 이름이 달라질 수 있다. 출력이 비었거나, 도구 결과나 시스템 글이 섞여 나오거나, 오류가 나면 그 자리에서 고쳐 쓴다. 따로 관리하는 스크립트 파일은 만들지 않는다. 형식이 바뀔 때마다 스크립트와 시험을 같이 고치는 일이 이 일보다 커지기 때문이다.

1. 최근 세션 파일 하나에서 `type`이 `user`인 줄의 칸 이름만 본다. 글 내용은 찍지 않는다.
   ```bash
   python3 -c 'import json,sys,collections; c=collections.Counter(); [c.update([(str((d.get("origin") or {}).get("kind")), bool(d.get("isMeta")), type((d.get("message") or {}).get("content")).__name__)]) for d in map(json.loads, open(sys.argv[1], encoding="utf-8")) if d.get("type")=="user"]; print(c)' <세션 파일>
   ```
2. 사용자가 친 글을 가르는 칸이 무엇으로 바뀌었는지 찾아 위 명령의 조건을 고친다.
3. 고친 명령이 세션 하나에서 사용자 말만 내는지 눈으로 확인한 뒤 전체에 돌린다.
4. 이 문서의 명령과 표도 같이 고친다. 플러그인을 고치는 순서는 [규칙을 고치는 방법](changing-rules.md) "플러그인을 고칠 때"에 있다.

## 읽는 양이 많을 때

출력이 길면(대략 사용자 말 300건이 넘으면) 읽는 일만 서브에이전트 하나에 맡겨도 된다. 맡길 때는 이 문서의 명령, `SINCE` 날짜, 지금 `log.md`에 있는 그 기간의 줄, 찾을 것(SKILL.md "빠진 지적을 채운다"의 기준)을 넘긴다. 돌려받는 것은 `log.md`에 넣을 줄의 후보와 다시 물어본 횟수다. 판단과 규칙 고치기는 넘기지 않는다.

## 적지 않는 것

세션 기록에는 비밀값과 고객 인프라 식별자가 섞여 있을 수 있다. 본 것을 `log.md`, 보고서, 이 스킬의 예시에 옮기지 않는다. 대화 원문을 파일로 떠 두지 않는다. `log.md`에는 근거가 되는 사용자 말 한두 마디만 옮긴다.
