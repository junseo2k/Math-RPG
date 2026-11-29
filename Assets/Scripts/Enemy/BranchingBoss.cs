using System.Collections.Generic;
using UnityEngine;

[RequireComponent(typeof(Health), typeof(SpriteRenderer), typeof(BoxCollider2D))]
public class BranchingBoss : MonoBehaviour, IRewindable
{
    enum Pattern { Crescent, Dash, Spray, StaffStrike }
    enum Phase { Walk, Windup, Execute, Recover }

    struct Patch
    {
        public Vector2 center, size;
        public float angle, remaining;
        public bool plainToDry;   // 일반 바닥이 바뀔 지형. 찍을 때 한 번 뽑아 범위 전체에 같게 적용

        public bool Contains(Vector2 point) => remaining > 0f && InBox(point, center, size, angle);
    }

    struct AttackState
    {
        public Vector2 position, origin, wetEnd, dryEnd;
        public Phase phase;
        public Pattern pattern;
        public float elapsed, aim;
        public int queuedPattern, branch, cueIndex;
        public bool repeat, dashHit;
        public Patch proposed;
    }

    struct Snapshot
    {
        public AttackState main, clone;
        public float cloneLeft, slowLeft;
        public int nextPattern, realCloneBranch;
        public uint randomState, cloneRandomState;
        public bool phase2, cloneSummoned;
        public Patch[] patches;
    }

    public RoomLayout BaseTerrain { get; set; }

    static CombatBalance.BranchingBossStats B => CombatBalance.Instance.branchingBoss;
    static readonly Color Blue = new(0.28f, 0.45f, 0.93f);
    static readonly Color Brown = new(0.67f, 0.44f, 0.24f);
    static readonly Color Danger = new(1f, 0.23f, 0.2f, 0.65f);
    static readonly Color WaterTint = new(0.52f, 0.62f, 1f);
    static readonly Color DryTint = new(0.76f, 0.68f, 0.55f);
    static readonly Dictionary<int, Sprite> Fans = new();

    [SerializeField] float moveLimitX = 8.5f;
    [SerializeField] float moveLimitY = 5f;

    Health health;
    SpriteRenderer body;
    SpriteAnimator anim;
    Color baseColor;
    SpriteAnimator cloneAnim;
    GameFlow flow;
    PlayerController player;
    BoxCollider2D playerHurtbox;
    Snapshot state;
    RepeatCue cue, cloneCue;
    SpriteRenderer primary, secondary, fake, eye, fakeEye;
    const int DropletsPerSpray = 7;
    readonly List<Patch> patches = new();
    readonly List<Patch> drawnPatches = new();
    Transform patchRoot;
    const int PatchOrder = -8;   // 방 물길·마른 바닥(-9) 바로 위
    SpriteRenderer cloneWarning, cloneOtherPath;
    readonly SpriteRenderer[] droplets = new SpriteRenderer[2 * DropletsPerSpray];

    void Awake()
    {
        health = GetComponent<Health>();
        health.Init(B.maxHp, 0f);
        health.Died += OnDied;
        body = GetComponent<SpriteRenderer>();
        baseColor = body.color;
        anim = GetComponent<SpriteAnimator>();
        // Boss-local random state is restored even when rewinding before a branch was chosen.
        state.randomState = (uint)Random.Range(1, int.MaxValue);
        state.cloneRandomState = (uint)Random.Range(1, int.MaxValue);
        state.main.position = transform.position;
        state.main.queuedPattern = -1;
        Rewindables.All.Add(this);
    }

    void Start()
    {
        flow = FindAnyObjectByType<GameFlow>();
        player = FindAnyObjectByType<PlayerController>();
        if (player)
        {
            player.BranchingTerrain = this;
            playerHurtbox = player.GetComponent<BoxCollider2D>();
        }
        primary = View("PrimaryWarning", -6);
        secondary = View("OtherWarning", -6);
        cloneWarning = View("CloneWarning", -6);
        cloneOtherPath = View("CloneOtherPath", -6);
        fake = View("OtherAttendant", body.sortingOrder);
        fake.sprite = body.sprite;
        fake.transform.localScale = transform.localScale;
        cloneAnim = fake.gameObject.AddComponent<SpriteAnimator>();
        if (anim)
        {
            cloneAnim.BaseName = anim.BaseName;
            cloneAnim.Fps = anim.Fps;
            anim.SetFps("tap", TapFps);
            cloneAnim.SetFps("tap", TapFps);
        }
        eye = View("BranchCue", body.sortingOrder + 2);
        fakeEye = View("CloneBranchCue", body.sortingOrder + 2);
        for (int i = 0; i < droplets.Length; i++)
            droplets[i] = View("SprayDroplet", body.sortingOrder + 1);
    }

