# Changelog

## 0.11.0 — 2026-12-27

- **리뷰가 끝나면 전용 브라우저를 끄는 설정을 추가했다.** `--set-close-when-done on`으로 한 번 켜 두면 답을 저장한 뒤 브라우저를 정상 종료하고, 다음 실행이 다시 켠다(약 3초). 로그인은 전용 프로필에 남는다. 기본값은 끔이다. 다른 실행이 쓰는 중이거나 ChatGPT 첫 화면·새 탭·빈 탭이 아닌 탭이 열려 있으면 끄지 않는다. 숨은 채로 남은 브라우저가 메모리 0.8GB와 하루 CPU 약 1.1시간을 쓰던 문제다.
- **환경 점검이 로그인용으로 남긴 탭을 로그인이 확인되면 닫는다.** 전에는 한 번 남긴 탭을 다음 점검이 재사용만 하고 닫지 않아 ChatGPT 화면이 계속 떠 있었다. 사용자가 직접 연 탭과 다른 리뷰가 답을 기다리는 탭은 건드리지 않는다.
- **브라우저를 강제로 정리할 때 그 프로필의 브라우저 본체에만 종료 신호를 보낸다(macOS·Linux).** `pkill -f <프로필 경로>`는 이름이 같은 말로 시작하는 다른 프로필(`browser-profile-comet`)의 브라우저와, 명령줄에 그 경로가 적힌 다른 프로세스까지 끝냈다.
- **답이 다 나왔는데도 최대 대기 시간까지 기다리던 문제를 고쳤다.** ChatGPT 화면이 바뀌어 답의 복사 단추가 전보다 바깥쪽 묶음에 있는데, 도구가 거기까지 찾지 않아 끝난 답을 끝나지 않은 것으로 보았다. 이제 그 질문과 답의 묶음 안에서 찾는다.
- 재시도할 때 브라우저가 꺼져 있으면 다시 켠다.

## 0.10.1 — 2026-12-27

- **작업 폴더의 파이썬 파일을 실행하던 문제 수정.** 첫 실행 설정(`setup.sh`)은 파이썬을 `-I -X utf8`로 띄운다. MCP 작업 실행기는 `-m` 대신 파일 경로로 띄우고, `--install`의 pip은 플러그인 폴더에서 띄운다. 작업 폴더에 `json.py`나 `pip.py` 같은 파일이 있어도 부르지 않는다.
- **설치 안내 수정.** 0.10.0 설명글은 `pipx install 'insane-review[mcp]'`로 깔라고 했지만 PyPI 게시가 끝나지 않아 그 이름으로는 설치되지 않는다. 이 저장소 주소로 까는 명령으로 바꿨다.
- **윈도우에서 첫 환경 점검(`--check-env`)부터 멈추던 문제 수정.** 윈도우 파이썬에 없는 신호(`SIGHUP`)를 불러 바로 멈췄고, 그것을 넘겨도 `✓`나 한글을 찍다가 멈췄다. 코드를 묶을 때 `npx.cmd`를 못 찾던 것과, 다른 실행이 살아 있는지 보려다 그 프로세스에 Ctrl+C를 보내던 것도 고쳤다. MCP 서버도 윈도우에서 시작한다.
- 윈도우에서 `insane-review --prompt "낱말이 여럿인 질문"`을 치면 첫 낱말만 넘어가던 문제와, 저장한 답의 줄바꿈이 두 배가 되어 표가 깨지던 문제를 고쳤다.
- **검토하려는 저장소에 심어 둔 `repomix`를 실행할 수 있던 문제 수정.** 코드를 묶는 `npx repomix`를 그 저장소 안에서 띄워, `node_modules/repomix`(같은 판)나 `.npmrc`가 들어 있으면 그것을 따랐다. 이제 사용자의 홈 폴더에서 띄운다. 윈도우가 지금 폴더에서 먼저 찾는 `npx.cmd`와, `PATH`에 `./node_modules/.bin`처럼 상대 경로로 적힌 폴더의 `npx`도 부르지 않는다. 사내 npm 주소를 저장소의 `.npmrc`에만 적어 두었거나 asdf 같은 도구로 Node 판을 저장소에만 정해 두었다면 홈 폴더에도 정해 두어야 한다. 묶음의 내용은 전과 같지만, 자주 바뀐 파일을 뒤에 두던 순서는 폴더 순서로 바뀐다.
- **MCP로 맡긴 검토가 끝나는 바로 그 순간에 상태를 물으면, 성공한 검토도 "실패"로 답할 수 있던 문제 수정.** 끝난 기록을 먼저 보고 프로그램이 살아 있는지를 나중에 보는 사이에 끝나면 그랬다. 이제 기록을 한 번 더 본다.
- 윈도우와 리눅스에서 다시 입력하기 전에 입력창이 비워지지 않던 문제를 고쳤다(맥 단축키만 눌렀다).

## 0.10.0 — 2026-12-07

