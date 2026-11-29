using System.Reflection;
using NUnit.Framework;

// M-23 반복되는 운명: 역행으로 되감긴 예고만 "다시 겪는 예고"로 보고 일찍 보여 준다
public class BossRewindTests
{
    static void SetRepeatEarly(float value) =>
        typeof(RewardEffects).GetProperty(nameof(RewardEffects.RepeatEarly), BindingFlags.Static | BindingFlags.Public)
            .SetValue(null, value);

    [Test]
    public void RewoundCueRepeatsAndShowsEarly()
    {
        try
        {
            SetRepeatEarly(0.35f);
            var cue = new RepeatCue();
            Assert.IsFalse(cue.Start(), "첫 예고는 반복 아님");
            int saved = cue.index;              // 역행 지점 스냅샷
            Assert.IsFalse(cue.Start());
            Assert.IsFalse(cue.ShowEarly(0.1f), "역행 전에는 앞당기지 않음");

            cue.index = saved;                  // 역행: index만 되돌리고 seen은 유지
            Assert.IsTrue(cue.NextRepeats);
            Assert.IsTrue(cue.ShowEarly(0.3f), "특성 시간 안이면 앞당김");
            Assert.IsFalse(cue.ShowEarly(0.5f), "특성 시간보다 멀면 아직");
            Assert.IsTrue(cue.Start(), "다시 겪는 예고");
            Assert.IsFalse(cue.NextRepeats, "그다음 예고는 처음 보는 예고");

            SetRepeatEarly(0f);
            cue.index = saved;
            Assert.IsFalse(cue.ShowEarly(0f), "특성이 없으면 앞당기지 않음");
        }
        finally { SetRepeatEarly(0f); }
    }
}
