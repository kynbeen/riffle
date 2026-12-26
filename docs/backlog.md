# 백로그

현재 상태: `docs/current-status.md`

완료된 작업과 남은 실기 검증을 함께 보존한다. 날짜가 붙은 명세와 인계는 당시 결정의 근거이고,
이 파일의 미완료 체크박스가 현재 작업 대기열이다.

## 모듈: 안정화와 시각적 쪽 정렬 (stability-alignment)

- [x] 새 PDF에 매칭되지 않은 기존 PDF 필기 쪽을 결과 미리보기에서도 실제 배경·필기와 함께
  표시한다. SDOCX·Notewise·Goodnotes의 자동 추정 순서와 저장본의 배경·필기 보존을 검증한다.
- [x] SDOCX의 PDF와 별도로 추가한 노트 쪽은 결과 끝에 몰지 않고 가장 가까운 보존 원본 쪽에
  이어 배치한다. 앞쪽 원본이 삭제된 경우의 위치와 원본 페이지 바이트 보존을 검증한다.
- [x] SDOCX의 PDF와 별도로 추가한 노트 쪽도 검토 목록·결과 쪽 수에 포함한다. 단색 배경·필기
  미리보기, 원본 순서 기반 배치, 웹·데스크톱·Android 공통 API와 저장본 바이트 보존을 검증한다.
- [x] **B1** 별도 노트 쪽의 템플릿·이미지 배경을 실제 샘플로 확인하고 미리보기 지원을 확대한다.
  현재 미지원 배경은 제한을 표시하며, 저장 시 원본 페이지와 리소스는 그대로 보존한다.
  - Done 2026-12-25: Checked all 53 real Samsung notes on this PC (read only): each has one separate note page, blank on a plain colour, and all 53 previews are right. None has a template or a picture as background, so there is nothing real to draw one after; the current screen no longer asks for these previews either (since 2026-09-24). What matters is proven: such pages and their picture are saved byte for byte, tests/test_sdocx_rebuild.py. Reopen with a real note that has handwriting on lined paper or on a picture.
- [x] SDOCX의 미매칭 빈 PDF 쪽을 분석 메타데이터로 자동 제외·확인 완료 처리하고 검토 행에서는
  숨긴다. 결과 쪽 수와 저장본을 일치시키며 사용자 제외와 구분해 `빈 원본 자동 생략`으로 알린다.

- [x] 합성 PDF 3개×100쪽과 느린 이미지 렌더를 사용해 미리보기 동시성, 중복 렌더, 캐시 상한,
  헬스체크 응답성을 검증하는 기준 테스트를 추가한다.
- [x] `ComposerSession`의 미리보기 캐시를 크기 제한 LRU와 진행 중 요청 공유 구조로 바꾸고,
  웹 서버에 전역 이미지 렌더 동시성 상한을 추가해 부하 중에도 `/api/health`가 1초 안에 응답하게 한다.
- [x] 브라우저 미리보기를 화면 근처 우선의 제한된 요청 큐로 바꾸고, 같은 이미지 요청을 합치며,
  일시적 GET 실패만 제한적으로 재시도하고 페이지 안에서 다시 시도할 수 있게 한다.
- [x] 필기 파일 업로드를 최소 검증과 분석 작업으로 분리하고 `업로드 → 구조 확인 → 페이지 비교·자동
  매칭 → 필기 좌표 정렬 → 미리보기 준비` 상태를 제공한다. 실패 시 직전 정상 선택을 유지하고
  재업로드 없이 재분석할 수 있는 HTTP·데스크톱 계약과 테스트를 추가한다.
- [x] 문서 합치기와 필기 옮기기에 편집 가능한 결과 파일명 입력을 추가하고 올바른 확장자를 강제한다.
  `문서 비우기`와 `선택 초기화`를 같은 시각적 버튼 체계로 통일하면서 도구별 삭제 경계를 지킨다.
- [x] 자동 `MatchResult`를 사용자 편집 가능한 행 기반 계획으로 변환하는 공통 모델을 추가한다. 모든
  원본·대상 쪽의 단일 포함, 빈 행 금지, 드래그 영향 계산, 확인 상태, 수동 대상 순서 변경을 서버에서
  검증하고 합성 테스트로 고정한다.
- [x] 기존 쪽 매칭 표와 한 장 정렬 미리보기를 약 3쪽 높이의 연속 좌우 비교 화면으로 교체한다.
  지연 로딩, 필기 보기 토글, 불확실·한쪽 전용·수동 변경 강조, 행별 확인, 드래그 전 영향 경고,
  미확인 저장 경고를 구현한다.
- [x] 터치·키보드용 대상 쪽 위·아래 이동 버튼을 추가한다. 제외한 원본·대상 쌍은 이동에
  참여하지 않으며, 확인 취소·경계 이동·변경 중 계획 교체를 실제 JavaScript 실행 테스트로 검증한다.
