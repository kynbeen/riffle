# UX 철학

**이 문서의 구속력: 판단이 갈리면 이쪽이다.**

기술적 제약이 이길 수 있습니다. 다만 이길 때는 **어느 원칙을 왜 못 지켰는지 한 줄로 적습니다**
(커밋 메시지·명세·코드 주석 중 그 결정이 남는 자리에). 조용히 어기지 않습니다.

가족 제품이 함께 따르는 **공통 원칙(U1~U10)** 은 아래 「공통 원칙」 절에 있습니다(다른 제품 문서와 같은 글을 복사해 둔 생성물입니다).
이 문서의 원칙 0과 원칙 아홉은 그 공통 원칙을 **Riffle 에서 어떻게 지키는가**를 적습니다.

공통 원칙의 「사용자가 닿는 모든 곳이 UX다」에는 **저장된 결과 파일**도 듭니다. 결과 파일도 표면입니다. 태블릿에서 열었을 때
끝 쪽이 잘려 보이면, 화면이 아무리 좋아도 사용자에게는 실패입니다(2026-09-24 실제로 있었던 일).

형제 프로젝트 Sleek 의 [`docs/UX-철학.md`](../../sleek-ops/docs/UX-철학.md) 와 같은 뿌리(Apple Human
Interface Guidelines)에서 나왔습니다. 두 앱을 오가는 사람이 같은 느낌을 받도록 원칙의 번호와 이름을
맞췄습니다. 다른 점은 원칙 0 하나입니다.

---

<!-- shared:ux-principles start — Generated from aleph-plait-workspace docs/principles/ux-principles.md. Do not edit this region by hand: edit the source, then run plait regions write -->
## Shared Principles — All Products in the Family

This section contains principles followed by multiple products made by the same person. Each principle gives its **meaning → evaluation question**, in that order, and the evaluation question takes a yes-or-no answer. 〔C036〕
The principles in each product's documents describe how that product follows these shared principles (its users, examples, and decisions already made).
These principles are based on the design principles in Apple's Human Interface Guidelines, expressed in each product's own words. They were first drawn from Apple's earlier principles (clarity, deference, user control, feedback, forgiveness, consistency, and metaphor). Apple reintroduced its design principles in June 2026 under eight names, which map to them as follows: purpose (U1, U5), agency (U1, U4, U7), responsibility (U4, U6, U9), familiarity (U2, U3, U6), flexibility (U10), and simplicity (U2, U5); craft and delight are met by each product's own design documents (its visual language, voice, and the moments it designs on purpose). 〔C015〕

### How to Use These Principles

- **Everything the user comes into contact with is UX.** These principles apply equally to screens, wording, error messages, execution flows, logs, CLI output, notifications, and the documents themselves. 〔C013〕
- **Record the reason when you break a principle.** Technical constraints can override a principle. When that happens, leave one line saying which principle you could not follow and why, wherever the decision is recorded (spec, commit, or code comment). Do not break a principle silently. 〔C010〕
- **The user's explicit decision overrides these principles.** When that happens, update the principle document — do not leave the principle broken. 〔C011〕
- **Documents describe how the product works today.** An outdated document is an incorrect document. Under “What the product already follows,” record only behavior you have actually confirmed, and keep it separate from future direction. 〔C014〕

### U1. Put the User's Outcome First (Deference and Purpose)

**Meaning:** The focus is the outcome the user will get and the user's own content (materials, tasks, and judgments). The program is the means of getting there. Remove displays of what the program did (internal steps, identifiers, scores, amount of activity, and decorations) or move them under “Details” if they do not help with the outcome. 〔C002〕

**Evaluation question:** Does the proposed addition help the user reach or verify their outcome, or does it show what the program did?

### U2. Show What's Happening at a Glance, in the User's Words (Clarity and Metaphor)

**Meaning:** The user can tell what is happening right where they are. Screens and wording use only terms the user already uses. Keep developer-coined names and internal identifiers in the code, and put them alongside plain language only when needed for diagnosis. When naming a new concept, first look for words the user already uses, and if you have to coin a term because there is none, check it with the user. Start documents and reports with the conclusion, and give technical terms a one-line explanation where they first appear. 〔C001 · C009 · C016〕

**Evaluation question:** Does the user have to look up this word to understand it? If so, you have already lost. If a name used only in code is visible to the user, that is a bug.

