# Task Workflow

과제와 개인 프로젝트에서 사용할 Codex·Claude Code 스킬 8개와 Claude Code 서브에이전트 1개입니다.
특정 대회, 기술 스택, 문서 형식, 제한시간을 고정하지 않습니다.

| 스킬 | 사용하는 시점 |
| --- | --- |
| `setup-project-guidance` | 프로젝트 AGENTS.md 초안을 제안하고 검수 후 작성·갱신할 때. 새 프로젝트의 지침 파일을 처음 쓸 때 |
| `analyze-task` | 자료를 이해하고 요구사항·데이터·중요 질문을 정리할 때. 요구사항 정의서나 기능 명세를 쓸 때 |
| `maintain-work-notes` | 논의·결정을 기록하고 문서와 필요한 Git 이력으로 정리·재개할 때. 끝나지 않은 작업을 새 세션에 넘길 때 |
| `collaborate-plan-execute` | 계획에 병렬·순차 작업을 반영하거나, 확정된 계획을 위임·통합할 때 |
| `verify-work` | 실제 결과물이 요구사항을 충족하는지 검사하고 핵심 구현을 이해할 때. Claude Code에서는 검증을 서브에이전트 `verifier`에 맡깁니다 |
| `build-screens` | 앱이나 웹의 화면이나 시안을 만들거나 고칠 때. 화면에 넣는 글 고르기, 시안과 다르게 만들게 될 때 묻기, 배치 문제 고치기, 실제 화면을 캡처해 확인하기 |
| `leave-memo` | 작업하는 세션이 사용자 피드백·결정·맥락을 지식 베이스의 지적 기록에 세션 id와 함께 한 줄로 남겨 올리고, 프로젝트 상황판의 자기 묶음을 고치고, 쌓인 프로젝트 지침 후보를 가져갈 때 |
| `weekly-upkeep` | 주 1회 예약 작업이 지적 기록과 그 주의 대화를 읽어 빠진 지적을 채우고, 규칙(스킬, 훅, 전역 지침, 응답 양식)과 요약 문서를 고치고, 한 쪽 주간 보고서를 쓸 때. 사용자가 그 보고서를 볼 때. 사용자가 대화 중에 규칙을 정했을 때 |

지식 베이스 스킬 둘(`leave-memo`, `weekly-upkeep`)을 뺀 나머지는 단독 사용이 가능합니다. 외부 MCP 서버, 개인 API 키가 필요하지 않습니다.
서브에이전트 정의 하나(`verifier`)는 Claude Code에서만 씁니다. 만든 쪽이 아닌 눈으로 확인하는 일이라 따로 뜨고, 읽기와 검사 실행만 합니다. Codex처럼 서브에이전트 정의를 쓸 수 없는 곳에서는 같은 방법이 `verify-work` 스킬에 있어 세션이 직접 합니다.
협업에는 실행 환경이 제공하는 내장 서브에이전트를 사용하고, 사용할 수 없으면 그 제약을 알린 뒤 순차 실행합니다.

## 지식 베이스 (선택)

`leave-memo`, `weekly-upkeep` 두 스킬과 세션 시작 훅은 개인 지식 베이스(마크다운 git 저장소)가 있을 때만 씁니다. 위치는 Claude Code 설정(`~/.claude/settings.json`의 `env.KNOWLEDGE_BASE_DIR`)에 적습니다. 위치를 모르면 두 스킬은 아무것도 쓰지 않고 위치가 없다고 알리고, 훅은 아무것도 넣지 않습니다.

지금 구조는 이렇습니다. 지식 베이스에는 규칙을 두지 않고 기록만 둡니다. 일하는 방법(규칙)은 스킬, 전역 지침, 응답 양식에 있습니다. 작업하는 세션은 사용자가 고치거나 정한 것과 사용자에 대해 새로 알게 된 것을 지적 기록(`log.md`)에 한 줄씩 적고 올립니다(`leave-memo`). 작업 세션은 규칙을 고치지 않습니다. 주 1회 예약 작업이 `weekly-upkeep`을 따라 한 주의 지적 기록과 대화를 읽고 규칙을 고칩니다. 같은 지적이 다시 나면 문장을 더하지 않고 바꾸거나 뺍니다. 그 작업은 맥락 요약과 프로젝트 카드도 고치고, 한 쪽짜리 주간 보고서를 씁니다. 사용자는 변경을 하나하나 검수하지 않고 그 보고서로 확인합니다. 허락은 보안 규칙과 되돌릴 수 없는 일에만 받습니다. 세션이 시작되면 훅이 맥락 요약의 취향 절을 대화에 넣고, 프로젝트 폴더에서 연 세션에는 그 프로젝트의 카드와 상황판 묶음도 넣습니다.