- [x] 모바일·데스크톱 크기의 Edge에서 새 이동 버튼의 배치와 확인 대화상자 왕복을 검증한다.
  2026-09-06 Playwright 1440×1000·390×844에서 실제 파일 선택, 이동 취소·수락, 확인 상태 초기화,
  빈 원본 자동 생략을 확인했다. 모바일에서 회전 화살표가 파일 선택 버튼을 덮던 오류도 수정했다.
- [x] 행 기반 결과 순서와 대응을 Samsung Notes와 Notewise 저장 경로에 적용한다. 대상 재정렬,
  새 파일 전용 쪽, 필기가 있는 옛 파일 전용 쪽을 보존하고 안전하게 지원할 수 없는 형식·계획은
  저장 전에 명시적으로 거부한다.
- [x] 단위·HTTP·정적 UI·브라우저 상호작용·구조 보존 검사를 모두 실행하고, 명세 성공 기준별 증거를
  점검해 완료된 체크박스와 상태를 갱신한다.

## 모듈: Goodnotes와 Flexcil 지원 가능성 조사 (goodnotes-flexcil-research)

- [x] Goodnotes와 Flexcil의 공식 내보내기·가져오기 형식, 편집 가능한 펜 데이터와 페이지 대응 정보,
  배경 교체·재정렬 및 알 수 없는 데이터 보존 가능성을 조사한다. 형식별 판정과 필요한 실제 샘플을
  문서로 남기고, 평탄화된 PDF만 가능한 경우 지원 불가로 구분한다.

## 모듈: 로컬 웹 실행기 (local-web-launcher) — 2026-09-26 걷음

**2026-09-26 사용자 결정으로 걷었다**(명세 `2026-09-25-03` 변경 이력). 데스크톱(이 PC)과 원격 웹(다른 기기) 두 갈래로 정리했다.
`riffle/local_web.py`·`launch_web.pyw`·`RiffleLocalWeb` 빌드·`Riffle 로컬 웹` 바로가기가 없다. 설치하면 예전 바로가기를 지운다.
아래는 당시 기록이다.

- [x] 기존 원격 PWA와 데스크톱 앱을 유지한 채 `Riffle 로컬 웹` 소스·설치 바로가기를 추가한다.
- [x] `127.0.0.1:8765` 전용 서버를 시작하고 Edge/Chrome 앱 모드로 열며, 정상 인스턴스만 재사용하고
  다른 포트 소유자는 진단 가능한 오류로 구분한다.
- [x] 앱 창을 닫을 때 소유 서버를 종료하고, 보조 실행기는 서버 소유권을 건드리지 않는 수명주기와
  단위 테스트를 추가한다.
- [x] PyInstaller 이중 실행 파일 빌드, 설치 정적 계약, 실제 Edge 루프백·재사용·종료를 검증한다.

## 모듈: Sleek 합치기 인계 (sleek-merge-handoff) — 2026-09-24 걷음

**2026-09-24 사용자 결정으로 통째로 걷었다**(명세 `2026-09-24-01` 작업 단위 1). Sleek 새 화면이 인계 화면을
부르지 않는다. 명령줄 `--open-plan`, 시작 계획, 원본 비교, 진도 범위 제안(족첵 그림 대조·Sleek 진도 문의),
고정 결과 경로·사이드카·결정 파일 기록, 창 스스로 닫기가 모두 없다. 아래는 당시 기록이다.

- [x] workspace 계약 판 1을 기준으로 `--open-plan` 입력과 시작 계획 검증을 구현한다.
- [x] 계획의 절대 PDF 경로를 새 세션 문서 ID에 매핑하고 선택 쪽·순서·제목·고정 출력 경로를
  데스크톱 첫 화면에 적용한다.
- [x] 지정한 결과 PDF를 먼저 저장한 뒤 실제 순서를 표현하는 `.merge.json` 사이드카를 원자적으로
  기록하며, 원본 덮어쓰기와 손실 표현이 필요한 순서는 저장 전에 거부한다.
- [x] Riffle 전체 회귀, Sleek 연동 계약, 실제 handoff → 저장 → 재현 왕복과 최종 패키지
  인자 실행을 검증한다. Sleek과 workspace는 읽기 전용으로 유지한다.

## 모듈: Goodnotes 6 필기 옮기기 (goodnotes-transfer)

조사 모듈이 요구한 실제 샘플이 확보되어 구현으로 넘어갔다. 판정 갱신은
`docs/research/2026-08-30-goodnotes-flexcil-support.md` 의 «Goodnotes 구현 결과» 를 본다.