    SpriteRenderer View(string label, int order)
    {
        var view = new GameObject(label).AddComponent<SpriteRenderer>();
        view.transform.SetParent(transform.parent);
        view.sortingOrder = order;
        view.enabled = false;
        return view;
    }

    void Update()
    {
        if (health.IsDead || !flow || flow.State != GameState.Playing || TimeControl.IsStopped ||
            !player || player.Health.IsDead) return;

        float dt = Time.deltaTime;
        if (!state.phase2 && health.Hp <= health.MaxHp * B.cloneHpRatio)
        {
            state.phase2 = true;
            state.cloneLeft = B.cloneFirstDelay;
        }
        state.cloneLeft -= dt;
        state.slowLeft = Mathf.Max(0f, state.slowLeft - dt);
        // 자루 찍기로 바뀐 지형은 보스전 동안 계속 유지한다(시간 경과로 되돌리지 않음, 2026-11-29). 역행으로만 되돌아감
        // ponytail: 찍을 때마다 패치가 쌓여 지형 조회가 패치 수만큼 걸림. 수십 개 넘게 쌓이면 칸 격자로 합치기
        if (state.phase2 && !state.cloneSummoned && state.cloneLeft <= 0f && state.main.phase == Phase.Walk)
            SummonClone();

        TickAttack(ref state.main, state.clone, false, dt);
        SetPosition(state.main.position);
        if (state.cloneSummoned)
            TickAttack(ref state.clone, state.main, true, dt);
    }

    void LateUpdate() => UpdateView();

    void SummonClone()
    {
        state.cloneSummoned = true;
        state.realCloneBranch = DrawBranch();
        float offset = Mathf.Min(B.cloneOffset, moveLimitX);
        Vector2 center = state.main.position;
        center.x = Mathf.Clamp(center.x, -moveLimitX + offset, moveLimitX - offset);
        float side = state.realCloneBranch == 0 ? -1f : 1f;
        state.main.position = center + Vector2.right * (side * offset);
        state.main.queuedPattern = -1;
        state.main.elapsed = B.patternInterval * 0.8f;
        state.clone.position = center - Vector2.right * (side * offset);
        state.clone.queuedPattern = -1;
        SoundPlayer.Play("sfx_rev_phase2");
    }

    void TickAttack(ref AttackState attack, AttackState other, bool clone, float dt)
    {
        attack.elapsed += dt;
        var animator = clone ? cloneAnim : anim;
        switch (attack.phase)
        {
            case Phase.Walk: TickWalk(ref attack, other, clone, animator, dt); break;
            case Phase.Windup:
                // 자루 찍기 그림은 접촉 장(인덱스 7)이 예고 끝(판정 순간)에 오도록 늦게 시작한다
                if (attack.pattern == Pattern.StaffStrike && animator && animator.State != "tap" &&
                    attack.elapsed >= Windup(attack.pattern) - TapContactFrame / TapFps)
                    animator.PlayOnce("tap");
                if (attack.elapsed >= Windup(attack.pattern)) BeginExecution(ref attack);
                break;
            case Phase.Execute: TickExecution(ref attack, animator); break;
            case Phase.Recover:
                if (attack.elapsed >= B.recovery)
                {
                    attack.phase = Phase.Walk;
                    attack.elapsed = 0f;
                }
                break;
        }
    }