### U3. One Name and One Form for the Same Thing (Consistency)

**Meaning:** The same concept has the same name, placement, and behavior across screens, documents, commands, and devices. When two names coexist, neither can be trusted. Eliminate one of the names instead of picking whichever is convenient. 〔C008〕

**Evaluation question:** Does the same thing also go by another name or appear in another form?

### U4. Automate by Default and Hand Back What Only a Person Can Decide (User Control)

**Meaning:** The machine carries delegated tasks through to completion. Hand back only what a person alone can do or decide — permissions and physical actions (logging in or giving approval), unresolved choices that materially change the outcome, and irreversible actions — along with the checks required by the product. A person is aware of an irreversible action before it goes ahead. If a question is necessary, show how the outcomes of the choices differ, all at once. The machine does not make decisions behind the person's back — record what the machine decided and why. 〔C003 · C017〕

**Evaluation question:** Can this action be undone? If it can, proceed without asking. If it cannot, a person needs to know. Are you asking now because the outcome or permission is for the user alone to decide?

### U5. Good Defaults Eliminate Settings and Questions (Simplicity)

**Meaning:** Before asking the user to choose, see whether you can make the choice unnecessary. Toggles and questions usually show that a decision was passed on to the user. Put only as much information up front as the user needs, in the order they use it to decide, and reveal the rest as needed. 〔C004 · C026〕

**Evaluation question:** **Why** would the user want to change this setting? If the answer is “just in case,” do not create it. Does the user need this information for a decision or action right now?

### U6. No Silent Failures — Report Status Honestly (Feedback)

**Meaning:** Every action has a visible response. Say when something did not work, and if it succeeded in part, say how far it got. Do not present failure, delay, lack of confirmation, or stale values as success. Report progress, time remaining, and completion only when there is real evidence, and never make them up. Failure messages explain the cause and what to do. Send notifications only for meaningful changes or when they reduce uncertainty, and do not draw attention when the status stays the same. 〔C005 · C025 · C027〕

**Evaluation question:** If this path fails, how will the user find out? If there is no answer, the path is incomplete.

### U7. Make Mistakes Reversible (Forgiveness)

**Meaning:** It must be possible to undo a mistake, and if it cannot be undone, say so in advance. When the machine makes a decision on someone's behalf, there must be a record of the basis for the decision and a way to undo it — unattended operation requires that “you can recover even if it gets things wrong,” rather than that “it never calls a person.” The user's corrections actually take effect in the next result, and the user can see where they took effect. 〔C006 · C017 · C028〕

**Evaluation question:** Could this action wipe out hours of the user's work? If so, make a backup or checkpoint first. If this automated decision is wrong, is there a way to undo it?

### U8. Protect the User's Work and Source from Deletion (Preservation)

**Meaning:** The time a person has put in is worth more than what the machine generated. Treat the user's source as read-only. If something a person has edited conflicts with something the machine generated, the person's version wins. Delete only when the user knowingly activates the delete control. 〔C007〕

**Evaluation question:** Could this action overwrite or delete a person's work or the source?

### U9. Protect Private Records and Respect Permission Boundaries (Responsibility)

**Meaning:** Handle the user's records, secret values, and permissions only to the extent needed. If an action reaches files, conversations, permissions, or remote resources the user did not expect it to reach, explain the scope and impact. Keep secret values out of screens, logs, and documents. 〔C029〕

**Evaluation question:** Does this action reach records, permissions, or remote resources that the user did not expect it to reach?

### U10. Continue the Same Task from Any Entrance (Continuity)

**Meaning:** Even when the device, session, or window changes, the same task continues with the same features and wording. The only difference between entrances is the layout. Tasks in progress and their results persist even if the window closes or the connection drops, and any interruption is reported as such. 〔C021〕

**Evaluation question:** Is this action available at only one entrance? If the difference is in functionality rather than layout, it fails.

### When Principles Conflict

The higher tier wins. Each product's documents specify the order within a tier and where its own principles (accessibility, the family's visual language, and so on) fit between tiers — because what is irreversible and what costs the most differ by product. When you choose the winning principle, record the one that lost in a single line.

