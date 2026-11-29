# QA 2026-11-29 19시 시종 자루 찍기 게임 반영

- 그림: `Assets/Resources/Art/boss_branching_tap_s.png` (64×64×15, 12fps). 11/24 승인본에서 정지 그림 그대로인 픽셀만 지금 게임 정지(`boss_branching_idle_s` f1)로 바꿈 → 첫·끝 장 = 게임 정지와 같음. 작업본 `ArtSource/PixelLab/Boss_Servant19/14_shared_butt_tap_s/09_game_idle_match/`
- 효과: `Assets/Resources/Art/FX/fx_servant19_impact_{dry,wet}.png/.json` (64×64×5, 12fps 1회, 피벗 중심(32,32) = 캐릭터와 같음)
- 코드 `BranchingBoss.cs`: 자루 찍기(StaffStrike) 예고 중 접촉 장(인덱스 7)이 예고 끝에 오게 `tap` 1회 재생, 판정 순간에 발밑 지형 따라 dry/wet 효과 생성. 남쪽 그림만 있어 다른 방향은 그 방향 정지 그림으로 대신함
- 테스트: Unity MCP EditMode 35/36 통과. 실패 1개 `DialogueBookTests.ShippedFileHasChapterOneScenes` = `dialogue.json` 37행 끝 쉼표(작성 중인 빈 보스 대사), 이번 변경과 무관. `verify.ps1`은 에디터가 열려 있어 종료 코드 3
- 화면(플레이, 일시정지 후 1/12초씩 진행): 접촉 장(tap f8)과 효과 생성(fx=1)이 같은 프레임, 효과가 자루 끝·발밑에 표시
  - `Screens/servant19_tap_ingame_x2.gif`, 보조선 `Screens/servant19_tap_ingame_keys_guides.png`, 프레임 `Screens/tap_seq2/`
- 1차 촬영에서 효과가 2배 크기·발 아래로 1.4유닛 밀려 보임 → 원인: FX(PPU 32)에 캐릭터 배율 2를 곱함 → 배율 곱하기 삭제 후 재촬영
- 미확인: 실제 키 입력 플레이 중 체감, 역행으로 예고 중간에 되돌렸을 때 그림 시작 위치(처음부터 다시 재생됨), 분신의 자루 찍기 화면

## 자루 찍기 지형을 실제 타일로 (같은 날)
- 문제: 찍은 자리가 반투명 색 사각형으로만 보이고 바닥 그림은 그대로였음(판정·이동 속도는 이미 패치를 따름)
- 수정: `RoomDecor.Fill`(방 물길·마른 바닥 타일 깔기)을 공용으로 빼고, `BranchingBoss.DrawPatches`가 패치가 생기거나 사라질 때(역행 포함) `tile_water_ch1`/`tile_dry_ch1`을 깖. 색 사각형 삭제. 예고(빨간 범위)는 그대로
- 확인: EditMode 35/36(실패는 dialogue.json 그대로), 콘솔 오류 0. 플레이 화면 `Screens/servant19_tap_terrain_tiles.png` — 마른 바닥(4×4)을 찍자 방 물길과 같은 물 타일 30장, 그 자리 지형 값 = 물(1)
- 미확인: 물 위를 찍어 마른 바닥으로 바뀌는 화면, 패치가 사라질 때(지속 시간 끝) 화면

## 칸마다 뒤집기 (같은 날, 사용자 요청)
- 규칙: 찍은 범위 안에서 칸마다 물 → 마른 바닥, 마른 바닥·맨바닥 → 물. 같은 자리를 다시 찍으면 또 뒤집힘. 예전엔 범위 가운데 지형 하나로 범위 전체를 한 종류로 칠했음
- 코드: `BranchingBoss.TerrainBelow`(이전 패치까지 적용한 지형을 뒤집음), `DrawPatches`가 칸마다 물/마른 타일을 나눠 깖, `Patch.dry` 삭제. 타격 효과는 발밑 지형(물이면 wet)
- 테스트: `BranchingBossTests.TerrainOverlapAndRewindPreserveEarlierPatches`를 새 규칙으로 고침(물→마른, 마른→물, 맨바닥→물, 다시 찍으면 마른, 역행 복원). EditMode 35/36(실패는 dialogue.json 그대로)
- 화면: `Screens/servant19_tap_terrain_flip.png` — 왼쪽 물 위 → 마른 바닥, 오른쪽 마른 바닥 → 물, 물 경계에 걸친 범위는 물 쪽만 마른 바닥·바닥 쪽은 물. 콘솔 오류 0