    void TickWalk(ref AttackState attack, AttackState other, bool clone, SpriteAnimator animator, float dt)
    {
        float interval = B.patternInterval * 0.8f;
        bool otherAttacking = other.phase == Phase.Windup || other.phase == Phase.Execute;
        if (!state.cloneSummoned)
            attack.queuedPattern = state.nextPattern;
        else if (attack.queuedPattern < 0 || otherAttacking && attack.queuedPattern == (int)other.pattern)
            attack.queuedPattern = ChoosePattern(otherAttacking ? (int)other.pattern : -1, clone);

        bool spray = attack.queuedPattern == (int)Pattern.Spray;
        float distanceToPlayer = Vector2.Distance(playerHurtbox.ClosestPoint(attack.position), attack.position);
        if (attack.elapsed >= interval && (!spray || distanceToPlayer <= SprayRadius ||
            attack.elapsed >= interval + B.sprayApproachTime))
        {
            Begin(ref attack, (Pattern)attack.queuedPattern, clone, animator);
            if (!state.cloneSummoned)
                state.nextPattern = (state.nextPattern + 1) % ((int)Pattern.StaffStrike + 1);
            return;
        }

        Vector2 delta = (Vector2)player.transform.position - attack.position;
        bool walking = spray ? distanceToPlayer > SprayRadius * 0.8f : delta.magnitude > B.keepDistance;
        if (animator)
        {
            animator.Face(delta.x >= 0f ? 1 : -1);
            animator.SetDirection(PlayerController.DirectionOf(delta));
            animator.SetLoop(walking ? "walk" : "idle");
        }
        if (walking) attack.position = Clamp(attack.position + delta.normalized * B.walkSpeed * dt);
    }

    int ChoosePattern(int excluded, bool clone)
    {
        int count = (int)Pattern.StaffStrike + 1;
        int choice = (int)(DrawRandom(clone) % (uint)(excluded < 0 ? count : count - 1));
        return excluded >= 0 && choice >= excluded ? choice + 1 : choice;
    }

    void Begin(ref AttackState attack, Pattern pattern, bool clone, SpriteAnimator animator)
    {
        attack.pattern = pattern;
        attack.queuedPattern = -1;
        attack.phase = Phase.Windup;
        attack.elapsed = 0f;
        attack.dashHit = false;
        attack.origin = attack.position;
        attack.repeat = false;

        if (pattern == Pattern.Dash || pattern == Pattern.Spray)
        {
            attack.branch = clone ? (int)(DrawRandom(true) & 1) : DrawBranch();
            attack.repeat = clone ? cloneCue.Start() : cue.Start();
        }

        Vector2 direction = (Vector2)player.transform.position - attack.origin;
        attack.aim = Angle(direction);
        if (pattern == Pattern.Dash)
        {
            attack.wetEnd = Clamp(attack.origin + Direction(DashAngle(attack.aim, 0)) * B.dashLength);
            attack.dryEnd = Clamp(attack.origin + Direction(DashAngle(attack.aim, 1)) * B.dashLength);
        }
        if (pattern == Pattern.StaffStrike)
        {
            attack.proposed = new Patch
            {
                center = Clamp(attack.origin + Direction(attack.aim) * 1.25f),
                size = B.staffStrikeSize,
                remaining = 1f,   // 줄어들지 않음(지형 영구 유지). 0이면 Contains가 꺼짐
                plainToDry = (DrawRandom(clone) & 1) == 1,
            };
        }

        if (animator)
        {
            animator.Face(direction.x >= 0f ? 1 : -1);
            animator.SetDirection(PlayerController.DirectionOf(direction));
            animator.SetLoop("windup");
        }
        SoundPlayer.Play("sfx_acc_windup");
    }

    int DrawBranch() => (int)(DrawRandom(false) & 1);

    uint DrawRandom(bool clone)
    {
        uint value = clone ? state.cloneRandomState : state.randomState;
        value ^= value << 13;
        value ^= value >> 17;
        value ^= value << 5;
        if (clone) state.cloneRandomState = value;
        else state.randomState = value;
        return value;
    }

    const float TapFps = 12f;
    const float TapContactFrame = 7f;
    static float SprayRadius => B.sprayRadiusPixels / 32f;
    static float Windup(Pattern pattern) => pattern == Pattern.Crescent ? B.crescentWindup : B.patternWindup;
    static float DashAngle(float aim, int branch) => aim + (branch == 0 ? 0.5f : -0.5f) * B.dashSeparation;

