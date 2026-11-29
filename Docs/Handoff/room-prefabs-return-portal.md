# Claude Code 인계 — 방 프리팹과 상점 귀환 포탈

Unity의 **Tools → Rooms → Generate Missing Prefabs**를 실행한다. `Assets/Resources/RoomPrefabs` 아래에 전투 방과 시작 방을 합친 방 11개, 상점 1개가 생성된다. 이미 저장한 파일은 도구를 다시 실행해도 보존된다. `RoomManager`는 이름으로 프리팹을 찾으므로 `VerticalSlice` 씬의 Inspector에 연결할 항목은 없다.

## 전투 방 편집

- `A_CentralDivider`, `B_StaggeredPillars`, `C_BentChannel`은 19시 일반 방이다. `A_Empty`, `B_Pillars`, `C_CenterWall`은 이후 일반 방에서 사용한다. `StartRoom`은 스테이지 0의 시작 방이고 `Arena`는 기본 방이다.  `BranchingArena`, `DeferralArena`, `ReversalArena`는 각 보스 방이다.
- 프리팹 모드에서 `Authoring/Entrance`, `Exit`, `EnemySpawns`의 자식, `BossSpawn`, `ShopPassage` 마커를 끌어 배치한다. `ShopPassage`는 보스 직전 일반 방을 클리어하면 포탈의 바닥 피벗이 되는 위치다. 초안은 입구 근처 중단에 둔다. 화면에서 좌상단 HUD에 가리지 않는지 확인한다.
- `Authoring/Blocks`, `Water`, `Pools`, `Dry` 자식의 위치와 BoxCollider2D 크기로 범위를 편집한다. `Pillars` 자식은 기둥 중심이다. `Bounds`는 방 중앙에 둔다. 프리팹 루트의 스케일은 (1,1,1)로 유지하고 사각형 마커의 회전은 0도로 둔다.
- 런타임에는 `Authoring`이 비활성화되고 저장된 값으로 타일·충돌체·스폰을 구성한다. 추가 장식은 `Authoring` 바깥에 배치한다. 일반 방은 클리어 후에도 마른 길로 출구까지 접근할 수 있는지 확인한다. 보스 방 크기를 바꿀 때는 보스 이동 범위도 확인한다.

## 상점 프리팹 편집

| 씬/프리팹 | 오브젝트 | 컴포넌트/참조 | 시작 값 |
|---|---|---|---|
| SpaceShop | Background | SpriteRenderer, shop_cosmic_background | (0, 0), 48×27 |
| SpaceShop | Platform | SpriteRenderer, shop_cosmic_platform | (0, -3.8), 11×4 |
| SpaceShop | Merchant | SpriteRenderer, shop_cosmic_merchant | (-2.5, -2.7), 2×3 |
| SpaceShop | Authoring/PlayerStart | Transform | (0.5, -3.7) |
| SpaceShop | Authoring/ReturnPortal | Transform | (4.4, -4.3) |
| SpaceShop | Authoring/WalkBounds | BoxCollider2D | 중앙 (0, -3.7), 10.4×2.8 |

상점 중심은 런타임 월드 (128, 0)이다. 이미 가져온 `Art/FX/fx_return_portal`은 입장·귀환 위치에서 코드로 반복 재생된다. 새 포탈 컴포넌트를 프리팹에 붙일 필요는 없다. 새 게임 아트는 PixelLab으로 제작하며 이펙트 아트에는 Claude Code의 `pixelfx`도 사용할 수 있다.

## 확인

1. **Tools → Rooms → Validate Prefabs**로 누락된 마커·영역·상점 스프라이트 참조를 확인한다.
2. `VerticalSlice`에서 보스 직전 방을 클리어한 뒤 E로 상점에 들어간다. 상점 안에서 WASD로 이동해 귀환 포탈 앞에서 E를 눌러 복귀한다. 다시 들어가 기존 **나가기** 버튼으로도 복귀한다. 두 경우 모두 원래 통로 앞에 도착하며 구매 상태가 유지되어야 한다.
3. 입장 포탈과 귀환 포탈이 HUD·상점 구매 목록에 가려지지 않는지 확인한다. 방을 전환하거나 상점을 나갔을 때 기존 포탈 이펙트가 정리되는지도 확인한다.
4. 프리팹 저장 후 플레이를 다시 시작해 옮긴 위치가 반영되면, 조정한 프리팹 경로와 플레이 화면 확인 결과를 남긴다.
