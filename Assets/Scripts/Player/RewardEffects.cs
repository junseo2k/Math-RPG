using System.Collections.Generic;
using UnityEngine;

// 특성·유물·영구 성장 효과를 플레이어에 적용. 규칙: Docs/SliceA/CombatDecisions.md 10·12장
[RequireComponent(typeof(PlayerController), typeof(PlayerAttack))]
public class RewardEffects : MonoBehaviour
{
    [SerializeField] float afterimageShow = 0.12f;

    static readonly Color AfterimageColor = new(0.5f, 0.9f, 1f, 0.5f);

    // 특성 "반복되는 운명" 값(초). 1장 보스가 다시 겪는 예고를 이만큼 일찍 보여 준다(RepeatCue). 역행할 때마다 갱신
    public static float RepeatEarly { get; private set; }

    PlayerController controller;
    PlayerAttack attack;
    Health health;
    SunCoreCaster sunCore;
    GameFlow flow;
    RunRewards rewards;
    RewindSystem rewind;
    bool refundPending;
    // 과거의 잔상: 재개 후 실행할 시각, 판정, 피해
    readonly List<(float at, Vector2 center, Vector2 size, float angle, int damage)> afterimages = new();

    void Awake()
    {
        controller = GetComponent<PlayerController>();
        attack = GetComponent<PlayerAttack>();
        health = GetComponent<Health>();
        // SunCoreCaster 부트스트랩보다 먼저 실행될 수 있어 여기서도 보장
        sunCore = GetComponent<SunCoreCaster>();
        if (!sunCore) sunCore = gameObject.AddComponent<SunCoreCaster>();
    }

    void Start()
    {
        flow = FindAnyObjectByType<GameFlow>();
        rewind = FindAnyObjectByType<RewindSystem>();
        rewards = flow ? flow.Rewards : null;
        health.DodgeSucceeded += OnDodge;
        PlayerAttack.HitLanded += OnHitLanded;
        if (flow)
        {
            flow.RunReset += OnRunReset;
            flow.StageChanged += OnStageChanged;
        }
        if (rewards) rewards.Changed += Recalc;
        if (rewind) rewind.Rewound += OnRewound;
        Recalc();
    }

    void OnDestroy()
    {
        PlayerAttack.HitLanded -= OnHitLanded;
        if (flow)
        {
            flow.RunReset -= OnRunReset;
            flow.StageChanged -= OnStageChanged;
        }
        if (rewards) rewards.Changed -= Recalc;
        if (rewind) rewind.Rewound -= OnRewound;
    }

    float T(TraitId id) => rewards ? rewards.TraitValue(id) : 0f;
    bool Has(RelicId id) => rewards && rewards.HasRelic(id);
    bool HasTrait(TraitId id) => rewards && rewards.Level(id) > 0;
    RelicDef R(RelicId id) => rewards.Relic(id);
    float G(GrowthStat stat) => rewards ? rewards.GrowthValue(stat) : 0f;

    // 상시 효과 재계산
    void Recalc()
    {
        attack.DamageBonus = T(TraitId.SharpSlash) + (Has(RelicId.BrokenNeedle) ? R(RelicId.BrokenNeedle).value : 0f) + G(GrowthStat.Attack);
        int bonusHp = Mathf.RoundToInt(T(TraitId.ToughBody) + (Has(RelicId.IronSpring) ? R(RelicId.IronSpring).value : 0f) + G(GrowthStat.MaxHp));
        health.SetMaxHp(controller.BaseMaxHp + bonusHp);
        if (rewind) rewind.CooldownMultiplier = 1f - T(TraitId.TimeSaving);
        CombatLabTrace.Record($"상시 효과: 특성 공격 {T(TraitId.SharpSlash):P0}, 유물 공격 {(Has(RelicId.BrokenNeedle) ? R(RelicId.BrokenNeedle).value : 0f):P0}, 최대 HP {health.MaxHp}, 역행 쿨타임 감소 {T(TraitId.TimeSaving):P0}");

        // 태양핵 수치는 SolarCoreSettings가 가지므로 보유 여부만 전달
        sunCore.SolarWind = HasTrait(TraitId.SolarWind);
        sunCore.WideExpansion = HasTrait(TraitId.WideExpansion);
        sunCore.LingeringSun = HasTrait(TraitId.LingeringSun);
        sunCore.Wandering = HasTrait(TraitId.WanderingSun);
        sunCore.DelayedRelease = HasTrait(TraitId.DelayedRelease);
        sunCore.Sundial = Has(RelicId.BrokenSundial);
        sunCore.Constellation = Has(RelicId.SolarConstellation);
    }

    // 보호막은 스테이지 종료 시 소멸 (CombatDecisions 2장)
    void OnStageChanged(int _)
    {
        health.ClearShield();
        afterimages.Clear();
        refundPending = false;
    }

    void OnRunReset()
    {
        OnStageChanged(0);
        Recalc();
    }