    void BeginExecution(ref AttackState attack)
    {
        attack.phase = Phase.Execute;
        attack.elapsed = 0f;
        SoundPlayer.Play("sfx_acc_release");

        switch (attack.pattern)
        {
            case Pattern.Crescent:
                if (PlayerInFan(attack.origin, attack.aim))
                    player.Health.TakeHit(B.crescentDamage, attack.origin);
                break;
            case Pattern.Spray:
                HitSpray(attack.origin, attack.branch);
                break;
            case Pattern.StaffStrike:
                // 효과는 자루가 닿는 발밑 지형으로: 물이면 wet, 아니면 dry. 캐릭터와 같은 중심(64칸), 캐릭터 아래.
                // FX는 PPU 32 그대로라 크기 배율을 곱하지 않는다(캐릭터는 배율만큼 PPU를 올려 같은 크기)
                FxPlayer.Spawn(TerrainAt(attack.position) == 1 ? "fx_servant19_impact_wet" : "fx_servant19_impact_dry",
                    attack.position, false, body.sortingOrder - 1);
                patches.Add(attack.proposed);
                break;
        }
    }

    void HitSpray(Vector2 origin, int branch)
    {
        if (!InSpray(playerHurtbox.ClosestPoint(origin), origin, SprayRadius)) return;
        bool earth = branch == 1;
        bool landed = false;
        void MarkDamage(int _) => landed = true;
        var target = player.Health;
        target.Damaged += MarkDamage;
        try { target.TakeHit(earth ? B.earthDamage : B.waterDamage, origin); }
        finally { target.Damaged -= MarkDamage; }
        if (earth && landed) state.slowLeft = B.earthSlowTime;
    }

    void TickExecution(ref AttackState attack, SpriteAnimator animator)
    {
        float duration = attack.pattern == Pattern.Dash ? B.dashDuration : B.executionTime;
        if (attack.pattern == Pattern.Dash)
        {
            Vector2 previous = attack.position;
            Vector2 end = attack.branch == 0 ? attack.wetEnd : attack.dryEnd;
            attack.position = Vector2.Lerp(attack.origin, end, attack.elapsed / Mathf.Max(0.01f, duration));
            if (!attack.dashHit && PlayerInDash(previous, attack.position, DashAngle(attack.aim, attack.branch)))
            {
                attack.dashHit = true;
                player.Health.TakeHit(B.dashDamage, attack.position);
            }
        }

        if (attack.elapsed < duration) return;
        attack.phase = Phase.Recover;
        attack.elapsed = 0f;
        if (animator) animator.SetLoop("idle");
    }

    bool PlayerInDash(Vector2 from, Vector2 to, float angle)
    {
        var size = new Vector2(Mathf.Max(0.001f, Vector2.Distance(from, to)), B.dashWidth);
        foreach (var hit in Physics2D.OverlapBoxAll((from + to) * 0.5f, size, angle))
            if (hit == playerHurtbox) return true;
        return false;
    }

    bool PlayerInFan(Vector2 origin, float aim)
    {
        if (InFan(playerHurtbox.ClosestPoint(origin), origin, aim, B.crescentRadius, B.crescentAngle))
            return true;
        // Fan boundary segments catch contact along the collider edges as well as its corners.
        Vector2 previous = origin;
        const int segments = 48;
        for (int i = 0; i <= segments; i++)
        {
            Vector2 next = origin + Direction(aim - B.crescentAngle * 0.5f +
                B.crescentAngle * i / segments) * B.crescentRadius;
            foreach (var hit in Physics2D.LinecastAll(previous, next))
                if (hit.collider == playerHurtbox) return true;
            if (playerHurtbox.OverlapPoint(next)) return true;
            previous = next;
        }
        foreach (var hit in Physics2D.LinecastAll(previous, origin))
            if (hit.collider == playerHurtbox) return true;
        return false;
    }

    int TerrainAt(Vector2 point) => TerrainBelow(point, patches.Count);

    // patches[0..count) 까지 적용한 지형. 자루 찍기 패치는 칸마다 뒤집는다: 물 → 마른 바닥, 그 밖 → 물
    int TerrainBelow(Vector2 point, int count)
    {
        for (int i = count - 1; i >= 0; i--)
            if (patches[i].Contains(point))
                return TerrainBelow(point, i) switch { 1 => 2, 2 => 1, _ => patches[i].plainToDry ? 2 : 1 };
        if (BaseTerrain != null)
        {
            if (RoomDecor.Contains(BaseTerrain.Water, point)) return 1;
            if (RoomDecor.Contains(BaseTerrain.Dry, point)) return 2;
        }
        return 0;
    }