1. **The user's explicit decisions and constraints** (How to Use These Principles)
2. **What to protect** — irreversible actions and permission boundaries (U4 and U9), the user's work (U8), and honest status (U6). If simple wording would misrepresent the actual status, use accurate wording even if it is more complex, and add a brief explanation 〔C012〕
3. **Communication** — the user's words and clarity (U2), good defaults and simplicity (U5), and continuity (U10)
4. **Consistency** — one name > a convenient name (U3)

U1 (put the outcome first) and U7 (make mistakes reversible) underpin the other principles rather than competing with them. U1 does not, however, justify omitting feedback required by U6.
<!-- shared:ux-principles end -->

---

## 원칙 0 — 자동이 기본, 사람은 확인할 것만 본다 (사용자 결정 2026-09-24)

**아래 아홉 원칙보다 먼저다.**

Riffle 은 **사람이 쓰는 도구**입니다. Sleek 처럼 AI 가 조작하는 앱이 아닙니다. 그러나 사람이 쓴다고
해서 사람이 모든 것을 봐야 하는 것은 아닙니다. **파일만 고르면 끝까지 갑니다.** 기계가 자신 있게 맞춘 것은
기계가 처리하고, 사람에게는 **기계가 자신 없는 것만** 보여 줍니다.

| 일 | 누가 | 예 |
|---|---|---|
| 셀 수 있고 잴 수 있는 것 | **기계** | 쪽 짝짓기(새 판에서 순서가 바뀐 쪽 포함), 위치 맞춤, 새 판에 없는 옛 쪽을 제자리에 남기기, 필기 칸 빼고 비교하기 |
| 기계가 자신 없는 것 | **사람이 확인** | 똑같이 생긴 쪽이 떨어진 곳에 또 있음, 위치 맞춤 오차가 큼, 필기 칸 위에 쓴 손필기 |
| 되돌릴 수 없는 것 | **사람이 알고 넘어감** | 확인하지 않은 쪽을 그대로 저장하기 |

**"확인할 것"은 기계가 고른다.** 사람에게 95쪽을 다 보여 주고 이상한 걸 찾으라고 하지 않습니다.
확인할 쪽이 0이면 확인 단계 자체가 없습니다. 모든 쪽은 궁금할 때만 펼쳐 봅니다(원칙 2).

**그러나 원하면 모든 쪽을 보고 고칠 수 있다**(2026-09-25). 기계가 자신 있게 틀릴 수도 있습니다. 전체 검토는 거쳐야
하는 단계가 아니라 **한 번 눌러 들어가는 깊이**입니다 — 새로 생긴 쪽·뺀 쪽·자동으로 맞춘 쪽 어느 것이든 볼 수 있고,
고친 것은 사람 쪽이 이깁니다(원칙 7). 명세 `2026-09-25-01`.

**다른 프로그램이 부를 입구는 따로 남깁니다.** 화면이 유일한 입구가 되지 않게, 같은 일을 명령줄·API 로도
할 수 있게 둡니다. 다만 특정 프로그램 전용 화면 모드는 만들지 않습니다 — Sleek 인계 전용 화면을 걷는
이유입니다(명세 `2026-09-24-01`).

---

## 왜 Apple 원칙인가

Apple 의 Human Interface Guidelines 는 "예쁘게 만드는 법"이 아니라 **사람이 기계를 믿을 수 있게
만드는 법**을 정리한 것입니다. 무엇보다 **판단이 갈릴 때 어느 쪽으로 갈지**를 말해 줍니다.

**이미 그렇게 해 왔습니다.** 아래 원칙마다 붙은 "이미 지키고 있는 것"은 끼워 맞춘 것이 아니라 이 저장소에서
실제로 내린 결정입니다. 이 문서는 새 규칙을 들여오는 게 아니라 **이미 일관되게 움직이던 것에 이름을 붙이는
것**입니다.

---

## 원칙 아홉

각 원칙은 **공통 원칙 → Riffle 의 말 → 이미 지키고 있는 것 → Riffle 만의 판단 기준** 순입니다. 공통 원칙의 뜻과
판정 질문은 위 「공통 원칙」에 있고, 여기에는 되풀이하지 않습니다. 번호와 이름은 Sleek 과 맞춘 것이라 그대로 둡니다.

### 1. 명료함 (Clarity)

> 공통 U2 — 사용자의 말로, 지금 일어나는 일을 한눈에.

**Riffle 에서는:** 사용자는 의대생이지 엔지니어가 아닙니다. 화면에 PDF·필기 앱의 속 구조가 나오면 안 됩니다.

