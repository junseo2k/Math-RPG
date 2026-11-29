# 학습 계획

학습 세션 전용 문서. 게임 작업 세션은 이 폴더를 읽지 않아도 된다.

## 원칙

- 학습 세션은 Vibe Wise 플러그인을 최대한 쓴다. 새 세션을 열고 `/learn`으로 시작한 뒤 이 파일을 읽고 이어간다.

- 파일을 처음부터 다 읽지 않는다. 기능 하나(지금은 역행)를 길잡이로, 그때 필요한 개념 하나만 본다.
- 계단 아래부터: 2층 → 3층 → 4층 → 5층 → 6층.
- 회차마다 4단계: 개념 → 내 코드에서 찾기 → 내 말로 설명(고쳐 받기) → 예측 문제.
- 세션이 끝날 때마다 `Docs/Learning/<날짜>_<회차>_<주제>.md`로 노트를 남기고, 아래 진행표를 갱신한다.

## 계단

| 층 | 내용 |
|---|---|
| 6 | 설계 패턴 (느슨한 연결, 이벤트) |
| 5 | 인터페이스·다형성·형변환 |
| 4 | Unity 생명주기와 시간 |
| 3 | 자료 묶기 (List, struct, 튜플) |
| 2 | 클래스와 객체, static, public/private |
| 1 | C# 기초 문법 |

2026-11-14 자가 진단: 2~3층 언저리.

## 진행표 (역행 기능)

| 회차 | 층 | 개념 | 볼 코드 | 상태 |
|---|---|---|---|---|
| 1 | 2층 | 클래스·객체·static, public/private, 프로퍼티 `=>` | `PlayerController` 위쪽, `RewindSpawned` | static 끝, public/private·프로퍼티 남음 |
| 2 | 3층 | `struct`, `List`, 튜플 | `Snapshot`, `Frame`, `frames` | |
| 3 | 4층 | Unity 생명주기 `Awake`·`Update`·`FixedUpdate`·`OnDestroy` | 등록·해제, 기록 | |
| 4 | 4층 | `Time.time`, "남은 시간"으로 저장하는 이유 | `Capture`/`Restore` | |
| 5 | 4층 | `SetActive` vs `Destroy`, 오브젝트 수명 | `RewindSpawned` | |
| 6 | 5층 | `interface`, 형변환 `(Snapshot)state` | `IRewindable` | 맛보기만 함(11/14), 어려웠음 |
| 7 | 종합 | 면접식 설명과 퀴즈 | 역행 전체 | |

역행 다음 후보: 3타 콤보 공격(이벤트), 보스 패턴(상태 전환).

## 노트 목록

- [2026-11-14 01 클래스·static](2026-11-14_01_class_static.md)