    public float OutgoingDamageMultiplier(Vector2 point) =>
        isActiveAndEnabled && health && !health.IsDead && TerrainAt(point) == 1
            ? B.waterOutgoingDamage : 1f;

    public float MovementMultiplier(Vector2 point)
    {
        float terrain = TerrainAt(point) switch
        {
            1 => B.waterMoveMultiplier,
            2 => B.dryMoveMultiplier,
            _ => 1f,
        };
        float earth = state.slowLeft > 0f ? B.earthMoveMultiplier : 1f;
        return Mathf.Min(terrain, earth);
    }

    void UpdateView()
    {
        if (!primary) return;
        DrawPatches();
        foreach (var droplet in droplets) droplet.enabled = false;
        fake.enabled = state.cloneSummoned;
        body.color = state.cloneSummoned ? (state.realCloneBranch == 0 ? WaterTint : DryTint) : baseColor;
        if (state.cloneSummoned)
        {
            fake.transform.position = state.clone.position;
            fake.color = state.realCloneBranch == 0 ? DryTint : WaterTint;
        }

        DrawAttack(state.main, primary, secondary, eye, body, 0);
        DrawAttack(state.clone, cloneWarning, cloneOtherPath, fakeEye, fake, DropletsPerSpray);
    }

    void DrawAttack(AttackState attack, SpriteRenderer warning, SpriteRenderer secondPath,
        SpriteRenderer marker, SpriteRenderer actor, int dropletStart)
    {
        warning.enabled = secondPath.enabled = marker.enabled = false;
        warning.sortingOrder = secondPath.sortingOrder = -6;
        bool windup = attack.phase == Phase.Windup;
        bool executing = attack.phase == Phase.Execute;
        if (!actor.enabled || !windup && !executing) return;

        float windupTime = Windup(attack.pattern);
        bool revealed = executing || attack.elapsed >= windupTime - B.branchReveal -
            (attack.repeat ? RewardEffects.RepeatEarly : 0f);
        Color material = attack.branch == 0 ? Blue : Brown;

        switch (attack.pattern)
        {
            case Pattern.Crescent:
                DrawFan(warning, attack.origin, attack.aim, B.crescentRadius, B.crescentAngle,
                    WithAlpha(Danger, executing ? 0.72f : 0.32f));
                break;
            case Pattern.Dash:
                if (windup || attack.branch == 0)
                    DrawPath(warning, attack.origin, attack.wetEnd, WithAlpha(Blue, !revealed ? 0.38f : attack.branch == 0 ? 0.8f : 0.12f));
                if (windup || attack.branch == 1)
                    DrawPath(secondPath, attack.origin, attack.dryEnd, WithAlpha(Brown, !revealed ? 0.38f : attack.branch == 1 ? 0.8f : 0.12f));
                break;
            case Pattern.Spray:
                DrawSprayWarning(warning, attack.origin, material, revealed);
                float flightTime = Mathf.Min(0.22f, windupTime * 0.5f);
                if (executing || (revealed && attack.elapsed >= windupTime - flightTime))
                    DrawSpray(attack.origin, material, executing, attack.elapsed, windupTime, flightTime, dropletStart);
                break;
            case Pattern.StaffStrike:
                DrawPatch(warning, attack.proposed, WithAlpha(Danger, windup ? 0.35f : 0.65f), -6);
                break;
        }

        if (windup && revealed && (attack.pattern == Pattern.Dash || attack.pattern == Pattern.Spray))
        {
            float alpha = Mathf.PingPong(attack.elapsed * 10f, 0.55f) + 0.45f;
            Vector2 mark = attack.position + new Vector2(actor.flipX ? -0.16f : 0.16f, 0.38f);
            Draw(marker, AccumulationBoss.CircleSprite(), mark, Vector2.one * 0.22f, 0f, WithAlpha(material, alpha));
        }
    }

    void DrawSprayWarning(SpriteRenderer view, Vector2 origin, Color material, bool revealed)
    {
        view.sortingOrder = body.sortingOrder + 1;
        Draw(view, AccumulationBoss.CircleSprite(), origin, Vector2.one * SprayRadius,
            0f, revealed ? WithAlpha(material, 0.72f) : WithAlpha(Color.white, 0.35f));
    }

