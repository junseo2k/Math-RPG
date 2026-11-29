# QA 2026-11-26 대사 JSON 연결

- 테스트: Unity MCP EditMode 36/36 통과 (verify.ps1은 에디터가 열려 있어 종료 코드 3, MCP로 대신 실행). 결과 Passed = 종료 코드 0에 해당
- 새 테스트: `Assets/Tests/Editor/DialogueBookTests.cs` 4개 (장면 고르기, 같은 id 무작위, 없는 장면·빈 파일 null, 실제 파일에 1장 19시 장면 7종 존재)

## 플레이 확인

| 장면 | 결과 | 스크린샷 |
|---|---|---|
| 첫 시작 `start_first` | "밤이라." 주인공 위 말풍선 | `shots/dialogue_start_first.png` |
| 보스 재회 `boss1_repeat` | "또 왔군." 시종 위 말풍선, 18:59 | `shots/dialogue_boss1_repeat.png` |
| 보스 처치 `boss1_defeat` | 보스 제거 후에도 마지막 위치에 말풍선, 19:00 | `shots/dialogue_boss1_defeat.png` |
| 처치 대사 뒤 | 보상 선택(RewardSelect)으로 이어짐 | — |
| 19시 시종에게 사망 후 부활 | `rebirth_boss1` 묶음 선택됨 | — |

- 말풍선 글 넘침·겹침 없음 (10자 줄 기준). 화면 확인은 눈으로만 했고, 보조선은 겹쳐 보지 않았음
- 미확인: 일반 방 `stage2_enter` 화면, 실제 전투로 보스를 쓰러뜨린 경우(디버그로 ClearStage 호출 + 보스 제거로 대신함)

## 말풍선 그림 교체 (같은 날)

- 그림: `ArtSource/UI/ui_speech_bubble.aseprite`(16×16, 9-slice 테두리 3px), `ui_speech_bubble_tail.aseprite`(7×5) → `Assets/Resources/Art/UI/*.png`
- 색: 바깥선 #000000, 테두리 달 은색 #c4cdd8, 바탕 #17142a, 안쪽 그림자 #2b2840. 화면 3배(테두리 9유닛)
- 테스트: Unity MCP EditMode 36/36 통과
- 스크린샷: `shots/bubble_art_start.png`. 꼬리가 아래 테두리와 이어지고, 모서리 1px 깎임이 보임. 글 넘침 없음
- 그림 파일이 없으면 예전 단색 사각형으로 표시됨