    void OnRewound(RewindSystem.RewindInfo info)
    {
        CombatLabTrace.Record($"역행: 취소된 받은 피해 {info.taken} · 준 피해 {info.dealt} · 복제 후보 공격 {info.hits.Count}");
        if (HasTrait(TraitId.LostMoment)) CombatLabTrace.Record(info.taken >= 1 ? "잃어버린 찰나: 보호막 적용" : "잃어버린 찰나: 취소된 받은 피해 없음");
        if (HasTrait(TraitId.ReclaimedStrike)) CombatLabTrace.Record(info.dealt > 0 ? "되찾은 일격: 다음 공격 예약" : "되찾은 일격: 취소된 준 피해 없음");
        if (info.taken >= 1 && T(TraitId.LostMoment) > 0f)
            health.AddShield(Health.Round(info.taken * T(TraitId.LostMoment)));

        // 다음 적중까지 유지
        if (info.dealt > 0 && T(TraitId.ReclaimedStrike) > 0f)
            attack.GrantNextBonus(Health.Round(info.dealt * T(TraitId.ReclaimedStrike)), float.MaxValue);

        RepeatEarly = T(TraitId.RepeatingFate);
        if (HasTrait(TraitId.RepeatingFate)) CombatLabTrace.Record(info.bossContinuing ? $"반복되는 운명: 예고 {RepeatEarly:0.00}초 앞당김" : "반복되는 운명: 이어지는 보스 패턴 없음");
        if (info.bossContinuing && T(TraitId.RepeatingFate) > 0f)
        {
            info.boss.RepeatDecisionId = info.boss.DecisionId;
            info.boss.EarlyWarning = T(TraitId.RepeatingFate);
        }

        if (T(TraitId.PastAfterimage) > 0f)
            foreach (var (offset, center, size, angle, damage) in info.hits)
                afterimages.Add((Time.time + offset, center, size, angle, Health.Round(damage * T(TraitId.PastAfterimage))));

        if (HasTrait(TraitId.PastAfterimage)) CombatLabTrace.Record($"과거의 잔상: 재현 대기 {afterimages.Count}회");
        refundPending = T(TraitId.TimeRefund) > 0f;
        if (refundPending) CombatLabTrace.Record("시간 환급: 다음 적중 대기");
        if (Has(RelicId.HistoryShard)) CombatLabTrace.Record("역사의 파편: 다음 공격 보너스 대기");

        if (Has(RelicId.HistoryShard))
            attack.AddOneShotBonus(R(RelicId.HistoryShard).value, R(RelicId.HistoryShard).duration);
    }

    void OnDodge()
    {
        CombatLabTrace.Record("회피 성공");
        if (Has(RelicId.CrackedPocketWatch)) CombatLabTrace.Record("균열의 회중시계: 다음 공격 보너스 대기");
        if (Has(RelicId.MoonShard)) CombatLabTrace.Record("달빛의 파편: 피해 감소 적용");
        if (Has(RelicId.CrackedPocketWatch))
            attack.AddOneShotBonus(R(RelicId.CrackedPocketWatch).value, R(RelicId.CrackedPocketWatch).duration);
        if (Has(RelicId.MoonShard))
            health.AddReduction(R(RelicId.MoonShard).value, R(RelicId.MoonShard).duration);
    }

    void OnHitLanded(Vector2 center, Vector2 size, float angle, int damage)
    {
        if (!refundPending || !rewind) return;
        refundPending = false;
        rewind.ReduceCooldown(T(TraitId.TimeRefund));
        CombatLabTrace.Record($"시간 환급: 쿨타임 {T(TraitId.TimeRefund):0.00}초 감소");
    }

    void Update()
    {
        if (TimeControl.IsStopped || !flow || flow.State != GameState.Playing) return;
        for (int i = afterimages.Count - 1; i >= 0; i--)
        {
            var (at, center, size, angle, damage) = afterimages[i];
            if (Time.time < at) continue;
            afterimages.RemoveAt(i);
            foreach (var hit in Physics2D.OverlapBoxAll(center, size, angle))
                if (hit.gameObject != gameObject && hit.TryGetComponent(out Health target) && !target.IsDead)
                    target.TakeHit(controller.ApplyOutgoingTerrainModifier(damage), center);
            ShowAfterimage(center, size, angle);
            CombatLabTrace.Record($"과거의 잔상: 공격 재현 · 지형 보정 전 피해 {damage}");
        }
    }

    void ShowAfterimage(Vector2 center, Vector2 size, float angle)
    {
        var sr = new GameObject("Afterimage").AddComponent<SpriteRenderer>();
        sr.sprite = RoomManager.Square;
        sr.color = AfterimageColor;
        sr.sortingOrder = 3;
        sr.transform.position = center;
        sr.transform.rotation = Quaternion.Euler(0f, 0f, angle);
        sr.transform.localScale = size;
        Destroy(sr.gameObject, afterimageShow);
    }
}
