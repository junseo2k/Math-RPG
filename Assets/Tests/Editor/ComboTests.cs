using NUnit.Framework;
using UnityEngine;

// 3타 콤보(2026-11-08 A-2): 단계 넘김·초기화, 동쪽 3연격 그림, 수치 순서
public class ComboTests
{
    [Test]
    public void StepsAdvanceWithinWindowAndWrapAfterThird()
    {
        Assert.AreEqual(0, PlayerAttack.NextStep(-1, 1f, 0f, 3), "처음은 1타");
        Assert.AreEqual(1, PlayerAttack.NextStep(0, 1f, 1.2f, 3), "마감 안: 1타 → 2타");
        Assert.AreEqual(2, PlayerAttack.NextStep(1, 1f, 1f, 3), "마감 시각 그대로: 2타 → 3타");
        Assert.AreEqual(0, PlayerAttack.NextStep(2, 1f, 1.2f, 3), "3타 다음은 1타");
    }

    [Test]
    public void LateClickRestartsCombo()
    {
        Assert.AreEqual(0, PlayerAttack.NextStep(1, 1.5f, 1.2f, 3));
    }

    [Test]
    public void EastComboStripsExistWithFrameCounts()
    {
        int[] frames = { 8, 8, 10 };
        for (int k = 0; k < 3; k++)
        {
            var tex = AssetLibrary.LoadTexture($"chr_player_attack{k + 1}_e");
            Assert.IsNotNull(tex, $"attack{k + 1}_e");
            Assert.AreEqual(144, tex.height, $"attack{k + 1}_e 칸 높이");
            Assert.AreEqual(frames[k], tex.width / tex.height, $"attack{k + 1}_e 프레임 수");
        }
    }

    [Test]
    public void NorthComboStripsExistWithFrameCounts()
    {
        int[] frames = { 8, 6, 12 };
        for (int k = 0; k < 3; k++)
        {
            var tex = AssetLibrary.LoadTexture($"chr_player_attack{k + 1}_n");
            Assert.IsNotNull(tex, $"attack{k + 1}_n");
            Assert.AreEqual(frames[k], tex.width / tex.height, $"attack{k + 1}_n 프레임 수");
        }
    }

    // 공격 도중에는 기존 방향의 텍스처를 유지하고, 다음 재생에서 새 방향의 텍스처를 사용한다.
    [Test]
    public void DirectionChangeWaitsUntilOneShotEnds()
    {
        var go = new GameObject("anim", typeof(SpriteRenderer));
        try
        {
            var anim = go.AddComponent<SpriteAnimator>();
            anim.BaseName = "chr_player";
            var loadedFrames = typeof(SpriteAnimator).GetField("frames",
                System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
            Texture2D LoadedTexture() => ((Sprite[])loadedFrames.GetValue(anim))[0].texture;
            anim.SetDirection("e");
            anim.PlayOnce("attack1");
            anim.SetDirection("w");

            Assert.AreSame(AssetLibrary.LoadTexture("chr_player_attack1_e"), LoadedTexture());
            anim.PlayOnce("attack2");

            Assert.AreSame(AssetLibrary.LoadTexture("chr_player_attack2_w"), LoadedTexture());
        }
        finally { Object.DestroyImmediate(go); }
    }

    [Test]
    public void ComboTimingIsOrdered()
    {
        var sword = new CombatBalance.SwordStats();
        Assert.AreEqual(3, sword.combo.Length);
        foreach (var hit in sword.combo)
        {
            Assert.Less(hit.hitDelay, hit.interval, "판정이 다음 입력보다 먼저");
            Assert.Greater(hit.damageMultiplier, 0f);
            Assert.GreaterOrEqual(hit.hitStop, 0f);
        }
    }
}