- 스킬과 훅이 지식 베이스에서 읽고 쓰는 곳은 다섯입니다. 지적 기록 `log.md`, 맥락 요약 `wiki/context.md`(취향은 제목이 `taste`로 시작하는 절), 프로젝트 카드 `wiki/projects/`, 상황판 `wiki/board.md`, 주간 보고서 `reports/YYYY-MM-DD.md`. 예전 구조의 기록은 `archive/` 아래에 읽기 전용으로 둡니다.
- 지적 기록 한 줄에는 날짜와 시각, 종류(`feedback`, `decision`, `context`), 있었던 일 한 문장, 사용자가 한 말 그대로, 에이전트가 이해한 뜻(풀이), 세션 id가 들어갑니다. 적을 때 이해한 뜻을 사용자에게 한 줄로 보여 줍니다. 대화 원문은 따로 저장하지 않습니다. 앞뒤 대화는 세션 id로 세션 기록에서 찾습니다. 형식은 `leave-memo/references/memo-format.md`에만 있습니다.
- 프로젝트 작업은 그 프로젝트 폴더에서 연 세션이 사용자와 직접 합니다. 작업 단위가 끝나면 그 세션이 상황판의 자기 프로젝트 묶음을 고칩니다(`leave-memo`). 주 1회 정리가 그 프로젝트에만 걸리는 지적을 묶음의 "지침 후보"에 적어 두면 그 세션이 프로젝트 지침으로 옮깁니다.
- 주 1회 정리는 대화 기록에서 사용자가 친 말만 뽑아 읽습니다. 뽑는 명령은 스크립트 파일이 아니라 `weekly-upkeep/references/reading-conversations.md`에 예로 적혀 있고, 세션 기록 형식이 바뀌면 그 자리에서 고쳐 씁니다. "지난 실행 뒤"는 가장 최근 주간 보고서의 날짜로 압니다. 따로 두는 상태 파일은 없습니다.
- 구조(스킬, 서브에이전트, 훅, 스크립트, 예약 작업, 지식 베이스의 폴더와 형식)는 주 1회 정리가 실험으로 바꿉니다. 한 번에 하나만 하고, 시작과 판정을 지적 기록에 적고 주간 보고서에 싣습니다.
- 0.9.2까지는 매일 새벽에 여러 단계(메모를 기록으로 만들기, 기록 확인, 분석과 규칙 고치기, 정리, 점검 보고)가 돌았습니다. 0.10.0에서 그 스킬 여섯 개와 서브에이전트 하나, 질문 알림 훅을 지웠습니다. 지식 베이스를 새로 만들어 주는 스킬도 지금은 없습니다. 지운 것은 태그 `before-shrink-20261206`에 남아 있습니다.
- 실제 지식 베이스는 각자의 비공개 저장소에 둡니다. 비밀값과 고객 인프라 식별자는 지식 베이스에도 적지 않습니다.

## GitHub에서 설치

플러그인 명령을 지원하는 Codex 터미널에서 실행합니다.

```bash
codex plugin marketplace add https://github.com/LSJ0621/task_workflow.git
codex plugin add task-workflow@task-workflow-marketplace
codex plugin list --json
```

설치 후 새 Codex 채팅 또는 CLI 세션을 시작합니다. CLI에서는 `/plugins`에서도 설치 상태를 확인할 수 있습니다.
COFA 등 다른 컴퓨터에서도 해당 Codex 버전과 운영 정책이 이 설치 방식을 지원해야 합니다.

## Claude Code에서 설치

```bash
claude plugin marketplace add LSJ0621/task_workflow
claude plugin install task-workflow@task-workflow-marketplace
```

설치 후 새 Claude Code 세션을 시작합니다. 스킬 본문은 Codex와 같은 파일을 사용합니다.

## 사용 예시