이미 지키고 있는 것
- 오류 문구를 한국어로, 무엇이 안 됐는지부터 말합니다 — `암호화된 대상 PDF는 지원하지 않습니다.`
- 버전을 모르면 지어내지 않고 `0.0.0+unknown` 이라고 씁니다

아직 못 지키는 것(새 화면이 고칠 것) — 분석 결과가 `본문 배율 0.971배 · 이동 0.05, 7.76mm`,
`Samsung 펜 캐시 12개`, `불확실 4쌍` 처럼 엔지니어의 말로 나옵니다.

**판단 기준:** 화면 문구에 코드에서만 쓰는 이름이나 사용자가 해석해야 하는 숫자가 나오면 그건 버그입니다.
숫자는 사용자의 할 일을 바꿀 때만 보여 줍니다.

### 2. 양보 (Deference)

> 공통 U1 — 사용자의 결과가 주인공이다.

**Riffle 에서는:** 주인공은 사용자의 **손필기와 강의록 쪽**입니다. 앱은 그 둘을 옮겨 주는 통로입니다.

이미 지키고 있는 것
- 확인할 때 옛 배경·새 배경 위에 **실제 손필기를 겹쳐** 보여 줍니다. 표나 수치가 아니라 쪽 그림으로 판단합니다
- 결과는 앱 안에 가두지 않고 원래 필기 앱이 여는 파일(`.sdocx`·`.notewise`·`.goodnotes`)로 내보냅니다

**판단 기준:** 화면에 무언가를 더할 때 — 이게 **사용자의 필기를 보는 데 쓰이는가**, 아니면 프로그램이 자기가
한 일을 자랑하는가.

### 3. 사용자 통제 (User Control)

> 공통 U4 — 자동이 기본, 사람에게는 사람만 정할 것을 돌려준다.

**Riffle 에서는:** 되돌릴 수 있는 일은 기계가 하고, 되돌릴 수 없는 일은 사람이 알고 넘어갑니다.

이미 지키고 있는 것
- **원본 파일은 읽기만 합니다.** 결과는 언제나 새 파일이고, 원본 경로로는 저장을 거절합니다
- 자동 짝짓기를 사람이 고치면(쪽 옮기기) 바뀐 대응은 **다시 확인**을 받습니다
- 확인하지 않은 대응이 남은 채 저장하려면 **저장 확인창에서 명시적으로 승인**해야 합니다
- 필기 칸 위의 손필기는 옮기되, 그 쪽을 "확인 필요"로 돌리고 이유를 보여 줍니다(2026-09-24)

### 4. 좋은 기본값이 설정을 없앤다

> 공통 U5 — 좋은 기본값이 설정과 질문을 없앤다.

이미 지키고 있는 것
- 새 PDF에 없는 옛 쪽은 필기가 없어도 **묻지 않고 제자리에 남깁니다**(합집합, 2026-09-25). 옛 판에만 있던 내용이 조용히
  사라지지 않습니다 — 족첵 첫 장의 기출 색인이 필기본에 없어 빠질 뻔했습니다. 원래 "묻지 않고 뺀다"였던 규칙을 바꿨습니다
- 쪽 크기·여백이 바뀌면 본문 위치로 **알아서 맞춥니다.** 맞춤 방식을 고르는 칸이 없습니다
- Sleek 필기본은 알아서 알아보고 오른쪽 필기 칸을 빼고 비교합니다. "필기본 모드" 스위치가 없습니다(2026-09-24)
- Goodnotes 목차 입력을 없앴습니다(2026-09-07). 쓰지 않는 칸은 칸 하나만큼의 짐입니다

**판단 기준:** 파일 종류로 알 수 있는 것은 묻지 않습니다(새 화면의 "파일을 놓으면 알아서"가 이 원칙입니다).

### 5. 피드백 — 조용한 실패는 없다

> 공통 U6 — 조용한 실패는 없다.

**Riffle 에서는:** **안 된 것은 안 됐다고 말합니다.** 부분적으로 됐으면 어디까지 됐는지 말합니다.

이미 지키고 있는 것
- 위치 맞춤이 불안하면(가로·세로 배율 불일치, 최대 오차 50mm 초과, 쪽 밖으로 5mm 이상) 모든 대응을
  확인 필요로 돌립니다 — 그럴듯하게 저장하지 않습니다
