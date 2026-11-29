# 2026-11-14 · 1회차 · 클래스와 static

## 오늘 한 것

1. 역행 시스템 전체 흐름을 한 번 훑음 (대상 등록 → FixedUpdate마다 기록 → 우클릭 → 2초 전으로 Restore → 0.3초 정지)
2. `interface`를 보다가 어려워서 멈춤 → 어디가 비었는지 진단 → 2~3층부터 다시
3. 클래스·객체·static 공부

## 개념 정리

### 클래스 vs 객체
- 클래스 = 설계도, 객체(인스턴스) = 설계도로 만든 실제 물건. 설계도 하나에 물건 여러 개.
- 예: `RewindSpawned` 설계도 하나, 보스가 쏜 투사체 5개 = 객체 5개.

### static
- 객체마다 따로 갖지 않고, 클래스에 딱 하나만 있어서 모두가 같이 쓰는 것. (비유: 학생 이름표 = 보통 변수, 교실 칠판 = static)
- 부르는 법: static은 클래스 이름으로 (`RewindSpawned.ClearAll()`), 보통 함수는 특정 물체로 (`lifetime.Despawn()`).
- 판단 기준: **이 값이 물체마다 달라야 하나? 그렇다면 static이면 안 된다.**

| 내 코드 | static? | 이유 |
|---|---|---|
| `RewindSpawned.all` | O | 투사체 전체 명단은 하나 |
| `RewindSpawned.spawnedAt` | X | 투사체마다 태어난 시각이 다름 |
| `RewindSystem.IsFrozen` | O | 정지 중인지는 누구나 물어봄 |
| `Rewindables.All` | O | 되돌릴 대상 명단은 하나 |
| `PlayerController.stunUntil` | X | 스턴은 사람마다 다름 |

- 단점: 메모리를 많이 먹는 게 **아니다**(하나뿐이라 오히려 적음). 진짜 단점은
  1. 누구나 바꿀 수 있어서 누가 바꿨는지 찾기 어렵다.
  2. 게임이 꺼질 때까지 안 사라진다 → 직접 치워야 한다 (`OnDestroy`에서 `all.Remove(this)`, 스테이지 바뀔 때 `ClearAll()`).

### static이 아닐 때 = 물체를 먼저 손에 쥐어야 한다
```csharp
RewindSystem rewind;                               // 기억할 칸
rewind = FindAnyObjectByType<RewindSystem>();      // 한 번 찾아서 기억 (매 프레임 찾으면 느림)
if (rewind && rewind.IsFrozen) return;             // 그 물체에 물어봄
```
- 내 코드의 실제 예: `RewindSystem`의 `PlayerController Player => player ? player : player = FindAnyObjectByType<PlayerController>();`

### 덤: 역행 정지
- 역행 직후 0.3초(`freezeTime`) 화면을 멈추는 연출. 순간이동만 하면 상황을 놓치니까, 멈춰서 "시간이 돌아갔다"를 보여 주고 다음 행동을 고를 틈을 줌. 히트스톱과 비슷한 목적.
- 멈춘 동안 입력 차단. 끝나는 시각은 `Time.unscaledTime`(멈춤과 상관없이 흐르는 실제 시계)으로 잰다.

## 내가 틀렸다 고친 점

- static = "공통된 특징인 애들로 묶는 것" → **클래스에 하나만 있어서 모두가 같이 쓰는 것**
- static 단점 = "메모리를 많이 먹는다" → **누구나 바꿀 수 있고, 직접 치우지 않으면 남는다**

## 맞힌 문제

- `stunUntil`에 static을 붙이면 2인 협동에서? → 두 플레이어가 같은 값 → 한 명이 스턴되면 둘 다 스턴.
- `IsFrozen`이 static이 아니면 적은? → `RewindSystem` 물체를 먼저 찾아서 봐야 함.

## 남은 것 (다음 시간)

- 1회차 나머지: `public`/`private`, 프로퍼티 `=>` (`PlayerController` 위쪽)
- 그다음 2회차: `struct Snapshot`, `List`, 튜플
- 못 푼 문제: `Health`의 `Restore`를 지우면 어떻게 될까? (interface 회차에서 다시)
