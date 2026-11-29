# Claude Code 인계 프롬프트 — 시간이 멈춘 상점

19시 보스 직전 일반 방에서 적을 전멸시키고 시간의 통로 앞에서 E를 누르면, 플레이어가 별과 성운이 보이는 별도의 상점 공간으로 이동한다. 화면 왼쪽에서 상인과 거래 장소를 보여 주고 오른쪽에는 기존 구매 UI가 뜬다. 새로 만드는 모든 아트 원본은 **PixelLab**으로 제작한다. 색, 투명 여백, 픽셀 가장자리는 제작 후 보정할 수 있다. 프로젝트의 `Docs/Art/ArtSpecification.md`를 따른다.

## 제작과 Unity 적용

별과 성운이 멀리 보이고, 발밑에는 작은 석조 거래대가 떠 있는 2D 탑다운 픽셀아트 공간을 만든다. 어두운 남보라색을 바탕으로 하고, 구매 UI가 차지하는 화면 오른쪽은 대비를 낮춘다. 상인의 외형과 거래대는 배경에서 잘 구분되도록 한다.

| 씬 | 런타임 오브젝트 | 컴포넌트 | 파일 및 위치 | 확인할 동작 |
|---|---|---|---|---|
| VerticalSlice | SpaceShop/Background | SpriteRenderer | `Assets/Resources/Art/shop_cosmic_background.png`, 중앙, 48×27 유닛, 16:9, 불투명 | 별과 성운이 화면을 채우며 UI 글자가 잘 읽힌다 |
| VerticalSlice | SpaceShop/Platform | SpriteRenderer | `Assets/Resources/Art/shop_cosmic_platform.png`, 상점 중심 기준 (-4, -2.4), 11×4 유닛, 투명 배경 | 플레이어 아래에 떠 있는 거래 장소로 보인다 |
| VerticalSlice | SpaceShop/Merchant | SpriteRenderer | `Assets/Resources/Art/shop_cosmic_merchant.png`, 상점 중심 기준 (-6.5, -1.3), 2×3 유닛, 투명 배경 | 플레이어 왼쪽에서 상품을 파는 상인으로 보인다 |

세 PNG의 Unity 임포트 설정은 **Sprite (2D and UI), Single, Point, PPU 32, Compression None**으로 맞춘다. 피벗은 Center. 디자인은 표의 화면 비율을 기준으로 만든다. RoomManager가 파일 이름으로 읽어 입장 시 오브젝트를 생성하므로 씬 오브젝트 추가나 Inspector 참조 연결은 필요하지 않다.

## 확인 결과

보스 직전 일반 방을 클리어하고 E로 입장한다. 상점 화면에서 플레이어와 상인, 거래대가 함께 보이고 기존 구매 UI를 사용할 수 있는지 확인한다. 유물을 구매한 뒤 나가서 통로 앞으로 돌아오는지, 같은 상점에 재입장할 때 해당 상품이 다시 생기지 않는지 확인한다. 적용한 파일 경로, 임포트 설정, 입장 화면 스크린샷을 결과로 남긴다.

## Codex 인계 — 귀환 포탈 배치 (2026-11-26, Claude Code)

아트: `Assets/Resources/Art/FX/fx_return_portal.png` + `.json` (64×64 × 12장, 12fps 반복, 피벗 = 아래 가운데 (32,62)). PixelFxImporter가 `fx_return_portal_0~11`로 잘라 둠. 재생: `FxPlayer.Spawn("fx_return_portal", 위치, false, 정렬순서)` (loop=true라 스스로 사라지지 않음, 방·상점 정리 때 `Stop()`). 크기 약 1.5×1.9 유닛, 플레이어보다 조금 큼.

| 씬 | 런타임 오브젝트 | 컴포넌트 | 필드·값·참조 | 확인할 동작 |
|---|---|---|---|---|
| VerticalSlice | ShopPassage(스테이지) | SpriteRenderer → FxPlayer 포탈 | 지금의 반투명 사각형 대신 포탈 재생. 지금 위치(입구 쪽 위 구석, 예: (-16.5, 9.5))는 좌상단 HUD(HP바·글자)에 가려짐 → 위치를 HUD 밖으로 옮기거나 충돌 상자를 포탈 크기에 맞춤 | 보스 직전 방 클리어 후 포탈이 보이고 E로 상점 입장 |
| VerticalSlice | SpaceShop/ReturnPortal(상점) | FxPlayer + 트리거 | 상점 중심 기준 약 (4.4, -4.3), 거래대 오른쪽 끝(11/26 발판 중앙 하단 이동 반영). 상점 안 이동 켜기(지금 `playerBody.simulated=false`), 포탈 앞 E → `flow.ExitShop()`. '나가기' 버튼 유지 | 걸어가 E로 나가면 통로 앞으로 복귀 |

미리보기 화면(임시 배치): `Docs/QA/Screenshots/return_portal_stage_preview.png`, `return_portal_shop_preview.png`.

## Codex 인계 — 상점·전투 방을 에디터에서 편집 가능하게 (2026-11-26, 사용자 결정)

문제: 상점(`RoomManager.EnterShop` 쪽 `AddShopVisual`)과 전투 방(`RoomLayouts.cs`의 좌표 배열 → `RoomManager.Build`)이 모두 런타임 코드로 만들어져, 플레이 모드가 아니면 편집할 오브젝트가 없고 플레이 중 옮긴 위치는 꺼지면 사라짐. 사용자가 위치를 직접 고칠 수 없음.

요청(사용자): 상점과 전투 방 모두 에디터에서 끌어서 배치·저장할 수 있는 구조로 변경. 코드는 Codex 담당, 프리팹 편집·참조 연결·아트 적용은 Claude Code가 이어받음.

새 기능 절차대로 질문 → 계획서 승인 후 구현. 정할 것(예): 프리팹 vs ScriptableObject 데이터, 방 하나 = 프리팹 하나인지, 기존 RoomLayouts 좌표를 어떻게 옮길지(자동 변환 도구 여부), 스폰·입구·출구·통로 위치 표시 방법(빈 오브젝트 마커 등), 테스트(빈 참조 검사에 새 프리팹 포함).

참고 사실:
- 현재 상점 배치(상점 중심 (128,0) 기준): 배경 (0,0) 48×27, 발판 (0,-3.8) 11×4, 상인 (-2.5,-2.7) 2×3, 플레이어 시작 (0.5,-3.7), 귀환 포탈 예정 (4.4,-4.3). 이 값으로 화면 확인 완료(`Docs/QA/Screenshots/shop_cosmic_bottom_guides.png`).
- 화면 제약: 구매 UI(IMGUI)가 오른쪽 약 27% 차지, 왼쪽 아래에 HUD 글자, 왼쪽 위 HP바. 스테이지 상점 통로는 지금 HUD에 가려짐.
- 상점 스프라이트는 Resources/Art(PPU 32, Point), 포탈은 Resources/Art/FX/fx_return_portal(FxPlayer).