    void DrawSpray(Vector2 origin, Color material, bool landed, float elapsed, float windup, float flightTime, int start)
    {
        float flight = landed ? 1f : Mathf.Clamp01(1f - (windup - elapsed) / Mathf.Max(0.01f, flightTime));
        float fade = landed ? 1f - Mathf.Clamp01(elapsed / B.executionTime) : 1f;
        for (int i = 0; i < DropletsPerSpray; i++)
        {
            float range = SprayRadius * (i % 2 == 0 ? 0.85f : 0.56f);
            float lift = 2.6f * SprayRadius * flight * (1f - flight);
            Vector2 ground = origin + Direction(i * 360f / DropletsPerSpray) * (range * flight);
            Draw(droplets[start + i], AccumulationBoss.CircleSprite(), ground + Vector2.up * lift,
                Vector2.one * (landed ? 0.045f : 0.03f), 0f, WithAlpha(material, fade));
        }
    }

    static bool InSpray(Vector2 point, Vector2 origin, float radius) =>
        (point - origin).sqrMagnitude <= radius * radius;

    void DrawPath(SpriteRenderer view, Vector2 origin, Vector2 end, Color color)
    {
        Vector2 axis = end - origin;
        Draw(view, RoomManager.Square, (origin + end) * 0.5f,
            new Vector2(axis.magnitude, B.dashWidth), Angle(axis), color);
    }

    // 자루 찍기로 바뀐 지형을 방 물길·마른 바닥과 같은 타일로 깐다(반투명 색만 칠하던 것 대체, 2026-11-29).
    // 패치가 생기거나 사라질 때(역행 포함)만 다시 깐다
    void DrawPatches()
    {
        bool same = drawnPatches.Count == patches.Count;
        for (int i = 0; same && i < patches.Count; i++)
            same = drawnPatches[i].center == patches[i].center && drawnPatches[i].size == patches[i].size &&
                   drawnPatches[i].angle == patches[i].angle && drawnPatches[i].plainToDry == patches[i].plainToDry;
        if (same) return;
        drawnPatches.Clear();
        drawnPatches.AddRange(patches);
        if (!patchRoot) patchRoot = new GameObject("TerrainPatches").transform;
        for (int i = patchRoot.childCount - 1; i >= 0; i--) Destroy(patchRoot.GetChild(i).gameObject);
        if (BaseTerrain == null) return;
        for (int i = 0; i < patches.Count; i++)
        {
            var patch = patches[i];
            int below = i;
            var layer = new GameObject("Patch").transform;
            layer.SetParent(patchRoot);
            float r = patch.size.magnitude * 0.5f;
            Vector2 min = patch.center - Vector2.one * r, max = patch.center + Vector2.one * r;
            bool Inside(Vector2 p) => InBox(p, patch.center, patch.size, patch.angle);
            RoomDecor.Fill(p => Inside(p) && TerrainBelow(p, below + 1) == 2, min, max, "tile_dry_ch1", layer, BaseTerrain, PatchOrder);
            RoomDecor.Fill(p => Inside(p) && TerrainBelow(p, below + 1) == 1, min, max, "tile_water_ch1", layer, BaseTerrain, PatchOrder);
            // 같은 정렬 순서끼리는 깊이로: 겹치면 나중 패치가 위
            foreach (Transform tile in layer)
                tile.position = new Vector3(tile.position.x, tile.position.y, -(i + 1) * 0.001f);
        }
    }

    static void DrawPatch(SpriteRenderer view, Patch patch, Color color, int order)
    {
        view.sortingOrder = order;
        if (patch.remaining > 0f) Draw(view, RoomManager.Square, patch.center, patch.size, patch.angle, color);
        else view.enabled = false;
    }

    static void DrawFan(SpriteRenderer view, Vector2 origin, float aim, float radius, float angle, Color color) =>
        Draw(view, FanSprite(angle), origin, Vector2.one * radius, aim, color);

    static void Draw(SpriteRenderer view, Sprite sprite, Vector2 position, Vector2 scale, float angle, Color color)
    {
        view.sprite = sprite;
        view.transform.SetPositionAndRotation(position, Quaternion.Euler(0f, 0f, angle));
        view.transform.localScale = new Vector3(scale.x, scale.y, 1f);
        view.color = color;
        view.enabled = true;
    }