- Samsung Notes 결과는 저장한 뒤 다시 열어 **바꾼 것만 바뀌었는지** 확인하고서야 파일을 남깁니다.
  실패하면 파일을 남기지 않습니다
- 기존 목차를 잃을 Goodnotes 원본은 저장을 멈추고 이유를 말합니다

**판단 기준:** 이 경로가 실패하면 사용자는 **어떻게 알게 되는가?** 결과 파일을 필기 앱에서 열었을 때
드러나는 실패도 실패입니다 — 필기 앱이 쓰는 머리 정보까지 맞는지 확인합니다.

### 6. 용서 (Forgiveness)

> 공통 U7 — 실수는 되돌릴 수 있게.

이미 지키고 있는 것
- 원본을 건드리지 않으므로 결과가 마음에 안 들면 **다시 하면 됩니다.** 잃는 것이 없습니다
- 쪽 옮기기를 누르면 무엇이 바뀌는지 먼저 보여 주고 `취소`·`계속 변경` 을 고르게 합니다
- 결과에서 뺀 쪽은 `다시 포함` 으로 되돌립니다

**판단 기준:** 이 동작이 사용자의 필기를 잃게 할 수 있는가? 그렇다면 먼저 말합니다.

### 7. 사용자의 작업을 지운다 — 절대 안 됨

> 공통 U8 — 사용자가 들인 작업과 원본은 지우지 않는다.

**Riffle 에서는:** 손필기는 사용자가 수업 시간에 들인 시간 그 자체입니다. **한 획도 조용히 버리지 않습니다.**

이미 지키고 있는 것
- 새 PDF에 없는 옛 쪽은 **옛 배경째 결과에 남깁니다** — 필기가 있든 없든(2026-09-25부터 합집합)
- Samsung Notes 의 별도 노트 쪽(PDF 가 아닌 쪽)도 원래 순서대로 보존합니다
- 필기·형광펜 객체는 다시 쓰지 않고 바이트째 옮기고, 좌표만 바꿉니다
- 사람이 고친 쪽 대응은 자동 경로가 덮지 않습니다 — 사람이 고른 것이 이깁니다

### 8. 일관성 (Consistency)

> 공통 U3 — 같은 것은 하나의 이름, 하나의 모양.

이미 지키고 있는 것
- Samsung Notes·Notewise·Goodnotes 세 형식이 **같은 확인 규칙과 같은 쪽 대응 계획**을 씁니다
- 데스크톱과 웹이 같은 엔진, 같은 화면을 씁니다

아직 못 지키는 것 — 같은 것을 `기존 PDF`·`구판`·`원본`·`옛` 으로 섞어 부릅니다. 새 화면에서 하나로 정합니다.

### 9. 은유 (Metaphors) — 사용자의 말을 쓴다

> 공통 U2 — 사용자의 말로.

이미 지키고 있는 것
- `필기 옮기기`·`문서 합치기`·`족첵`·`필기본` — 사용자가 원래 쓰던 말입니다
- `bind id`·`CropBox`·`fingerprint` 같은 말은 코드 안에만 있습니다

---

## 판단이 갈릴 때 — 우선순위

원칙끼리 부딪히면 위쪽이 이깁니다. **원칙 0(자동이 기본)은 이 목록보다 앞섭니다** — 다만 0 과 1 이
부딪히는 자리(되돌릴 수 없는 일)에서는 1 이 이깁니다.

1. **사람의 작업 보존** — 손필기 한 획 > 깔끔한 결과 (7)
2. **안전** — 되돌릴 수 없는 일은 사람이 안다 (3). 되돌릴 수 있는 일은 사람을 부르지 않는다 (0)
3. **정직함** — 정직한 상태 표시 > 보기 좋은 상태 표시 (5)
4. **좋은 기본값** — 기본값 하나 > 토글 하나 (4)
5. **명료함** — 사용자의 말 > 정확한 내부 용어 (1, 9)
6. **일관성** — 하나의 이름 > 편한 이름 (8)

Sleek 은 안전이 첫째입니다. Riffle 은 **작업 보존이 첫째**입니다 — 이 앱이 다루는 것이 사람이 손으로
쓴 것뿐이기 때문입니다.

