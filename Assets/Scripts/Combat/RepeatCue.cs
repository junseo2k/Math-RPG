// 특성 "반복되는 운명"(1장 보스): 역행으로 다시 겪는 예고를 일찍 보여 주기 위한 예고 번호.
// index는 보스 스냅샷에 넣어 역행 때 되돌리고, seen은 스냅샷 밖에 둬서 "이미 시작된 적 있는 예고"를 기억한다.
public struct RepeatCue
{
    public int index;
    int seen;

    // 다음 예고가 역행 전에 이미 한 번 시작됐던 예고인가
    public bool NextRepeats => index < seen;

    // 예고 시작. 다시 겪는 예고였으면 true
    public bool Start()
    {
        bool repeat = NextRepeats;
        index++;
        if (index > seen) seen = index;
        return repeat;
    }

    // 다음 예고까지 lead초 남았을 때, 다시 겪는 예고라면 특성 시간만큼 앞당겨 보여 줄지
    public bool ShowEarly(float lead) => NextRepeats && RewardEffects.RepeatEarly > 0f && lead <= RewardEffects.RepeatEarly;
}