- [x] `.goodnotes` 의 ZIP·protobuf 바이트 계층과 Apple 프레임 LZ4 해제를 새 의존성 없이 구현한다.
      Notewise와 겹치는 스키마 없는 protobuf 훑기는 `protobuf_wire` 로 합친다.
- [x] `index.events.pb` 의 용지·쪽 생성·쪽 연결 기록에서 쪽 순서, 배경 첨부와 쪽 번호, 캔버스
      크기를 읽고, 쪽 개체 = 내용 − 1 인접 규칙을 지킨다.
- [x] 획의 `tpl` 서명을 해석해 펜·볼펜·연필·형광펜·마커를 미리보기로 그린다. 모르는 객체는
      그리지 않고 건너뛴다(저장 결과에는 남는다).
- [x] 배경 첨부와 그것을 가리키는 사건 기록만 다시 쓰고 `notes/` 필기 저널은 바이트 그대로
      옮긴다. 저장 뒤 다시 읽어 쪽 수·순서·배경 참조를 검증한다.
- [x] 데스크톱·웹 UI의 형식 목록과 저장 확장자에 `.goodnotes` 를 넣고, 실제 파일로 업로드 →
      분석 → 미리보기 → 저장 왕복을 검사한다.
- [ ] **B2 · 저장 결과를 Goodnotes 앱에서 열어 필기 편집·쪽 재정렬이 되는지 확인한다.** [you] Only if you or a friend uses Goodnotes 6:
      (1) move a Goodnotes note onto a new PDF in Riffle and save; (2) open the saved `.goodnotes` file in the Goodnotes app;
      (3) erase one stroke, write one, and drag one page to another place; (4) say "됐다", or what went wrong. An agent has no
      iPad or Mac. Until this is closed the README calls Goodnotes an experiment.
- [x] **B3** 여러 쪽 문서와 PDF를 가져와 만든 문서, 스키마 24 파일의 실제 샘플로 같은 왕복을 확인한다.
  - Done 2026-12-25: Two real exports (pathology 48 pages, one imported PDF; pharmacology 125 pages, two imported PDFs; schema 35) moved with today's code, first and last page exchanged: all 1,053 and 2,145 strokes follow their page, originals untouched. The schema 24 sample is the same missing file as B7 and waits there.

## 모듈: PDF 비율과 실기 왕복 검증 (ratio-device-validation)

- [x] 대상 PDF의 크기·비율·회전을 유지하면서 SDOCX·Notewise·Goodnotes 필기 좌표를 변환한다.
- [x] 실제 내보내기 파일을 사용한 SDOCX·Notewise·Goodnotes 결과와 시각 대조 자료를 만든다.
- [-] **B4** `tmp/실기검증/` 결과를 실제 태블릿 앱에서 열고 펜·지우개 편집과 다시 내보내기를 확인한다.
  - Dropped 2026-12-25: Merged into B20 (Samsung Notes) and B2 (Goodnotes): the same check, and the files in tmp/ were made by the version of 2026-09-02, so a fresh result is the better proof.
- [x] 가로·세로 배율 불일치, 잔차 50mm 초과, 경계 이탈 추정 5mm 이상이면 모든 대응을 확인
  필요로 표시한다. 명시 확인 저장과 데스크톱·웹 우회 차단, 실물 자료·브라우저 왕복을 검증했다.

## 모듈: Android 앱 (android-app) — 2026-09-24 걷음

**2026-09-24 사용자 결정으로 걷었다**(명세 `2026-09-24-01` 작업 단위 2). 실기 검증이 한 번도 닫히지
않았고, 새 화면은 Windows 데스크톱과 웹만 짓는다. `android/`·PDF 호환 계층·빌드·자동 검증이 없다.
아래는 당시 기록이다.

- [x] Android 기본 `PdfRenderer`와 `pypdf`로 읽기·렌더링·쪽 복사·배율 변환을 구현한다.
- [x] PDF 조립의 원점 이동·CropBox·회전 처리를 교정하고 데스크톱 회전 배치도 수정한다.
  네 직각 회전의 결과를 원본 표시 픽셀과 비교하고 원본 회전·CropBox 보존을 검증한다.
- [x] 루트 Python/UI를 Gradle `build/generated`로 자동 동기화하고 중복 소스 디렉터리를 빌드에서 제외한다.
- [x] 깃 태그 기반 버전, Kotlin 단위 테스트, clean debug APK 빌드를 CI와 로컬에서 실행한다.
- [x] 태그 릴리스는 keystore secret을 요구하고 서명된 release APK만 Release에 첨부한다.
- [-] **B5** 실제 Android 기기에서 PDF 선택·미리보기·합치기·저장과 세 필기 형식 왕복을 확인한다.
  - Dropped 2026-12-25: The Android app was taken away on 2026-09-24 (spec 2026-09-24-01); there is nothing left to try on a device. The web in a tablet's browser is covered by B20.