    static Color WithAlpha(Color color, float alpha) { color.a = alpha; return color; }
    static float Angle(Vector2 direction) => Mathf.Atan2(direction.y, direction.x) * Mathf.Rad2Deg;
    static Vector2 Direction(float angle) => new(Mathf.Cos(angle * Mathf.Deg2Rad), Mathf.Sin(angle * Mathf.Deg2Rad));
    Vector2 Clamp(Vector2 p) => new(Mathf.Clamp(p.x, -moveLimitX, moveLimitX), Mathf.Clamp(p.y, -moveLimitY, moveLimitY));
    void SetPosition(Vector2 p) => transform.position = new Vector3(p.x, p.y, transform.position.z);

    static bool InFan(Vector2 point, Vector2 origin, float aim, float radius, float angle)
    {
        Vector2 delta = point - origin;
        return delta.sqrMagnitude <= radius * radius &&
            (delta.sqrMagnitude < 0.0001f || Mathf.Abs(Mathf.DeltaAngle(aim, Angle(delta))) <= angle * 0.5f);
    }

    static bool InBox(Vector2 point, Vector2 center, Vector2 size, float angle)
    {
        Vector2 offset = Quaternion.Euler(0f, 0f, -angle) * (point - center);
        return Mathf.Abs(offset.x) <= size.x * 0.5f && Mathf.Abs(offset.y) <= size.y * 0.5f;
    }

    static Sprite FanSprite(float angle)
    {
        int key = Mathf.RoundToInt(angle * 10f);
        if (Fans.TryGetValue(key, out var cached)) return cached;

        const int radius = 64;
        var texture = new Texture2D(radius, radius * 2);
        for (int y = 0; y < radius * 2; y++)
            for (int x = 0; x < radius; x++)
            {
                Vector2 point = new(x + 0.5f, y + 0.5f - radius);
                texture.SetPixel(x, y, InFan(point, Vector2.zero, 0f, radius, angle) ? Color.white : Color.clear);
            }
        texture.Apply();
        return Fans[key] = Sprite.Create(texture, new Rect(0, 0, radius, radius * 2), new Vector2(0f, 0.5f), radius);
    }

    public object Capture()
    {
        state.main.position = transform.position;
        state.main.cueIndex = cue.index;
        state.clone.cueIndex = cloneCue.index;
        state.patches = patches.ToArray();
        return state;
    }

    public void Restore(object snapshot)
    {
        state = (Snapshot)snapshot;
        patches.Clear();
        if (state.patches != null) patches.AddRange(state.patches);
        SetPosition(state.main.position);
        cue.index = state.main.cueIndex;
        cloneCue.index = state.clone.cueIndex;
        RestoreAttackView(ref state.main, anim);
        RestoreAttackView(ref state.clone, cloneAnim);
        UpdateView();
    }

    static void RestoreAttackView(ref AttackState attack, SpriteAnimator animator)
    {
        if (attack.phase == Phase.Windup && (attack.pattern == Pattern.Dash || attack.pattern == Pattern.Spray))
            attack.repeat = true;
        if (!animator) return;
        animator.Release();
        if (attack.phase == Phase.Windup || attack.phase == Phase.Execute)
        {
            Vector2 direction = Direction(attack.aim);
            animator.Face(direction.x >= 0f ? 1 : -1);
            animator.SetDirection(PlayerController.DirectionOf(direction));
            animator.SetLoop("windup");
        }
        else animator.SetLoop("idle");
    }

    void OnDied()
    {
        ClearPlayerModifier();
        if (flow) flow.ClearStage();
        Destroy(gameObject);
    }

    void OnDisable() => ClearPlayerModifier();

    void ClearPlayerModifier()
    {
        if (!player || player.BranchingTerrain != this) return;
        player.BranchingTerrain = null;
    }

    void OnDestroy()
    {
        Rewindables.All.Remove(this);
        foreach (var view in new[] { primary, secondary, fake, eye, fakeEye, cloneWarning, cloneOtherPath })
            if (view) Destroy(view.gameObject);
        foreach (var droplet in droplets)
            if (droplet) Destroy(droplet.gameObject);
        if (patchRoot) Destroy(patchRoot.gameObject);
    }
}