- Claude Code 밖(셸, MCP 호스트)에서도 쓸 수 있게 PyPI 패키지 `insane-review`를 추가했다(이슈 #2). 콘솔 스크립트 `insane-review`는 엔진 인자를 그대로 넘기고, `insane-review-mcp`는 stdio MCP 서버다(`pip install 'insane-review[mcp]'`).
- MCP 도구는 작업 방식이다: `insane_review_start`가 job_id를 즉시 돌려주고, `insane_review_status`·`insane_review_result`로 회수한다. `insane_review_check_env`는 실패해도 서버를 죽이지 않고 할 일을 안내한다. 동시 실행은 1개, 상태는 `~/.insane-review/jobs/`(0700/0600, `INSANE_REVIEW_JOBS_DIR`)에 남아 서버를 다시 띄워도 회수된다.
- 엔진 `bin/pack_and_ask.py`는 수정하지 않고 wheel에 그대로 포함한다. 원격 다운로드·고정 SHA 없음. 모델 고정값도 두지 않고 엔진 기본값에 맡긴다.
- PyPI 배포 워크플로(Trusted Publishing, TestPyPI → PyPI)와 `tests/mcp` 테스트 job을 추가했다. 플러그인 구조(commands·skills·setup)는 그대로다.
- 설계 출처: devswha/insane-review-mcp(MIT). 제안·참고 구현에 감사드린다.

## 0.9.1 — 2026-12-05

- SKILL.md 근거 문구에서 gajae-code(gjc) 언급을 뺐다. 동작 변화 없음.

## 0.9.0 — 2026-12-04

- 브릿지가 연 탭을 `~/.insane-review/tabs.json` 장부에 적고, 다음 실행 시작 때 주인 실행이 죽었거나(SIGKILL·크래시) idle TTL(기본 max(2시간, Pro 최대 대기×2), `INSANE_REVIEW_TAB_IDLE_TTL`)을 넘긴 탭을 CDP로 닫는다. 사용자가 직접 연 탭은 장부에 없어 건드리지 않는다. 출처 개념: ida-pro-mcp의 idb 세션 idle TTL.

## 0.8.0 — 2026-11-23
- Codex에서도 같은 스킬로 동작. 환경 점검(`--ensure-env`)·온보딩·`--harvest` 회수 절차를 SKILL.md로 옮겨 커맨드가 없어도 스킬만으로 실행된다. 커맨드는 첫 실행 설정과 인자 전달만 맡는다.
- Codex 질문 도구 순서·경로 처리를 `references/codex.md`에 정리. Claude Code 동작과 추론 강도 정책(기본 Pro, 명시값 우선)은 그대로다.

## 0.7.0 — 2026-11-22
- Severity-ordered review prompt with file:line and confidence
- Local re-verification of each finding

## 0.6.15 — 2026-11-04
- **답변이 다 나왔는데 회수하지 못하던 문제 수정.** 2026-11 ChatGPT 화면에서 답변 노드의 `data-message-id`·`data-chatgpt-selection-message-id`가 사라지고 `data-chatgpt-search-message-ids`만 남아, 새 답변 판별이 항상 실패했다. 그 결과 `fresh_len=0`으로 "렌더 스톨" 재로드를 3회 한 뒤 최대 대기(55~60분)를 소진하고 실패했다. 이제 이 속성의 id 집합으로도 새 답변을 판별한다.
- **강제 종료 때 회수 탭이 남아 같은 채팅이 두 번씩 열리던 문제 수정.** SIGTERM·SIGHUP(백그라운드 시간 제한, `timeout`)을 받으면 `finally`를 건너뛰고 즉사해 탭이 남았다. 이제 정상 종료 경로로 탭을 닫는다.
- 검증: 라이브 전송→회수 31초 성공(`instant`), 85,220자 Pro 답변 `--harvest` 회수 성공, SIGTERM 탭 수 대조(패치 전 6→7 잔존, 패치 후 6→7→6), `py_compile`·`test_effort_ui.py` 통과.

## 0.6.14 — 2026-10-28
- **`--continue-chat CHAT_URL|MANIFEST` 추가 (PR #7).** 기존 대화에 후속 메시지를 보내고 그 턴만 회수한다. 새 채팅·패킹·첨부가 없고, 판당 전송은 정확히 한 번이라 재시도는 회수만 한다. `--harvest`와 함께 쓸 수 없다.
- **처음 쓰는 사용자의 로그인 탭이 닫히던 문제 수정 (PR #3).** `--ensure-env` 로그인 점검이 연 탭을 로그인 여부와 무관하게 닫아, 로그인할 탭이 남지 않았다. 이제 기존 chatgpt.com 탭은 재사용하고, 로그인이 확인된 새 탭만 닫는다.
- **모델 메뉴가 `모델\nGPT-5.6 Sol`처럼 라벨 줄과 값 줄로 오면 라벨을 모델명으로 읽던 문제 수정 (PR #5 일부).** 모델 패턴이 맞는 줄을 이름으로 쓴다. 나머지 변경은 0.6.10~0.6.13 피커 재작성으로 이미 대체됐다.
- **`--force-answer-after`가 조용히 실패하던 문제 개선 (#6).** 첫 클릭 실패를 바로 알리고, 현재 UI에 '지금 답변 받기' 버튼 자체가 없으면 6회 재시도 없이 "이 UI에서 무효"를 한 번 알린 뒤 자연 완료를 기다린다.
- 검증: 오프라인 회귀 37개 통과, `py_compile` 통과. 라이브 전송은 하지 않았다.

## 0.6.13 — 2026-10-27
- **닫힌 버튼의 라벨 줄 때문에 추론 단계 검증이 실패하던 문제 수정.** ChatGPT 모델 버튼이 `추론 수준\nExtra High`처럼 라벨 줄과 값 줄을 함께 보여 주면서, 슬라이더 선택은 성공했는데 닫힌 버튼 재검증에서 단계를 읽지 못해 전송 전에 멈췄다(2026-10-27 라이브 재현, `--model '매우 높음'`). 이제 마지막 줄을 값으로 읽고, 같은 줄에 `추론 수준`·`Reasoning`·`Thinking` 같은 라벨이 앞에 붙은 경우도 받는다. 긴 별칭 우선(High가 Extra High를 잡지 않음)과 모델명만 있는 텍스트를 단계로 오인하지 않는 방어는 그대로다.
- 검증: 오프라인 회귀 37개(신규 2개 RED→GREEN) + 라이브(`select_model('매우 높음')`·`'xhigh'` 검증 통과, 전송 없음).

## 0.6.12 — 2026-10-14
- **gptaku-core 라우팅 조정.** 실제 대화에서 잘못 지목된 사례에 맞춰 `routing.json`의 키워드·제외어를 고쳤다. gptaku-core 0.1.1과 함께 적용된다.

## 0.6.11 — 2026-10-13
- **gptaku-core 라우팅 적용.** `gptaku-core`를 의존성으로 선언하고 `routing.json`을 추가해, 이 플러그인 스킬에 맞는 요청이 오면 직접 처리하거나 기본 도구를 쓰기 전에 이 스킬을 먼저 쓰게 했다. 기존 사용자는 업데이트 후 `/reload-plugins`를 실행하거나 플러그인을 다시 설치해야 gptaku-core가 함께 설치된다. 끄기: `GPTAKU_ROUTER=off`.

## 0.6.10 — 2026-10-02

v0.6.9 배포 후 코드 검토 반영.

- **요청 단계가 UI에 없으면 원래 단계로 복원**: 탐색 중 슬라이더를 움직인 채 실패하면 계정의 추론 단계(sticky)가 최고 단계로 바뀐 채 남았다. 실패 시 시작 단계로 되돌린다.
- **늦게 뜨는 모델 버튼 대기**: 입력창이 모델 버튼보다 먼저 그려져, 페이지 로드 직후 선택이 "스위처 미확인"으로 실패하던 문제(라이브 재현). 버튼이 보일 때까지 최대 10초 기다린다.
- **`--require-model` 실패 원인 표시**: "화면 모델명='6'" 또는 "판독 불가(Pro 단계에서만 모델명 표시)"로 구분해 출력. 현재 UI는 Pro 단계에서만 모델명(`6`)을 보여 주므로, 문서·council 예시의 `--require-model "GPT-5.6"`(항상 중단되는 값)을 제거하고 주의 문구로 교체.
- 리포트 `- 모델:` 줄 해석 문서화: 괄호 안이 검증된 추론 단계, 비-Pro 단계의 모델명은 `Unknown Model`.
- 검증: 오프라인 회귀 35개(신규 2개 RED→GREEN) + 라이브(로드 직후 즉시 Pro 선택, `GPT-5.6`/`6` 고정 진단, High 선택 후 Pro 복귀).

## 0.6.9 — 2026-10-02

ChatGPT 웹 UI 재개편 대응 + 요청 추론 강도 적용.

- 새 모델 버튼·Chat/Work(`aria-pressed`)·power 슬라이더·ID 없는 입력창 첨부 범위·응답 DOM(UUID 속성) 대응. 구 UI 경로 유지.
- `--effort` 신설(`--model` 별칭). 미지정은 Pro, 명시한 한국어·영어 단계를 의미로 정규화해 우선 적용. 슬라이더 숫자가 아닌 단계 라벨과 닫힌 버튼 표시로 검증하고, 미지원·충돌·불일치·Chat 전환 실패는 전송 전에 중단.
- 응답 회수: UUID로 신규 응답 식별, 본문만 추출(질문 혼입 방지), 같은 assistant 턴의 복사 버튼으로만 완료 판정.
- 검증: 오프라인 회귀 33개 + 라이브(instant 전송, `--harvest` 회수, 기본 Pro 합성 파일 첨부 회수).

## 0.6.6 — 2026-08-25

워크스페이스 결속(P2) + 프로젝트 탐색 API 전환.

- **캐시에 workspace_id 결속**: 활성 워크스페이스 = `_account` 쿠키(실측; localStorage `_account` 동일). 캐시 레코드를 `{url, workspace_id}`로 확장(구형 문자열 하위호환·검증 성공 시 자동 승격). 캐시의 워크스페이스가 현재와 다르면 **goto 없이 즉시 dead** — 죽은 URL을 열어 에러 팝업을 띄우는 단계 자체를 생략하고 현 워크스페이스에서 재탐색/재생성.
- **프로젝트 탐색 API 1순위(`find_project_url_api`)**: 실측 2026-08-25 — 프로젝트가 사이드바에 `a[href]`로 렌더되지 않고 '프로젝트' 페이지 뒤로 이동해 DOM 탐색이 구조적으로 실패. `/backend-api/gizmos/snorlax/sidebar`를 in-page fetch(세션 accessToken)로 표시이름 정확 일치 조회 → `short_url`로 홈 URL 구성. 언어·가상화·접힘 무관. DOM 탐색·생성은 폴백으로 유지.
- 검증: 워크스페이스 불일치 심은 캐시 → 6초 만에 API 재발견·재결속(중복 생성 0건), 구형 레코드 자동 승격, E2E 스모크에서 **실제 스톨 재현 → 재로드 복구 발동 → 80초 회수**(v0.6.5 스톨 복구의 실전 검증까지 겸함).

## 0.6.5 — 2026-08-25

응답 회수 상태머신 재설계 + 프로젝트 생존 판정 4상태화 (2026-08-24 GPT-5.6 Sol Pro 리뷰 P0/P1 반영 + 라이브 실측 추가 원인).

- **단답 20분 타임아웃의 진짜 원인 = 클라이언트 스트림 유실(실측 2026-08-25)**: 전송 후 assistant 노드가 빈 채로 스트리밍 표시도 없이 멈추고, 서버엔 답이 이미 있어 재로드하면 즉시 보인다(어제 "재시도에서 29초 만에 회수"의 실체). 대기 루프에 **스톨 복구** 추가 — 빈 턴·스트리밍 없음이 `STALL_RELOAD_SECS`(기본 45s, env `INSANE_REVIEW_STALL_RELOAD`) 지속되면 결속 대화 URL로 재로드(최대 3회, 재전송 아님).
- **턴완료 판정 교체(GPT 리뷰 P0)**: 전역 copy 버튼 '개수 증가'를 필수 조건으로 삼던 설계 폐기 → 대상 턴 = message-id 차집합의 신규 노드, 종결 = 스트리밍 아님 + (그 턴 컨테이너 안의 copy 버튼 또는 전송 버튼 복귀). 카운트 헬퍼는 셀렉터 **합집합**으로 통일(첫 비영 셀렉터만 세던 방식은 baseline과 현재가 다른 셀렉터를 비교해 delta가 깨졌음).
- **DOM 실측 반영**: 턴 컨테이너 `article[data-turn]` → `section[data-turn]`, copy 버튼은 메시지 div 바깥(컨테이너 툴바)이라 `closest('[data-turn]')`에서 탐색. user 턴에도 copy 버튼이 있어 전역 카운트로는 구분 불가했음.
- **클립보드 대조 강화**: 80자 미만은 정규화 전체 일치(기존: 무조건 통과), 이상은 시작·중간·끝 3조각 대조. 회수는 대상 노드의 copy 버튼만 클릭(전역 마지막 버튼 아님).
- **게이트별 진단 로그**: 상태 줄에 `assistant=현재/기준 fresh_len copy send terminal` 표기 — 막힌 predicate를 로그만으로 확정 가능.
- **manifest 조기 기록**: 대화 URL 결속 즉시 `on_bound` 콜백으로 기록(기존: 최대 60분 대기 후 기록 — 그 사이 죽으면 회수 불가).
- **프로젝트 생존 판정 4상태화(`project_home_state`)**: ok/dead/auth/unknown — 15초 폴링 + 4초 연속 안정, HTTP 401/403/404, 로그인 벽, 가시 dialog/alert 표면의 접근불가 문구(본문 전체 스캔 폐기), `current_url()`(stale `page.url` 폐기), 가시·활성 컴포저만 인정. **unknown(일시 오류)에선 캐시 삭제·프로젝트 생성 금지**, dead도 대체물 검증 후에만 제거 — v0.6.3의 즉시 폐기가 일시 오류에 정상 캐시를 지우고 중복 프로젝트를 만들던 경로 차단. 탐색·생성으로 얻은 URL과 main 진입도 같은 validator 통과 필수.
- **projects.json 동시 실행 보호**: `ensure_project` 전체를 디렉터리 lock(표준 라이브러리, 10분 stale 회수)으로 직렬화 + 프로세스별 고유 tmp. 사이드바 탐색은 `a[href*=/g/g-p-]` 정확 일치 우선, 클릭 폴백은 nav/aside 범위로 한정, 가상화 목록은 한 화면씩 스크롤.
- 검증: 단위(합집합·클립보드 대조·lock 8스레드 lost-update 없음·스톨→재로드 가짜 페이지) + 라이브(4상태 판정 dead/ok/unknown 각 기대값, '즉시' 단답 스모크 31초 회수, `--harvest` 30초 회수, manifest 결속 직후 기록).
- 미반영(P2): 캐시에 workspace id 결속 — 안정적 workspace 식별자 취득 실측 후 별건.

## 0.6.4 — 2026-08-24

- **Fix: first-run setup could wipe `settings.json`** — if the file was corrupted or contained comments (JSONC), the shared update-notifier installer re-wrote it as an empty object plus the hook, silently destroying all user settings. It now refuses to write when parsing fails and writes atomically (tmp + rename). Marketplace-wide propagation of the fix found in the ddiring v0.1.1 external review; reproduction-verified.

## 0.6.3 — 2026-08-23

죽은 프로젝트 캐시(워크스페이스 이동) 생존 오판 수정.

- 계정이 개인→팀 워크스페이스로 이동하면(2026-08-11 실사고) 기존 프로젝트 URL이 "이 프로젝트에 액세스할 수 없습니다" 상태가 되는데, URL이 `/g/g-p-…`로 유지된 채 에러만 뜨는 케이스에서 `project_home_ok`가 살아있다고 오판 → 에러 페이지에서 전송해 채팅이 일반 `/c/…`로 새는 결함 수정.
- `project_home_ok` 판정 강화: ① 최종 URL에 캐시된 그 `g-p-<32hex>` id가 그대로 존재 ② 본문에 접근불가 에러 텍스트(`_PROJECT_ACCESS_ERROR_RE`, 한/영) 부재 ③ 컴포저 존재 — 셋 다 만족해야 생존.
- 사망 판정된 캐시 엔트리는 `ensure_project`에서 즉시 폐기 저장 — 매 런마다 죽은 URL로 goto하며 에러 팝업을 반복하지 않는다(이후 사이드바 탐색→신규 생성 경로로 자동 복구).
- 라이브 검증(2026-08-23): 죽은 URL→False, 살아있는 URL→True, 신규 프로젝트 생성·진입·캐시 갱신 E2E 통과.

## 0.6.1 — 2026-07-23

쿼터 감지 + 셀렉터 폴백 (검증 리서치 후속).

- 사용량 한도(쿼터) 차단 시 최대 대기(Pro 자동 3600s)까지 침묵하던 결함 수정: 대기 루프가 dialog/alert 표면에서 `QUOTA_HINTS`(영/한, 확장 가능)를 보수적으로 대조해 `quota` 상태로 조기 종료 — 전송 경로는 재전송 없이 중단, 회수 경로는 재시도 중단(한도 해제 후 `--harvest` 안내). 오탐 방지를 위해 응답 본문 텍스트는 스캔하지 않으며, 완료된 신규 턴이 있으면 회수가 우선한다(harvest 안전).
- 단일점 셀렉터 4종(copy/stop 버튼, user/assistant 메시지)을 INPUT_SELECTORS 컨벤션의 폴백 리스트로 전환 — 첫 항목=현행 실측, 이후 aria-label·data-testid 프리픽스·`article[data-turn]` 구조 폴백. `count_msgs`/`count_msgs_strict`가 문자열·리스트를 모두 수용.

## 0.6.0 — 2026-07-23

identity 결속 배치 — 2026-07-18 스테일 캡처 사고(옛 채팅 메시지를 새 응답으로 성공 저장·타임아웃 재시도가 중복 채팅 생성) 근본 수정. 2026-07-19 카운슬(codex/gjc/agy) 확정안 구현.

- **대화 URL 결속**: 전송 직후 SPA가 발급하는 대화 URL(`/c/<id>`)을 포착해 회수를 그 채팅에 고정. 대기 중 페이지가 이탈(사용자 클릭/SPA 이동)하면 자동 복귀. 포착 실패 시 `sent-unknown-location`으로 fail-closed 종료(재전송·오염 저장 둘 다 금지).
- **`page.url` 스테일 버그 수정(실측 2026-07-23)**: Playwright `page.url`은 CDP 왕복 없이는 SPA pushState를 반영하지 않음(30s 폴링에도 스테일) — `location.href` 평가 기반 `current_url()`로 교체. URL 포착·이탈 감지·전송 판정 모두 적용.
- **message-id 결속**: 전송 직전 `data-message-id` 집합 스냅샷 → 신규 assistant 턴을 id 차집합으로 판정(count 델타 폐기).
- **재시도 = 회수 재시도**: 대화 URL 확보 후에는 타임아웃·예외 모두 재전송 없이 같은 채팅에서 회수만 재시도(중복 채팅·Pro 쿼터 낭비 제거). `not_sent`(user 턴 미생성)만 재전송 허용, 판정 창 25→40s.
- **run manifest**: 전송 직후 대화 URL·프롬프트 해시를 `.insane-review/manifest_*.json`에 원자적 기록 — 프로세스가 죽어도 회수 가능.
- **`--harvest <채팅URL|manifest>`**: 전송 없이 기존 대화에서 완료된 응답만 회수하는 모드. 타임아웃 실패 메시지에 회수 명령 안내 포함.
- **Pro 최대 대기 자동 상향**: `--model pro` 검증 시 기본 1200s→3600s(`--max-wait`/env 명시값이 우선, `INSANE_REVIEW_PRO_MAX_WAIT`).
- **클립보드 오염 가드**: copy 회수 시 해당 턴 DOM 텍스트 조각과 대조 — 대기 중 사용자가 다른 것을 복사한 경합을 걸러내고 DOM 폴백.
- **프로젝트 오염 방지**: 패킹 첨부 전송에 "이번 첨부만 근거로" 가드 한 줄 자동 부착. 짧은 파일-저장형 응답 경고(하드 차단 아님). 실행 중 전용 창 조작 금지 경고.
- 라이브 E2E: `--harvest`로 7/18 미회수 채팅 완전 회수 + 전송 스모크에서 URL 결속→id-diff 회수→manifest 기록 확인.

## 0.5.8 — 2026-07-23

Pro 장시간 리즈닝이 최대 대기(기본 20분)를 넘기면 빈손 실패하던 문제 수정 — 타임아웃 시 '지금 답변 받기' 자동 클릭 후 답변 회수.

- **타임아웃 최후수단(기본 동작)**: `--force-answer-after` 옵션과 무관하게, 최대 대기 소진 시점에 아직 리즈닝 중이면 자동으로 '지금 답변 받기'를 누르고 `FORCE_TIMEOUT_GRACE_SECS`(기본 240s, env `INSANE_REVIEW_FORCE_GRACE`) 추가 대기 후 플러시된 답변을 회수한다. 20분 리즈닝 끝에 실패로 버리던 응답을 건진다.
- **`click_answer_now` cot v5 UI 대응(실측 2026-07-19)**: 버튼 위치가 우측 리즈닝 flyout → 본문 리즈닝 고정행 `div[data-testid="cot-v5-pinned-row"]` 안 button으로 변경됨. 셀렉터 직행 경로 추가, 구 UI 텍스트 매칭은 폴백으로 유지.
- **force 클릭 폴백**: 고정행이 TransitionGroup 애니메이션 속이라 Playwright 안정성 판정이 2.5s 타임아웃될 수 있음 — 일반 클릭 실패 시 `force=True` 재클릭(신·구 경로 모두).
- 라이브 E2E: 40분+ 리즈닝 중이던 실채팅에서 클릭 성공 → 29초 만에 17,729자 답변 회수 확인.

## 0.5.7 — 2026-07-10

플래그십 교체(GPT-5.5 → **GPT-5.6 Sol**) 실측 반영 — 코어 Pro-티어 자동 추종은 그대로 동작함을 라이브 E2E로 확인.

- **실측(2026-07-10)**: 모델 스위처 = 추론단계 radio(즉시·중간·높음·매우 높음·Pro) + **모델 서브메뉴**("GPT-5.6 Sol" 트리거 → GPT-5.6 Sol/GPT-5.5/GPT-5.4[7/23 종료]/GPT-5.3/o3). Pro 티어는 GPT-5.6 Sol에서 그대로 존재·선택됨. E2E: `--model pro --require-model "GPT-5.6"` → 검증 OK·응답 회수 확인.
- **`read_menu_state` 하드닝**: 모델 서브메뉴가 펼쳐진 상태에선 모델 radio(예: 'GPT-5.6 Sol')도 `menuitemradio`+checked라 추론단계 판정(`effort_checked`)을 덮어쓰던 오염 수정 — 모델명 패턴은 effort 후보에서 제외(실측 재현 후 수정 검증).
- **문서 현행화**: README 5종·council-setup.md의 "GPT-5.5 Pro" → 제네릭 "GPT Pro"(현 플래그십 예시 GPT-5.6 Sol), `--require-model` 예시 "GPT-5.5" → "GPT-5.6"(부분 일치로 "GPT-5.6 Sol"에 매칭). council-setup에 require-model 고정 핀의 fail-closed 함정 경고 추가.

## 0.5.6 — 2026-07-09

"CDP가 자꾸 풀려 재로그인 반복" 원인 조사 후속 — 스테일 브라우저 자동 복구.

- **스테일 CDP 자동 복구**: 전용 브라우저가 떠 있는 동안 디스크에서 자동 업데이트되면 CDP 연결이 `Browser context management is not supported`로 깨진다(실측: Chrome 150.46 실행 중 + 디스크 150.101). 이제 이 에러를 감지하면 전용 프로필 프로세스만 재기동(쿠키 디스크 보존 → **로그인 유지**)하고 1회 재연결한다. 사용자에게 "로그인 풀림"으로 보이던 상황의 상당수가 이 케이스.
- 적용 지점: `probe_login`(환경점검)과 본 실행 경로의 `connect_over_cdp` 양쪽(`connect_cdp` 래퍼).

## 0.5.5 — 2026-07-08

거짓 음성 로그인 판정 제거 + 브라우저별 프로필 분리 (재로그인 반복 문제 수정 1차).

- **로그인 3단계 판정(`login_state`)**: 로그인 벽이 실제로 보일 때만 `no`. 컴포저가 늦게 떠도(SPA 로딩/CF 챌린지) `no`로 오판하지 않고 `unknown` — 멀쩡한 세션에 재로그인을 요구하던 거짓 음성 제거. 판정 전체를 폴링(기존: goto 후 2초 단발 조회).
- **세션 쿠키 진단**: `STATUS`에 `cookie=ok|expired|missing|unknown cookie_exp=…` 추가 — UI 프로브와 무관하게 세션 생사를 원격 진단 가능. `login=unknown` + `cookie=ok`면 재로그인 요구 대신 재점검.
- **브라우저별 프로필 분리(`profile_dir_for`)**: 크로미움 계열은 앱마다 쿠키 암호화 키가 달라 같은 프로필을 다른 브라우저로 열면 세션이 통째로 깨짐 — 기존 프로필은 최초 사용 브라우저(owner)가 소유하고, 다른 브라우저는 접미사 디렉토리 사용.
- Pro 티어 제네릭 라벨링(하드코딩 모델명 제거) 마무리.

## 0.5.4 — 2026-07-08

- **Pro 티어 검증만으로 전환**: `--require-model`의 하드코딩 GPT-5.5 핀 제거 — 모델 버전이 올라가도 Pro 추론단계 검증만으로 동작(모델 자동 추종).

## 0.5.3 — 2026-06-29

저장된 브라우저 자동 기동 — 매 실행 브라우저 재질문 제거.

- **`--ensure-env` 신설 + 자동 기동**: 최초 1회 브라우저를 고르면 `~/.insane-review/config.json`에 저장되고, 이후 실행부터는 CDP가 닫혀 있어도(`browser=down`) **저장된 브라우저를 조용히 자동 기동**한 뒤 진행한다(재질문 없음). `--check-env`는 부작용 없는 순수 점검으로 유지하고, 자동 기동(부작용)은 `--ensure-env`로 분리(CQS). 커맨드 Step 0.5가 `--ensure-env`를 호출한다.
- **저장값-only(폴백 차단)**: 자동 기동은 저장된 선택이 있을 때만 발동하고, 없으면 첫 감지 브라우저로 폴백하지 않는다(사용자 메인 브라우저를 무프롬프트로 띄우던 위험 차단). `browser=wrong`(포트 점유) 시엔 자동 기동하지 않고 포트충돌 안내로 분기.
- **STATUS에 `saved_browser=<name|none>` 토큰 추가** — 커맨드가 "최초 1회만 질문"을 명시적으로 판단.
- agent-council(claude/codex/gjc) 리뷰 반영: CQS 분리 · 폴백 풋건 차단 · `wrong` 가드.

## 0.5.1 — 2026-06-22

- **setup.sh hook 교정 보강** (GPT-5.5 Pro 셀프리뷰 후속): 업데이트 알림 hook을 `"gptaku-update-check"` **문자열 포함 여부로만** 판단해, 옛/깨진 경로를 가리키는 기존 hook이 있으면 "있음"으로 오인하고 교정하지 않던 엣지케이스 수정. 이제 기존 hook을 찾아 command가 올바른 경로와 다르면 **교정**하고, 없으면 추가한다(중복 없이). 격리 3-케이스 테스트로 검증(깨진→교정 / 올바름→유지 / 없음→추가).

## 0.5.0 — 2026-06-22

GPT-5.5 Pro 셀프리뷰의 남은 P1 3건 수정.

- **동명 폴더 → 같은 ChatGPT 프로젝트 병합 방지(P1)**: 자동 프로젝트명을 `폴더명 · 경로해시8`로 만든다. 원격(ChatGPT) 프로젝트 탐색이 표시이름으로만 매칭하던 탓에 다른 폴더(`/a/api`, `/b/api`)의 리뷰 채팅이 한 프로젝트로 섞이던 문제 수정. `--project` 명시 시 그 이름 그대로(사용자 의도 존중). 라이브 검증: `insane-review · c9b510fe` 신규 프로젝트 생성 확인.
- **repomix hermetic config(P1)**: 외부 repomix 설정(CWD의 `.ts/.js/json`·글로벌)이 압축·본문생략(`output.files`)·보안검사를 조용히 바꾸지 못하도록 안전한 임시 config를 만들어 `--config`로 강제. 검증: 외부 `compress:true` 설정을 우리 config가 덮어써 함수 본문 보존 확인.
- **첨부→붙여넣기 폴백 구현 + `--attach` 정합(P1)**: 문서엔 있으나 실제론 없던 폴백을 구현 — 첨부 실패 시 pack이 상한(기본 50,000자, env `INSANE_REVIEW_PASTE_MAX`) 내면 프롬프트에 인라인으로 붙여 전송, 초과면 fail-closed(잘린 컨텍스트 전송 방지). `--attach`는 폴백 없이 첨부만 강제(help 문구도 정정). 검증: 작은 pack→래핑 / 상한 초과→None(fail-closed).

## 0.4.2 — 2026-06-22

- **setup.sh 첫 실행 멱등성 버그 수정(P0)** — insane-review 자기 리뷰(GPT-5.5 Pro)가 찾은 버그:
  - ① 실패해도(node 없음 / 의존성 설치 실패) **완료 마커를 무조건 기록**해 다음 실행이 복구를 영영 건너뛰던 문제 → 핵심 의존성(pyperclip·playwright)이 **실제 import될 때만** 마커 기록(실패 시 미기록 → 다음 실행 재시도).
  - ② 체크 스크립트(cjs) 복사가 실패/스킵됐는데도 **hook을 등록**해 '없는 파일'을 가리키는 깨진 hook이 매 세션 에러내던 문제 → cjs가 **실제 복사돼 자리잡았을 때만** hook 등록.
  - 격리 임시환경 3-케이스 테스트로 검증(성공=마커+hook / cjs없음=hook미등록 / deps실패=마커미기록).

## 0.4.1 — 2026-06-22

- **전용 프로필 스테일 인스턴스 자가복구(버그 수정)**: 전용 프로필에 브라우저가 이미 떠 있는데 디버그 포트는 안 열린 상태(같은 `user-data-dir` 싱글톤 교착 — Chromium이 새 런치를 기존 인스턴스로 포워딩하고 종료시켜 포트가 안 열림)에서 `launch_browser_exe`가 30초 타임아웃나던 버그 수정. 첫 런치(15초)에 포트가 안 뜨면 **전용 프로필 프로세스를 정리(로그인은 디스크 보존)하고 1회 재시도**한다. 충돌 없는 보통 경로(2초 내 포트 오픈)에선 아무것도 종료하지 않아 부작용 0. 크로스플랫폼(mac/linux `pkill -f <프로필경로>`, win PowerShell `CommandLine -like`). 결정적 재현 테스트로 검증: 포트 없는 stale 인스턴스 → 자가복구 → CDP 오픈. Chrome 전용 프로필에서 실제 코드리뷰 7,012자 회수(584s, exit 0)도 확인.

## 0.4.0 — 2026-06-22

크로스플랫폼 + 전용 브라우저 프로필 + 동적 브라우저 선택 (mac/win/linux). GPT-5.5 Pro 셀프리뷰에서 드러난 결함 반영, 실제 Chrome 종단 검증(전용 프로필 CDP 오픈 / insert_text 전송·회수 / 4자 짧은 응답 수락).

- **전용 브라우저 프로필 (P1)**: 브라우저를 항상 별도 `--user-data-dir`(`~/.insane-review/browser-profile`)로 띄운다 — 주 브라우저 세션과 격리. **Chrome 136+는 기본 프로필에서 `--remote-debugging-port`를 정책적으로 무시**(쿠키 탈취 방지)하므로 전용 프로필 없이는 CDP가 안 열렸다. 실측: Chrome이 전용 프로필로 CDP 정상 오픈.
- **크로스플랫폼 브라우저 스캔/실행**: mac(`/Applications`)·windows(Program Files/LocalAppData)·linux(`which`)별로 설치된 크로미움(Chrome/Comet/Brave/Edge/Chromium/Vivaldi)을 감지. 실행은 `open -a`(mac 전용) 대신 직접 exec로 통일해 win/linux 지원.
- **동적 브라우저 선택**: `--list-browsers`/`--launch-browser <이름|경로>` 추가. `--browser`가 임의 이름/경로 수용(기존 `comet|chrome` 고정 choices 제거). 온보딩은 설치 개수(0/1/≥2)별 분기 — 1개뿐이면 전용 브라우저 1개 설치를 권장, 선택은 `~/.insane-review/config.json`에 영속(다음부터 재질문 없음).
- **클립보드 제거(크로스플랫폼 입력)**: 프롬프트 입력을 OS 클립보드+⌘V(mac 전용)에서 Playwright 네이티브 `insert_text`로 교체 — win/linux 입력 깨짐 + 동시 실행 시 클립보드 경합을 동시 해결.
- **길이 하한 제거(버그)**: 정상적인 짧은 응답(예: 4자)이 `>=40`자 하한에 걸려 "너무 짧음 → 실패"로 버려지던 버그 수정(GPT 셀프리뷰 P1 재현). 완료 판정은 새 턴 + copy 버튼 + 8초 텍스트 안정으로 충분하므로 이제 빈 문자열만 거부. 실측: 4자 응답 정상 수락(exit 0).
- check-env가 `os=`·`BROWSERS …` 라인을 출력(온보딩 분기용). 커맨드·SKILL 문서 동기화(브라우저 온보딩 → 전용 프로필/`--launch-browser`, 응답 경로 `.insane-review/`, `--browser` 플래그).

## 0.3.2 — 2026-06-22

- **다이얼로그 행/크래시 수정:** `connect_over_cdp`로 실제 브라우저에 붙을 때 ChatGPT 페이지의 JS 다이얼로그(beforeunload 등)가 playwright 기본 auto-dismiss와 레이스 → `ProtocolError: No dialog is showing` 미캐치 예외로 드라이버 크래시(100% CPU 스핀, 프롬프트 제출 실패). 페이지/컨텍스트에 다이얼로그 핸들러(`_guard_dialogs`)를 등록해 기본 auto-dismiss를 대체하고 레이스를 무시. 실제 ChatGPT 제출→응답 회수로 검증.

## 0.3.1 — 2026-06-22

Hardening of the v0.3.0 project grouping, from a GPT-5.5 Pro self-review of the new code:

- **True fallback on errors**: `ensure_project()` is now fully wrapped so any exception (DOM race, navigation timeout) returns `None` instead of propagating; `main()` then verifies the project composer actually loaded and otherwise falls back to a normal chat. Previously an exception aborted the whole run instead of degrading gracefully.
- **No more missed/duplicate projects**: project lookup now matches by the row's **displayed name** (language-agnostic, no longer depends on Korean `aria-label`s) and **scrolls the sidebar** until the target appears, so a virtualized/long project list no longer causes a same-named duplicate to be created. Create/submit buttons match ko/en/ja with an Enter-key fallback.
- **Path-scoped cache key**: the folder→project URL cache is keyed by `"{absolute path}::{name}"`, so two different folders that share a basename (or the same folder run with different `--project`) never collide.

## 0.3.0 — 2026-06-22

- Chats are now organized into a **folder-named ChatGPT Project** instead of piling up in the general chat list. Each run files its chat under a project matching the current folder name (one project per folder), so the main chat list stays clean.
- Resolution order is **cache → sidebar lookup → create**: the folder→project URL is cached per-repo in `.insane-review/projects.json`, so subsequent runs navigate straight to the project without touching the sidebar. Existing same-named projects are reused (no duplicates); missing ones are auto-created via the "새 프로젝트" modal.
- **Fail-safe**: if a project can't be resolved/created (unsupported plan, UI change, etc.) the run falls back to a normal chat instead of hard-failing. The whole attach / model-verify (GPT-5.5 Pro) / send / retrieve flow is unchanged — only *where* the chat lands.
- New flags: `--project "<name>"` (default = current folder name) and `--no-project` (disable grouping).

## 0.2.1 — 2026-06-21

- Added `setup/setup.sh` (first-run bootstrap): installs the marketplace update-notifier hook and auto-installs the Python deps (`pyperclip`, `playwright`) for the GPT-Pro web bridge. repomix still runs via `npx -y` (no preinstall); browser CDP launch + ChatGPT login stay in the command's interactive onboarding (Step 0.5).
- GitHub star is now opt-in via AskUserQuestion (네 / 아니요): asked once and recorded (`~/.gptaku-setup/insane-review.star.json`), never re-asked. The prompt is shown in the user's current language — falling back to the language detected from recent Claude sessions (else English) when there's no signal yet. No auto-star.

## 0.2.0

- GPT-5.5 Pro (web-only) bridge: repomix pack → subscription ChatGPT Pro via CDP → review retrieval. Standalone reviewer + agent-council web member.
