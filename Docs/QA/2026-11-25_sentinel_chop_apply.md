# 2026-11-25 돌 파수꾼 내려치기 게임 적용

- 바꾼 파일: Assets/Resources/Art/enemy_sentinel_windup_{e,w,s,n}.png (5장, 새 f0·f1·f3·f5·f6), enemy_sentinel_slash_{e,w,s,n}.png (6장, 새 f7~f12). 셀 56px.
- 원본: ArtSource/PixelLab/Enemy_StoneSentinelSwordsman/chop_v3_12f_1125/03_right_foot_front/
- 이전 시트: ArtSource/PixelLab/Enemy_StoneSentinelSwordsman/game_before_chop_1125/
- 56px 프레임은 48px idle에 사방 4px 여백을 더한 배치라 중심 피벗 그대로 맞음(발 y·중심 x 차이 = 정확히 4px).
- 코드 변경 없음. windup 0.5초 × 10fps = 5장, slash 6장 0.6초.
- 가져오기: Point 필터, 압축 없음 확인.
- EditMode 테스트: 28/28 통과 (Unity MCP, job ae80d275). 첫 두 번은 ComboTests.DirectionChangeWaitsUntilOneShotEnds가 자산 강제 새로고침 뒤 남은 플레이어 스프라이트 캐시로 실패 → 스크립트 재컴파일(도메인 재로드) 후 통과.
- 화면: 2026-11-25_sentinel_chop_ingame.png (위: idle, 가운데: windup 마지막 장, 아래: slash 첫 장, 열: N·E·S·W). 크기 일치, 잘림 없음. 실제 플레이 중 공격 재생은 미확인.