```text
$analyze-task 첨부 자료와 @참조한 데이터를 분석해줘. 내가 이해할 설명과 중요한 질문까지만 제시해줘.

$maintain-work-notes 합의한 내용과 미정 사항의 상세를 주제별 문서에 기록하고 INDEX.md는 문서 안내 목차로 갱신해줘. 진행을 지속적으로 관리할 필요가 있으면 STATUS.md에 요약과 링크를 남겨줘.

$maintain-work-notes INDEX로 문서 위치를 찾고 STATUS가 있으면 본문을 읽어 현재 상태와 다음 작업을 파악해줘. 이후 요청에서는 STATUS만 해시로 확인하고, 바뀌었거나 읽은 맥락을 기억하지 못하면 STATUS와 필요한 주제 문서를 읽어줘. 구현은 시작하지 마.

$maintain-work-notes STATUS에 남은 작업이 모두 완료됐다면 필요한 결정·근거를 주제 문서에 남기고 Git 보존을 확인한 뒤 완료 내용을 비워줘. 파일과 INDEX 링크는 유지해줘.

$setup-project-guidance 이 프로젝트의 자료와 기존 지침을 확인해서 AGENTS.md 초안과 근거를 제안해줘. 아직 파일에 반영하지 마.

$setup-project-guidance 방금 검수한 초안을 AGENTS.md에 반영해줘. 기존 지침과 사용자 변경은 보존해줘.

$maintain-work-notes 문서를 재정리해줘. 중요한 결정 이유는 유지하고 과거 원문은 확인된 커밋과 당시 경로로 연결해줘.

$collaborate-plan-execute 계획만 작성해줘. 작업 의존관계, 파일 담당 범위, 병렬·순차 실행과 통합 기준을 포함해줘.

$collaborate-plan-execute 확정된 계획을 실행해줘. 독립 작업을 내장 에이전트에 위임하고 결과를 통합해줘.

$weekly-upkeep 이번 주 정리 돌려줘.

$weekly-upkeep 주간 보고 보자. 가장 최근 보고서를 열어줘.

$verify-work 현재 구현이 요구사항을 만족하는지 검사해줘. 프로젝트 기록이 있으면 INDEX·STATUS로 기준 문서를 찾아 현재 내용을 확인하고, 없으면 내가 제공한 요구사항을 사용해줘. 검증만 하고 소스·테스트·설계 파일은 추가하거나 수정하지 마.
```

일반 요청에서도 관련 스킬이 선택될 수 있습니다. 확실히 지정하려면 Codex에서는 `$스킬이름`, Claude Code에서는 `/task-workflow:스킬이름`을 사용하세요.
스킬 선택 자체가 계획 전용 요청을 실행 요청으로 바꾸지는 않습니다.
해시 비교는 STATUS.md에만 적용합니다. 다른 문서의 최신 내용·결정 이유는 주제별 문서에 유지하고, 정확한 과거 원문·변경 전후는 필요할 때 Git에서 확인합니다. 다른 세션에 영향을 주는 중요한 문서 변경은 STATUS에 짧은 요약과 링크로 반영합니다.
설치만으로 모든 세션이나 compact 이후에 규칙이 자동 실행되는 것은 아닙니다. AGENTS 연결이 없는 세션에서는 새 세션·compact 후 `$maintain-work-notes`를 다시 호출하세요. 프로젝트 AGENTS 작성·갱신은 `setup-project-guidance`에 요청합니다. 기본은 초안 제안까지이고 검수한 내용의 반영 요청이 있어야 파일을 수정합니다. 설치·업데이트만으로 AGENTS.md나 전역 설정을 변경하지 않습니다.

## 설치 후 직접 확인

1. 새 세션에서 스킬을 하나씩 명시해 호출하고 의도한 역할로 작동하는지 확인합니다.
2. 가상 자료로 분석을 요청하고, 사실·가정·질문이 구분되는지 확인합니다.
3. 샘플 논의를 기록한 뒤 INDEX가 문서 안내만 담는지, STATUS는 필요한 경우에만 생성되고 진행 요약과 링크를 담는지 확인합니다. 다른 세션에서 INDEX → STATUS가 있으면 본문 확인 → 관련 주제별 문서 순으로 재개해봅니다. 같은 세션에서는 STATUS 해시가 같고 읽은 맥락이 남아 있으면 STATUS 본문 재읽기를 생략하고, 바뀌었거나 기억이 없으면 다시 읽는지 확인합니다. 주제 문서의 해시를 주기적으로 검사하지 않는지도 확인합니다. 완료 정리 후에도 파일·INDEX 링크가 유지되는지 확인합니다.
4. 계획만 요청했을 때 제품 코드·설정 수정이나 구현 작업 에이전트 실행이 없는지 확인합니다. 필요한 읽기 전용 탐색 에이전트는 허용됩니다.
5. 실행과 검증에서는 수정 범위, 실제 검사 결과, 미확인 항목을 확인합니다. 검증만 요청했을 때 소스·테스트·설계 파일을 추가·수정하지 않는지도 확인합니다.
6. 설정 스킬에 초안만 요청했을 때 파일이 바뀌지 않는지 확인합니다. 검수 후 반영을 요청했을 때 기존 지침과 실제 문서 위치가 보존되고, 존재하지 않는 INDEX·STATUS·기술스택 문서를 만들거나 연결하지 않는지 확인합니다. Claude Code 연결도 검수한 범위에서만 적용합니다.
7. 새 세션에서 AGENTS 지침이 로드되는지 확인하고, 실제 compact 뒤 기록 스킬 사용과 STATUS 변경 감지까지 별도로 확인합니다. 문구 추가만으로 자동 복구가 검증됐다고 판단하지 않습니다.