## 모듈: Riffle 1.0 배포 (riffle-release)

2026-09-24 NotEditor → Riffle 이름 변경(사용자 결정). 배포 방침(사용자 결정): **옛 Render 서비스 `noteditor` 는
v1.2.0 으로 고정해 계속 돌리고, Riffle 은 1.0 부터 새 서비스로 배포한다.**

- [x] 코드·문서·설치 프로그램 이름 변경(새 AppId — 설치된 NotEditor 1.2.0 을 덮지 않는다), GitHub 저장소
  `kynbeen/riffle`, 폴더 `C:\dev\riffle`, 이 PC 의 바로가기·PATH.
- [x] 옛 서비스 고정용 가지 `noteditor-1.2`(= 태그 `v1.2.0`)를 GitHub 에 올렸다.
- [x] **사용자:** Render 대시보드에서 옛 서비스 `noteditor` 의 배포 가지를 `noteditor-1.2` 로 바꾼다(로그인 필요). — 2026-09-26 사용자 완료, 그날 `main` 푸시.
  **이것이 끝나기 전에는 main 을 올리지 않는다** — 옛 서비스가 main 을 따라 자동 배포하면 Riffle 코드가 올라간다.
- [x] Riffle 태그 체계 — 모든 제품 공통 원칙대로 `v1.0.0`. NotEditor 시절 태그를 `noteditor-v*` 로 옮기고
  버전 계산은 `git describe --match "v[0-9]*"`, `release.yml` 은 `v[0-9]*` 태그에만 반응(2026-09-27).