**예시:** "새 PDF에 없는 옛 쪽은 빼는 게 깔끔한데, 거기 필기가 있다" — 4번과 1번의 충돌입니다. 1번이
이깁니다. 필기가 있는 쪽은 옛 배경째 남깁니다. (2026-09-25부터는 필기가 없는 쪽도 남깁니다 — 사용자 결정, 합집합.
옛 판에만 있던 내용도 사람이 들인 것의 일부로 봅니다. 빼고 싶은 쪽은 사람이 뺍니다.)

---

## 적용 체크리스트

새 기능·화면·문구를 만들 때 훑습니다. 전부 "예"가 아니어도 되지만, **"아니오"에는 이유가 있어야 합니다.**

**화면**
- [ ] 내부 용어나 해석해야 하는 숫자가 화면에 나오지 않는가 (1)
- [ ] 지금 무슨 일이 일어나는지 이 화면만 보고 알 수 있는가 (1)
- [ ] 사람에게 보여 주는 것이 기계가 자신 없는 것뿐인가 (0)
- [ ] 이걸 더하는 이유가 사용자의 필기를 보는 데 쓰이기 때문인가 (2)

**흐름**
- [ ] 되돌릴 수 없는 동작을 사람이 알고 지나가는가 (3)
- [ ] 이 설정 대신 좋은 기본값을 고를 수 있는가 (4)
- [ ] 실패하면 — 결과 파일을 필기 앱에서 열었을 때까지 포함해 — 사용자가 어떻게 알게 되는가 (5)
- [ ] 손필기가 한 획이라도 사라질 수 있는 경로가 없는가 (7)

**문구**
- [ ] 사용자가 이미 쓰는 말인가 (9)
- [ ] 같은 것을 다른 이름으로도 부르고 있지 않은가 (8)
- [ ] 안 된 것을 안 됐다고 말하는가 (5)

**문서** — 이 문서들도 UX 입니다
- [ ] 결론이 먼저 오는가
- [ ] 전문 용어를 처음 쓰는 자리에 한 줄 설명이 붙는가
- [ ] 지금 동작과 문서가 같은 말을 하는가 (낡은 문서는 **틀린 문서**입니다)

---

## 이 철학이 이미 내린 결정들

나중에 "왜 이렇게 했지?" 하고 되돌리고 싶어질 것들입니다. 원칙 번호를 달아 둡니다.