## 일반 바닥 무작위·마른 바닥 테두리 (같은 날, 사용자 요청)
- 일반 바닥: 찍을 때 보스 역행용 난수로 한 번 뽑아(`Patch.plainToDry`) 범위 안 일반 바닥 전체를 같은 지형(물 또는 마른 바닥)으로. 물·마른 바닥은 그대로 뒤집기. 테스트에 마른 쪽 경우 추가
- 마른 바닥 테두리: `tile_dry_ch1` 경계 그림 14칸에 일반 바닥 그림이 구워져 있어 물 위에 깔면 바닥 테두리가 보였음 → 바닥과 같은 픽셀(6173px)과 떨어진 바닥색 점(323px)을 투명으로, 자갈 바로 옆 가장 어두운 외곽선만 남김. 방 바닥(-10)이 방 전체에 깔려 있어 일반 바닥 위에서는 거의 같음(323px만 다름). 원본 `ArtSource/Tiles_Ch1/dry_edge_transparent_1129/tile_dry_ch1_before.png`, 비교 `compare_x4.png`
- 확인: EditMode 35/36(실패는 dialogue.json 그대로), 콘솔 오류 0, 화면 `Screens/servant19_tap_terrain_flip.png`(물 위 마른 바닥에 바닥 테두리 없음, 일반 바닥이 마른 바닥으로 뽑힌 범위 포함)
- 남은 점: 물 타일(`tile_water_ch1`)도 경계에 돌 테두리가 있어 마른 바닥 위 물 패치에 테두리가 보임 — 수로 테두리로 볼지 결정 필요

## 물 타일 테두리 (같은 날, 사용자 요청)
- `tile_water_ch1` 경계 14칸의 돌 테두리(바닥 그림·바닥색·검은 테두리선)를 투명으로, 물 몸체에서 떨어진 외곽선 점도 제거. 마른 바닥도 같은 규칙으로 떨어진 점 265px 추가 제거. 원본 `ArtSource/Tiles_Ch1/water_edge_transparent_1129/tile_water_ch1_before.png`
- 영향: 방의 원래 물길도 돌 테두리·검은 선이 없어져 바닥과 곧바로 맞닿음(가라앉은 느낌 줄어듦)
- 확인: EditMode 35/36(실패는 dialogue.json), 콘솔 오류 0, 화면 `Screens/servant19_tap_terrain_flip.png`(마른 바닥 위 물 패치에 테두리 없음)

## 바뀐 지형 계속 유지 (같은 날, 사용자 요청)
- 예전: 패치가 `patchDuration`(13초) 뒤 사라져 원래 지형으로 돌아감 → 시간 감소 코드 삭제, 보스전 동안 유지(역행으로만 되돌아감). `CombatBalance.patchDuration`은 미사용 표시(툴팁)만 하고 값은 둠
- 확인: EditMode 32/32, 콘솔 오류 0. 플레이에서 실제 자루 찍기 1회 후 게임 시간 18초 진행 → 패치 1개·타일 36장 그대로(`Screens/servant19_tap_terrain_persist_18s.png`, 일반 바닥이 마른 바닥으로 뽑힌 경우)
- 알려진 한계: 찍을 때마다 패치가 쌓임. 지형 조회가 패치 수에 비례 — 수십 개 넘게 쌓여 느려지면 칸 격자로 합치기