이 저장소의 배포 과정에서는 사용자 Codex에 실제 설치하거나 설치 후 호출하는 테스트를 수행하지 않았습니다.

AGENTS.md의 기록 스킬 사용 안내는 프로젝트 지침이며 실행 훅이 아닙니다. compact 후 자동 복구의 실제 동작은 별도 검증이 필요합니다. [AGENTS.md 공식 안내](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

## 파일 구성

- `.agents/plugins/marketplace.json`: GitHub 저장소를 설치 목록으로 등록하기 위한 설정.
- `plugins/task-workflow/plugin.json`: 표준 플러그인 manifest.
- `plugins/task-workflow/.codex-plugin/plugin.json`: Codex 호환 manifest. 같은 이름·버전·표시 정보를 유지합니다.
- `.claude-plugin/marketplace.json`: Claude Code 설치 목록 설정.
- `plugins/task-workflow/.claude-plugin/plugin.json`: Claude Code manifest. 같은 이름·버전을 유지합니다.
- `plugins/task-workflow/skills/`: 스킬 지침과 필요할 때만 읽는 참고 지침.
- `plugins/task-workflow/hooks/`: 플러그인 훅 설정(`hooks.json`)과 훅이 돌리는 스크립트. 세션이 시작될 때 지식 베이스 맥락 요약의 취향 절을 보여 주고, 세션이 시작된 폴더가 프로젝트 카드의 저장소 위치와 맞으면 그 카드와 상황판의 그 묶음도 보여 주는 훅 하나가 있습니다. `tests/`에 시험이 있습니다.
- `plugins/task-workflow/agents/`: Claude Code 서브에이전트 정의. `verifier`(결과물 검증)가 있습니다.
- 각 스킬의 `agents/openai.yaml`: UI 표시 정보이며 커스텀 서브에이전트 정의가 아닙니다.
- `plugins/task-workflow/skills/leave-memo/references/`: 지적 기록 한 줄의 형식(`memo-format.md`)과 지식 베이스 글쓰기 규칙(`writing.md`).
- `plugins/task-workflow/skills/weekly-upkeep/references/`: 규칙을 고치는 방법(`changing-rules.md`. 세 저장소, 규칙을 두는 곳, 커밋, 플러그인을 고칠 때의 순서, 사용자가 대화 중에 규칙을 정했을 때)과 대화 기록에서 사용자 말을 뽑는 방법(`reading-conversations.md`).

기록 스킬의 참조는 작업별로 나눕니다.
- `reading.md`: 문서 탐색·재개·STATUS 해시 확인. 분석·검증도 이 읽기 규칙을 공유합니다.
- `organization.md`: 문서 역할·기록 내용·결정 기록 형식·폴더·분리·이동·링크.
- `status.md`: 필요한 STATUS의 생성·갱신·완료 정리.
- `history.md`: 문서와 Git의 보존 경계·과거 원문 조회·출처·커밋.

설정 스킬의 `references/project-guidance.md`는 AGENTS에 넣을 지침의 선별·연결·기존 내용 보존 기준을 관리합니다. `references/instruction-surfaces.md`는 도구마다 지침을 둘 수 있는 장치의 표입니다. 기록 스킬은 AGENTS 설정을 담당하지 않습니다.

각 스킬 본문은 필요한 참조를 안내하며, 읽기만 할 때 작성·완료 정리 지침까지 일괄 로드하지 않습니다.

프로젝트별 작업 기록은 이 플러그인을 사용하는 프로젝트 안에 생성합니다.
- `INDEX.md`: 문서별 상대경로 링크·목적·다루는 내용·읽어야 할 상황만 안내하는 목차.
- `STATUS.md`: 필요한 경우 프로젝트의 기존 기록 위치에서 하나를 사용하며, 진행 중·완료 표시, 현재 단계·다음 작업·진행 장애와 문서 링크를 짧게 관리. 완료 내용은 필요한 근거와 Git 원문 보존 후 비우고, 파일·INDEX 링크는 유지.
- 주제별 문서: 기획·설계·정책·검증의 상세 내용·결정 근거·미정 사항.
- 프롬프트: 이번 세션의 구체적인 요청과 추가 지시. 지속적인 진행 정보는 필요한 기록에 반영.

INDEX에 서비스·정책·진행 요약이나 새 세션용 작업 지침을 넣지 않습니다. 기존 혼합 문서는 정보와 결정 상태를 보존하며 역할별로 분리하고 링크를 갱신합니다.
STATUS 변경 확인에는 `git hash-object --no-filters -- <STATUS 경로>`를 사용하고 `-w`는 쓰지 않습니다. 커밋하지 않은 내용도 비교하며, 해시를 문서에 저장하거나 번호를 수동 갱신하지 않습니다. STATUS에 반영되지 않은 다른 문서 변경을 자동 감지하지는 않습니다. 해시는 변경 확인용이고, 완료 내용을 지우기 전 Git 원문 보존 확인은 별도입니다.
플러그인 소스에는 실제 과제, 개인 데이터, 작업 기록을 포함하지 않습니다.

## 수정 후 업데이트

스킬, 훅, 참고 지침을 고칠 때는 이 순서를 따릅니다.

1. main에서 브랜치를 만듭니다.
2. 변경마다 커밋합니다. 훅을 고쳤으면 시험을 돌립니다(`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s plugins/task-workflow/hooks/tests`).
3. 세 manifest(`plugins/task-workflow/plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`)의 버전을 같은 값으로 올리는 커밋을 마지막에 하나 더합니다. 버전이 그대로면 설치본이 갱신되지 않습니다.
4. push하고 PR을 만들어 머지 커밋으로 들입니다(`gh pr merge --merge --delete-branch`). 변경마다 남긴 커밋이 main에 그대로 남게 하려는 것입니다.
5. main으로 돌아가 `git pull --ff-only`를 합니다.
6. 아래 명령으로 설치본을 갱신하고 새 세션을 시작합니다.

사용자 환경에서는 먼저 설치 출처인 Git 저장소를 새로 가져옵니다.

```bash
codex plugin marketplace upgrade task-workflow-marketplace
```

Codex CLI 0.166.0에서는 이 명령이 새 Git 마켓플레이스 스냅샷을 가져오면 그 마켓플레이스의 설치된 플러그인 캐시도 함께 갱신합니다. 일반 업데이트에 삭제·재설치는 필요하지 않습니다.

갱신이 성공한 뒤 새 Codex 채팅 또는 CLI 세션을 시작해 변경된 스킬을 사용합니다. CLI에서는 `/new`로 새 채팅을 시작할 수 있습니다.
이 과정은 설치된 플러그인과 캐시를 갱신하며 프로젝트 안의 작업 기록이나 개인 `AGENTS.md`를 수정하는 작업은 아닙니다.
메뉴로 관리하려면 `/plugins`에서 Task Workflow 마켓플레이스를 선택하고 표시되는 Upgrade 기능을 사용합니다. 정확한 메뉴 표시는 Codex 버전에 따라 다를 수 있습니다.
오류가 발생하면 오류 메시지와 Codex 버전을 먼저 확인합니다. 제거·재설치는 일반 업데이트 절차가 아니라 문제 해결이 필요한 경우의 선택지입니다.

동작 근거: [Codex 0.166.0 마켓플레이스·설치 캐시 갱신 구현](https://github.com/openai/codex/blob/rust-v0.166.0/codex-rs/core-plugins/src/manager.rs#L3026-L3108).

Claude Code에서는 다음 명령으로 갱신하고 새 세션을 시작합니다.

```bash
claude plugin marketplace update task-workflow-marketplace
claude plugin update task-workflow@task-workflow-marketplace
```

## 참고

- [플러그인 패키징과 배포](https://developers.openai.com/plugins/build/plugins)
- [Codex 플러그인 명령](https://learn.chatgpt.com/docs/developer-commands#codex-plugin)