| 결정 | 원칙 |
|---|---|
| 원본은 읽기만 하고 결과는 새 파일로 쓴다 | 3, 6 |
| ~~필기가 없는 옛 쪽은 묻지 않고 뺀다~~ → 새 판에 없는 옛 쪽은 필기가 없어도 제자리에 남긴다 — 합집합 (사용자 결정 2026-09-25) | 4, 7 |
| 새 PDF에 없는 옛 쪽의 필기는 옛 배경째 남긴다 | 7 |
| 위치 맞춤이 불안하면 모든 대응을 확인 필요로 돌린다 | 5 |
| 확인하지 않은 대응을 저장하려면 명시적으로 승인한다 | 3 |
| Goodnotes 목차 입력을 없앴다 (2026-09-07) | 4 |
| 목차를 잃을 Goodnotes 원본은 저장을 멈춘다 | 7 |
| Sleek 필기본은 알아서 알아보고 필기 칸을 빼고 비교한다 — 스위치 없음 (2026-09-24) | 4 |
| 필기 칸 위 손필기는 옮기되 확인 필요로 돌린다 (2026-09-24) | 3, 7 |
| 결과 파일의 머리 정보(노트 높이·만든 시각)를 필기 앱이 저장한 것과 같게 맞춘다 (2026-09-24) | 5 |
| 자동이 기본이고 사람은 확인할 것만 본다 (사용자 결정 2026-09-24) | 0 |
| 그러나 원하면 모든 쪽을 보고 고칠 수 있다 — 전체 검토는 단계가 아니라 깊이 (사용자 요청 2026-09-25) | 0, 7 |
| 확인 카드는 빼기를 권하지 않는다 — 빼면 손필기가 결과에서 빠진다 (2026-09-25) | 7 |
| 저장한 뒤의 요약은 저장한 그대로를 말하고, 저장 뒤 바꾸면 저장 막대가 돌아온다 (2026-09-25) | 5 |
| 새 판에서 순서가 바뀐 쪽은 보통 짝만큼 자신 있으면 자동으로 짝짓고 알리기만 한다. 애매하면 나란히 보여 묻는다 (사용자 결정 2026-09-25) | 0, 2 |
| 저장할 때 이 PC 에 다시 돌려 볼 사례를 남긴다 — 지문과 짝만, 파일 이름·그림은 남기지 않는다. 배포된 웹은 남기지 않는다 (2026-09-25) | 3 |
| Sleek 인계 전용 화면을 걷는다 (사용자 결정 2026-09-24) | 0, 8 |
| 필기본 → 필기본은 새 판이 정답이다 — 결과 쪽 구조는 새 필기본 그대로, 새 판에 없는 빈 옛 쪽은 뺀다(되돌릴 수 있게 `뺀 쪽` 으로 보임). 손필기가 있는 옛 쪽만 옛 쪽째 남기고 묻는다 (사용자 결정 2026-09-25, 명세 `2026-09-25-03`) | 0, 7 |
| 반복 수가 바뀌면 옛 반복 쪽의 손필기를 필기 흐름의 상대 위치로 새 쪽에 나눠 얹는다 — 여럿이 한 새 쪽에 모일 수 있다 (사용자 결정 2026-09-25) | 0, 7 |
| 필기 칸의 손필기는 새 쪽의 여백으로 옮긴다. 밑의 글이 같으면 제자리, 자리가 모자라면 줄이고, 그래도 겹치면 그때만 묻는다 (사용자 결정 2026-09-25) | 0, 3, 7 |
| 떨어진 곳에 똑같은 쪽이 있어도 앞뒤 이웃이 이어져 짝지어지면 묻지 않는다 — 순서가 답을 정했다 (새 파일이 필기본일 때, 2026-09-25) | 0 |
| 비 Sleek → 필기본은 합집합을 유지한다 — 합집합을 정한 사례(기출 색인)가 바로 이 방향이다 (2026-09-25) | 7 |
| 기본 화면은 믿고 맡기는 요약, 불신이 생기면 `연결 보기` 에서 옛 파일·새 파일·그 사이 선을 한눈에 (사용자 요청 2026-09-25) | 0, 2 |
| 미리보기와 저장은 같은 코드로 필기를 옮긴다 — 화면에 보인 자리와 파일 속 자리가 어긋날 수 없다 (2026-09-25) | 5 |
| 세 필기 형식은 판정·배치를 한 곳(공통 층)에서 하고 형식마다 다른 것은 바이트 다루기 세 동작뿐 (사용자 요청 2026-09-25) | 8 |
| 로컬 웹 판을 걷는다 — 이 PC 는 데스크톱, 다른 기기는 원격 웹 두 갈래. 같은 일을 하는 입구가 셋이면 무엇을 써야 할지부터 고르게 된다 (사용자 결정 2026-09-26) | 4, 8 |
| 데스크톱 창은 제목 표시줄 없이 작업 영역을 채운다 — 작업 표시줄은 가리지 않는다(탐색기에서 파일을 끌어와야 한다) (사용자 요청 2026-09-25) | 2, 4 |
| 새 화면은 Windows 데스크톱과 웹만 짓고 Android 는 걷는다 (사용자 결정 2026-09-24) | 8 |

---

## 어겨도 되는 경우

원칙보다 사실이 먼저입니다. 다음은 정당한 예외입니다 — **다만 이유를 적습니다.**

- **기술적으로 불가능할 때.** 예: 태블릿 필기 앱의 파일을 PC 로 가져오는 자동 경로가 없습니다. 사람이
  태블릿에서 내보내야 합니다. 원칙 0 을 못 지키지만 방법이 없습니다.
- **정직함이 명료함을 이길 때.** 복잡한 상태를 단순하게 보여 주려다 **거짓말이 되면** 복잡한 쪽을 보여 줍니다.
- 그 밖의 예외(사용자의 명시적 결정이 이 문서를 이긴다 등)는 「공통 원칙」의 「이 원칙을 쓰는 법」을 따릅니다.

---

## 출처

Apple Human Interface Guidelines 의 오래 유지돼 온 설계 원칙 — 미적 일관성, 일관성, 직접 조작, 피드백, 은유,
사용자 통제 — 와 명료함·양보·깊이를 이 프로젝트의 말로 옮긴 것입니다. 원문 그대로가 아니라 **이 프로그램과
이 사용자에 맞게 번역한 것**이며, 위의 "이미 지키고 있는 것"은 전부 이 저장소의 실제 결정입니다.