- [x] 새 Render 서비스 `useriffle`(<https://useriffle.onrender.com>, 작업공간 `riffle`) — 2026-09-28 Render CLI 로 만듦. `release` 가지를
  따라 릴리스 태그 때만 배포된다. `riffle.onrender.com` 은 다른 계정이 잡고 있어 받을 수 없었다. 2026-09-26 작업공간 `NotEditor` 에
  만들었던 `riffle-9rnx` 는 지운다.
- [x] Riffle 1.0.0 릴리스(태그 `v1.0.0`, 2026-09-27). 실사용 확인(「새 화면」 단위 7, 「검토 깊이」 단위 5,
  「Sleek 필기본 갱신」 단위 7·8)은 **건너뛰고** 냈다 — 사용자 결정. 그 항목들은 열린 채 남긴다.

## 모듈: 검토 깊이 (review-depth) — 명세 `2026-09-25-01`

- [x] 단위 1 잃지 않기와 정직함 — 저장 뒤 요약 고정·저장 막대 복귀·고정, 확인한 카드 접기, `←` 확인, 필기 옮기기 화면의 파일 놓기, "빼도 됩니다" 걷기
- [x] 단위 2 순서 바뀐 쪽 자동 짝짓기와 짝 후보 카드(애매할 때만) — 사용자 결정으로 자동이 기본
- [x] 단위 3 모든 쪽 격자와 걸러 보기
- [x] 단위 4 크게 보기와 고치기
- [x] 단위 4b 고친 것을 다시 돌려 볼 사례로 저장(지문·기계 짝·사람 짝, 파일 이름·그림 없음) — `tools/check_reorder.py --cases` 가 채점
- [-] **B6** 단위 5 사용자 실사용 확인
  - Dropped 2026-12-25: Merged into B20: the same try with a real lecture.

## 모듈: Sleek 필기본 갱신과 연결 보기 (sleek-update) — 명세 `2026-09-25-03`

- [x] 단위 1 필기본 알아보기 확장 + 묶음 짝짓기·반복 나누기·틈 짝짓기(병리 1주차 샘플 5개: 쪽 구조 = 새 판, 획 수 그대로, 카드 0)
- [x] 단위 2·3 공통 필기 층(형식별 세 동작 + 여백 자리 계획), 세 형식 분석·미리보기·저장을 한 길로
- [x] 단위 4 기본 화면 요약·연결 보기·모인 쪽 크게 보기
- [x] 단위 5 제목 표시줄 없는 데스크톱 창(최대화 = 작업 영역, 창 단추)
- [x] 단위 6 Sleek 스타일 아이콘
- [ ] **B7 · 단위 7 Goodnotes 5 — Give one `.goodnotes` file exported from Goodnotes 5 or an old iPad version (any note; put it** [you]
  in Downloads and say so). An agent then finds out whether Riffle can move it. Nothing to do if nobody you know uses it: such a file
  is refused with a message today, not damaged.
- [-] **B8** 단위 8 **사용자:** 태블릿에서 결과 열기(모인 쪽·여백으로 옮긴 칸 손필기가 편집되는지), 데스크톱 창 실사용
  - Dropped 2026-12-25: Merged into B20: the same try, its two extra looks are listed there.
- [ ] **B9 · 칸 손필기 여백 옮기기를 실제 파일로 확인 — 칸 글이 바뀐 자리에 손필기를 쓴 필기본 쌍이 아직 없다(합성 파일로만 확인).** [you]
  [you] When you have written by hand **on the note column** of a Sleek notebook and that notebook was made anew later: put the
  tablet's `.sdocx` file in Downloads and say so. An agent does the rest.

## 모듈: 버그 리포트와 사용 데이터 (reports) — 명세 `2026-09-25-02`

**착수 조건:** 새 Render 서비스(`useriffle`)가 열린 뒤(「Riffle 1.0 배포」) — 2026-09-27 충족. 받는 쪽이 그 서버다.

- [ ] **B10 · 단위 1 처리방침 초안·알림·동의 문구 — 사람이 문안 확인** [you]
- [ ] **B11 · 단위 2 서버 받는 곳(가리기·제한·비공개 저장소로, 토큰은 환경변수)** [auto]
  - After: B10
- [ ] **B12 · 단위 3 `문제 알리기` 시트·사용 데이터 알림과 끄기·설치형 쌓아 두기** [auto]
  - After: B10
- [ ] **B13 · 단위 4 첨부 파일(체크해야만)과 90일 지우기** [auto]
  - After: B10
- [ ] **B14 · 단위 5 받은 사례를 측정 도구가 읽기, devkit 루프 연결 한 번** [auto]
  - After: B10

## 모듈: 판정 스스로 고치기 (self-tuning) — 조건이 차면 명세를 쓴다

**시작 조건:** 검토 깊이 단위 4b 의 "사람이 고친 사례" 가 20건 이상 쌓였을 때(2026-09-25 부터 `%LOCALAPPDATA%\Riffle\cases` 에 쌓인다 —
사람이 고친 것이 있는 사례만 센다: `final` 이 `machine` 과 다르거나 뺀 쪽이 있는 것). 그 전에는 먹일 데이터가 없어 몇 건에 맞춘 규칙이 나온다.
2026-12-25: 3 saved transfers, 0 of them corrected by the person. The condition holds for B15 only; what needs no model (B16, B18) is
built: `tools/reorder_gate.py`.

- [ ] **B15 · 개선 스킬: 저장된 사례 + `tools/check_reorder.py` 섞기 측정을 LLM 에 주고 개선안을 브랜치로 받는다.** [auto]
  - After: B10
- [x] **B16** 통과 조건은 코드로 못박고 LLM 이 쓸 수 없는 자리에 둔다 — 모든 사례에서 조용히 틀림 0, 맞던 것이 틀리지 않음, 넘기는 쪽 감소.
  (LLM 이 판정과 채점을 함께 고칠 수 있으면 채점을 느슨하게 해 점수를 올릴 수 있다.)
  - Done 2026-12-25: tools/reorder_gate.py check: no silent mistake, nothing right lost, fewer pages for the person, over 11 real pairs of editions and the saved transfers in 1,237 orders. Conditions, scoring and answers come from origin/main and the changed code runs apart, seeing page prints only; a change that touches the gate itself gets no verdict. tests/test_reorder_gate.py: a careless change is refused, a better one passes.
- [x] **B17** 합치기는 사람이 한다 — 아침 리뷰(`/devkit:review`)처럼 예/아니오. 필기를 옮기는 판정이 조용히 바뀌면 원칙 7 이 위험하다.
  - Done 2026-12-25: The rule stands, and it is written where such changes are made (tools/reorder_gate.py): PASSED is a reason to ask the person, not a permission to merge. First use: B33.
- [x] **B18** 기준값(거리·차이)만 바꾸는 일은 LLM 대신 격자 탐색(모든 조합 돌려 보기)으로. LLM 은 새 규칙을 떠올리는 데 쓴다.
  - Done 2026-12-25: tools/reorder_gate.py grid: every combination of the threshold values, 3 minutes for 105, 1 minute for 81. The ordinary values (0.35, 0.08) are as good as they get: a lower margin for every pair puts a page on one of another document without a card. A lower margin only for pages that look the same passes and halves the questions: B33 asks the person.
- [x] **B19** 이 PC 에서 돈다(데이터가 여기 있다). 클라우드 예약 실행은 쓸 수 없다.
  - Done 2026-12-25: Holds: the gate reads the saved transfers and the measuring set of this PC (%LOCALAPPDATA%/Riffle), nothing is sent anywhere and nothing is scheduled.
- [x] **B33 · Decide: fewer questions about pages that look the same** [you] Say yes or no. Today Riffle asks "is this the same page?" also when the right page is there unchanged, because the next slide differs from it by one line. With the change it stops asking when a page looks practically the same (distance up to 0.02) and the next one is still clearly further (0.04 instead of 0.08). Five real transfers: the same pairs, 10 cards instead of 20. 1,237 shuffled orders of 14 documents: questions 2,120 -> 1,160, silent mistakes 0, nothing right lost. What it risks: a new edition that adds a near copy of a slide and also rewrites the slide itself could get the writing on the copy without a question; that did not occur in the measurement. What Sleek reads stays the same. Recommendation: yes. It is ready on the branch same-page-pairs; after a yes an agent merges it, and it reaches the app with the next release.
  - Source: session 2026-12-25, tools/reorder_gate.py grid same
  - Change: feature
  - Done 2026-12-26: The person said yes on 2026-12-26. Merged with the condition written so that the gate's own tests stay untouched: gate PASSED (questions 2,120 -> 1,160, silent mistakes 0), whole suite passes. Reaches the app with the next release.

## 모듈: 새 화면 (new-screen) — 명세 `2026-09-24-01`

- [x] 작업 단위 0~6: UX 철학·명세, Sleek 인계·Android 걷기, 새 화면(첫 화면·필기 옮기기·`다른 쪽`·합치기), 옛 화면 지우기.
- [ ] **B20 · 단위 7 — 사용자 실사용 확인.** [you] One try with a real lecture, about 10 minutes (takes in B4, B6, and B8):
  1. On the tablet, export a Samsung Notes note you have written in as a Samsung Notes file (`.sdocx`) and bring it to the PC.
  2. Open Riffle on the PC and drag that file and the new PDF (a new jokcheck, or the lecture's Sleek notebook) into the window
     with the mouse. Look at the cards, if there are any, and save.
  3. Open the saved file on the tablet. Scroll to the very last page. On one page erase a stroke and write a new one.
  4. If the old note was itself a Sleek notebook: look at one page where Riffle gathered the writing of several pages, and at one
     where it moved writing from the note column. Can that writing still be selected and erased?
  5. Say "됐다", or send a photo of what looks wrong. If the new edition has new highlighter, say so: that is not yet seen for real.
- [x] 카드에 오르지 않은 쪽이 틀렸을 때 고칠 길 — 명세 `2026-09-25-01` 단위 4(모든 쪽 격자에서 크게 보고 고치기)로 닫음.
- [x] **B21** 첫 화면에서 잘못 놓은 파일을 치울 수 없다(2026-09-25 재현). PDF를 잘못 놓은 뒤 맞는 두 파일을 놓으면 "새 PDF를
  하나만 놓아 주세요" 만 나오고 잘못 놓은 PDF가 계속 붙잡혀 있다. 파일 표시에 `×`, 오류 문구에 무엇이 걸려 있는지.
  - Done 2026-12-25: Every waiting file has a ×; files that do not fit together are all kept and the message says what is in the way. tests/test_screen_flow.py: taking a wrong PDF away starts the transfer (failed before).
- [x] **B22** 문서 합치기의 작은 것들(2026-09-25 평가): 범위 칸 오류 때 쓴 글이 사라짐 · 결과 줄의 "1번 문서" 번호가 위 목록에
  없음 · `‹ ›` 단추 24×20px(좁은 화면에서 누르기 어려움) · 문서 `빼기` 되돌리기 없음.
  - Done 2026-12-25: Wrong range text stays, the list shows the result line's document numbers, move buttons 44x28 (44x44 on narrow and touch screens), a removed document can be put back with its pages and order. tests/test_screen_flow.py, web/src/merging.test.ts (failed before).
- [x] **B23** 서버 오류 문구를 사람 말로(예: 「정렬 배율을 정할 수 없습니다」). 화면 문구 자동 검사가 서버 문구까지 보게 한다.
  - Done 2026-12-25: riffle/plain_words.py translates every failure and remark for desktop and web; the engine's messages are unchanged. tests/test_plain_words.py reads all messages of the package (failed before).
- [x] **B30 · Decide when to release the changes of 2026-12-25 (B21 to B25, B29, B31)** [you] They are on main only; the installed app and the web still run the released version. While trying them (B20), also move one lecture whose new edition has new highlighter: the highlighter step was measured only with painted highlighter.
  - Source: docs/handoffs/2026-12-25-01-Backlog-B21-to-B25-without-a-device.md
  - Change: none
  - Done 2026-12-25: The person approved the release on 2026-12-25; it goes out as 1.1.0

## 모듈: 손필기를 Sleek 필기 산출물로 옮기기 (sleek-notes-handwriting) — 2026-09-24 1차 구현

**2026-09-24 구현(`riffle/sleek_notes.py`).** 필기본 쪽은 "왼쪽 위에 끼운 원래 쪽(Form XObject)" + "그 오른쪽 끝에서
쪽 끝까지 쪽 높이 전체를 채운 칸 사각형"이 둘 다 있을 때만 알아보고, 짝짓기·정렬을 원래 쪽 상자 안으로 좁힌다. 늘어난 쪽도
끼운 쪽의 상자로 원래 높이를 안다(초기판처럼 아래를 비워 둔 쪽 포함). 똑같은 쪽이 이어지면 앞 사본끼리 짝짓고 애매함으로
치지 않는다. 원본(구필기본)의 칸 위 손필기는 옮기되 그 쪽 대응을 "확인 필요"로 돌리고 이유를 보인다(SDOCX 만).
실측(병리학 족첵 2개·구필기본 5개 → 현 필기본): 족첵 67쪽 중 25쪽만 짝짓던 것이 67/67, 정렬 오차 137mm → 4mm 이하.
~~남은 것: 새 판에서 형광펜이 새로 칠해진 쪽은 짝을 못 짓는다(1주차(3) 24·33쪽)~~ → 2026-09-25 바로잡음: 그 두 쪽은 **순서가 바뀐** 쪽이었다(거리 0.018·0.153). `riffle/reorder.py` 가 다시 짝짓는다(명세 `2026-09-25-01`).

**2026-09-16 Sleek 세션에서 사용자와 논의한 것을 기록만 해 둔다. 구현은 Riffle 작업을 할 때 판다.**
Sleek 쪽 기록: `sleek/docs/specs/2026-09-16-03-다음-작업-백로그.md` 「E-1 · 구상 추가」.

**배경.** 사용자는 족첵 PDF 위에 태블릿으로 손필기를 한다. 족첵이 갱신될 때마다 Riffle 로 옛 족첵의
손필기를 새 족첵으로 직접 옮겨 왔다. 한편 Sleek 은 같은 족첵으로 **필기 산출물**(`<강의> 필기.pdf`)을 만든다 —
족첵 쪽을 그대로 두고 오른쪽에 교수 말씀을 옮긴 필기 칸을 붙인 PDF 다. 족첵이 바뀌면 손필기 옮기기와 필기
산출물 다시 만들기를 따로 두 번 하게 된다.

**사용자 제안.** 필기 산출물은 족첵 쪽을 완벽히 품고 있으므로, 손필기를 **원본 족첵 → 필기 산출물**로 옮기면
한 번에 끝난다. Riffle 이 "쪽 오른쪽에 필기 칸이 붙어 있다"는 것을 알고 좌표를 보정하면 된다.

**Sleek 필기 산출물의 모양(2026-09-16 기준, `sleek/pipeline/notes_study/pages.py`).**
- 모든 족첵 쪽을 오른쪽으로 넓힌다. 원래 쪽은 **왼쪽 위 `(0, 0, 원래 폭, 원래 높이)` 에 배율 1**로 놓인다.
  회전이 있던 쪽은 회전을 내용에 녹여(`remove_rotation`) 놓는다.
- 칸 폭은 한글 40자 한 줄(12pt)로 쪽 모양과 무관하게 고정이다.
- 필기가 쪽 높이를 넘으면 1.5배까지는 그 쪽만 아래로 늘어난다. 원래 쪽은 여전히 위쪽 같은 자리다.
- **쪽 수는 원본 족첵과 다를 수 있다**(2026-09-17 변경). 필기가 1.5배를 넘으면 **같은 슬라이드를 다시 실은 쪽**이
  이어 붙고, 강의 첫머리의 어느 쪽에도 연결되지 않은 필기가 있으면 **맨 앞에 슬라이드 없는 쪽**이 하나 붙는다.
  원래 쪽의 순서는 유지된다. 손필기를 옮길 때는 같은 슬라이드가 두 번 이상 나올 수 있다는 것(어느 쪽에 옮길지 —
  첫 번째가 자연스럽다)과 맨 앞 쪽을 건너뛰어야 한다는 것을 알아야 한다. Sleek 이 결과 쪽마다 원래 쪽 번호를
  알려 주면(렌더 영수증의 `widened[].page`·`part`, 맨 앞 쪽은 `page: 0`) 추정할 필요가 없다.

**이미 Riffle 에 있는 부품(코드로 확인, 실행은 안 함).**
- SDOCX·Notewise·Goodnotes 6 의 획 읽기(`read_ink_strokes`·`read_notewise_strokes`·`read_goodnotes_strokes`),
  쪽 짝짓기(`page_match`), 쪽 크기·여백이 다른 대상으로의 좌표 변환(`CanvasTransform`).

- [x] **원래 쪽 자리를 어떻게 알까.** Sleek 메타데이터 없이 PDF 구조에서 정확히 읽는다(위 2026-09-24 구현).
      옛 필기본에는 메타데이터가 없으므로 이 방법이 어차피 필요하다.
- [x] **정렬 품질 경고.** 비교를 원래 쪽 상자로 좁혀 오경고가 없어졌다(실측 "확인 필요" 0건).
- [x] **결과물.** 필기 산출물을 배경으로 한 새 필기 앱 파일(기존 흐름 그대로). 캔버스 폭은 Samsung Notes 처럼 1848 고정.
- [x] **B24 · 형광펜이 새로 칠해진 쪽의 짝짓기.** 밝기 지문이 노란 칠에 흔들린다. 색을 빼고 비교하는 등 따로 판다.
  (2026-09-25: 이 항목의 근거였던 1주차(3) 24·33쪽은 순서 바뀜이었다 — 형광펜 때문에 짝을 못 지은 실제 예는 아직 없다.)
  - Done 2026-12-25: riffle/highlight.py, after the engine's own matching. tests/test_highlight.py (3 failed before); tools/check_highlight.py on six lecture PDFs with painted highlighter: silently wrong 0, right without a card 436 -> 632 of 660. No real example yet; real use is B20.
- [x] **B25** Notewise·Goodnotes 원본의 칸 위 손필기 경고(지금은 SDOCX 만).
  - Done 2026-12-25: The rule has covered all three formats since 25d54a3, only the proof was missing: tests/test_panel_ink_formats.py for Notewise and Goodnotes (fails with the rule switched off).
- [ ] **B26 · 필기 앱 파일이 PC 로 오는 길.** 태블릿에서 사람이 내보내는 것 말고 자동 경로가 확인되지 않았다(열린 문제).
  [you] Decide whether exporting a note on the tablet and sending it to the PC by hand is a bother. If not, this closes. If it is,
  say so, and an agent looks for a way that does it by itself. Recommendation: decide after the try in B20.
- [x] **B27** 사용자가 주로 쓰는 필기 앱 형식을 확인해 그 형식부터 한다.
  - Done 2026-12-25: Answered by the files on this PC: 53 notes from Samsung Notes, 4 from Notewise (one lecture), 4 from Goodnotes (two lectures). Samsung Notes first, and all three formats are built.
- [x] **B29 · Sleek notebooks made from portrait slides are not matched** [auto] A4 or Letter portrait slides with the note column: 0 of 4 pages paired (landscape 4 of 4). ink_box in riffle/alignment.py renders the clipped lecture part; when its width is not a whole number of pixels the last column shows the note column, the background is read wrongly, and the content box becomes the whole page. riffle/highlight.py clean_fingerprint has the same corner rule. The fix changes what match_pages gives Sleek, so check it against tests/test_sleek_engine_contract.py and one real notebook.
  - Source: session 2026-12-25, found by tests/test_panel_ink_formats.py
  - Change: fix
  - Done 2026-12-25: beside_the_column in riffle/alignment.py cuts the slide at whole pixels. tests/test_sleek_left.py: A4 and Letter upright slides pair 4 of 4 with the column on either side (0 of 4 before).
- [x] **B31 · Read Sleek notebooks with the note column on the left** [auto] Sleek moved the column on 2026-10-29. Riffle knew only the right side, so 25 of 27 real notebooks were read as plain PDFs.
  - Source: session 2026-12-25, found while checking B29 on real notebooks
  - Change: fix
  - Done 2026-12-25: riffle/sleek_notes.py reads both sides, page_ink.py keeps the place on the column when it changes sides, sleek_match.py pairs front pages behind a cover. tests/test_sleek_left.py (failed before). 27 of 27 real notebooks recognised (2 before), every slide paired with its page, the two with the column on the right unchanged; 240 fuzz runs without a lost or misplaced stroke.
- [x] **B32 · Correct one phrase of the charter** [you] AGENTS.md, Users: "a PDF with a note column on the right". The column stands on the left since 2026-10-29. Proposal: "a PDF with a note column beside each slide". A charter change is yours to decide.
  - Source: session 2026-12-25
  - Change: none
  - Done 2026-12-25: The person approved the wording, 2026-12-25

## 모듈: 남은 형식과 변경 통합 (remaining-formats)

- [ ] **B28 · Flexcil `.flex`와 편집 가능한 PDF 주석 샘플을 확보해 왕복 보존 가능성을 판정한다.** [you]
  [you] Only if you or a friend uses Flexcil: put one exported `.flex` file in Downloads and say so. There is none on this PC. An
  agent then finds out whether Riffle can move it.
- [x] 2026-09-07 사용자 결정으로 Goodnotes 목차 기능을 제거했다. 입력 UI·API·Android 브리지·
  생성 모듈·전용 테스트를 제거하고, 기존 목차 손실 방지용 저장 중단 검사를 유지한다.
