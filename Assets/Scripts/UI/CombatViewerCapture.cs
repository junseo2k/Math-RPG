#if COMBAT_VIEWER_CAPTURE
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

public sealed class CombatViewerCapture : MonoBehaviour
{
    [Serializable] class Snapshot
    {
        public float rewindCooldown;
        public List<Setting> settings = new();
        public List<Item> traits = new();
        public List<Item> relics = new();
    }

    [Serializable] class Setting
    {
        public string path, value, kind, label;
        public bool hasMin, hasMax;
        public float min, max;
    }

    [Serializable] class Item
    {
        public string id, name, description;
        public float[] levels;
        public float value, duration;
    }

    GameFlow flow;
    PlayerController player;
    PlayerAttack attack;
    RewindSystem rewind;
    Keyboard keyboard;
    Mouse mouse;
    Health opponent;
    Vector2 start;
    string directory, id;
    string note;
    float elapsed, lastCharge;
    int damage;
    bool attackedAfterRewind;
    Font font;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Begin()
    {
        if (!Environment.GetCommandLineArgs().Contains("-captureCombatViewer")) return;
        new GameObject("Combat viewer capture").AddComponent<CombatViewerCapture>();
    }

    IEnumerator Start()
    {
        directory = Path.Combine(Environment.CurrentDirectory, "Build", "CombatViewerCapture", "frames");
        Directory.CreateDirectory(directory);
        File.Delete(Path.Combine(directory, "finished"));
        yield return null;
        flow = FindAnyObjectByType<GameFlow>();
        player = FindAnyObjectByType<PlayerController>();
        attack = player.GetComponent<PlayerAttack>();
        rewind = FindAnyObjectByType<RewindSystem>();
        keyboard = InputSystem.AddDevice<Keyboard>();
        mouse = InputSystem.AddDevice<Mouse>();
        SunCoreCaster.SunriseChargeRequested += OnCharge;
        Health.AnyDamaged += OnDamage;
        font = Font.CreateDynamicFontFromOSFont("Malgun Gothic", 16);
        foreach (var component in new MonoBehaviour[] { player, rewind, flow.Rewards, player.GetComponent<SunCoreCaster>() })
            component.GetType().GetField("showDebug", BindingFlags.Instance | BindingFlags.NonPublic)?.SetValue(component, false);

        var snapshot = new Snapshot { rewindCooldown = Read<float>(rewind, "cooldown") };
        AddSettings(snapshot, CombatLabPreset.Collect("CombatBalance", CombatBalance.Instance));
        AddSettings(snapshot, CombatLabPreset.Collect("SolarCoreSettings", SolarCoreSettings.Instance));
        AddSettings(snapshot, flow.Rewards.GetLabTuning());
        foreach (TraitId trait in Enum.GetValues(typeof(TraitId)))
        {
            var def = flow.Rewards.Trait(trait);
            snapshot.traits.Add(new Item { id = trait.ToString(), name = def.displayName, description = def.format, levels = def.levels });
        }
        foreach (RelicId relic in Enum.GetValues(typeof(RelicId)))
        {
            var def = flow.Rewards.Relic(relic);
            snapshot.relics.Add(new Item { id = relic.ToString(), name = def.displayName, description = def.description,
                value = def.value, duration = def.duration });
        }
        File.WriteAllText(Path.Combine(directory, "catalog.json"), JsonUtility.ToJson(snapshot, true));
        Time.captureFramerate = 20;
        Application.targetFrameRate = 30;
        var cases = snapshot.traits.Concat(snapshot.relics).Select(item => item.id)
            .Append("HpCombo").Append("SunCombo");
        var args = Environment.GetCommandLineArgs();
        int only = Array.IndexOf(args, "-captureCombatViewerOnly");
        if (only >= 0 && only + 1 < args.Length)
        {
            var chosen = args[only + 1].Split(',');
            cases = cases.Where(item => chosen.Contains(item));
        }
        foreach (string item in cases)
        {
            yield return Capture(item, false);
            yield return Capture(item, true);
        }
        File.WriteAllText(Path.Combine(directory, "finished"), "ok");
        Application.Quit();
    }

    static T Read<T>(object target, string member) => (T)target.GetType()
        .GetField(member, BindingFlags.Instance | BindingFlags.NonPublic).GetValue(target);

    static void AddSettings(Snapshot snapshot, Dictionary<string, CombatLabPreset.Setting> fields)
    {
        foreach (var field in fields.Values)
        {
            var range = field.Field?.GetCustomAttribute<RangeAttribute>();
            var min = field.Field?.GetCustomAttribute<MinAttribute>();
            snapshot.settings.Add(new Setting { path = field.Path, value = field.Value, kind = field.Type.Name,
                label = field.Tooltip, hasMin = range != null || min != null, min = range?.min ?? min?.min ?? 0f,
                hasMax = range != null, max = range?.max ?? 0f });
        }
    }

    IEnumerator Capture(string item, bool enabled)
    {
        id = null;
        var random = UnityEngine.Random.state;
        UnityEngine.Random.InitState(194);
        flow.DebugStartAt(item == "RepeatingFate" ? 3 : 1);
        yield return null;
        ResetInput();
        if (item == "SunCombo") flow.Rewards.AddRelic(RelicId.SolarConstellation);
        if (item == "HpCombo") flow.Rewards.ChooseTrait(TraitId.ToughBody);
        if (enabled)
        {
            if (item == "SunCombo") flow.Rewards.ChooseTrait(TraitId.WanderingSun);
            else if (item == "HpCombo") flow.Rewards.AddRelic(RelicId.IronSpring);
            else if (Enum.TryParse<TraitId>(item, out var t))
            {
                var def = flow.Rewards.Trait(t);
                int level = Mathf.Max(1, def.maxLevel);
                for (int i = 0; i < level; i++) flow.Rewards.ChooseTrait(t);
            }
            else if (Enum.TryParse<RelicId>(item, out var r)) flow.Rewards.AddRelic(r);
        }
        if (item != "RepeatingFate")
        {
            start = new Vector2(-3f, 0f);
            MoveTo(start);
            var enemies = FindObjectsByType<PatrolEnemy>(FindObjectsSortMode.None);
            foreach (var enemy in enemies) enemy.enabled = false;
            opponent = enemies.FirstOrDefault()?.GetComponent<Health>();
            if (opponent)
            {
                var body = opponent.GetComponent<Rigidbody2D>();
                body.position = attack.HitBoxCenter;
                opponent.transform.position = body.position;
                body.constraints = RigidbodyConstraints2D.FreezeAll;
            }
            player.Health.Invincible = true;
            Physics2D.SyncTransforms();
            typeof(RewindSystem).GetMethod("ClearRecords", BindingFlags.Instance | BindingFlags.NonPublic).Invoke(rewind, null);
        }
        else opponent = null;

        string folder = Path.Combine(directory, item + (enabled ? "-on" : "-off"));
        Directory.CreateDirectory(folder);
        id = item;
        damage = 0;
        lastCharge = 0f;
        note = "";
        attackedAfterRewind = false;
        int length = item switch
        {
            "LingeringSun" or "BrokenSundial" or "DelayedRelease" => 200,
            "ReclaimedStrike" or "PastAfterimage" or "TimeRefund" or "HistoryShard" => 160,
            _ => 100
        };
        for (int i = 0; i < length; i++)
        {
            elapsed = i / 20f;
            if (!RunStep(item, i)) ResetInput();
            yield return new WaitForEndOfFrame();
            if (i % 2 == 0)
            {
                var texture = ScreenCapture.CaptureScreenshotAsTexture();
                File.WriteAllBytes(Path.Combine(folder, (i / 2).ToString("D3") + ".png"), texture.EncodeToPNG());
                Destroy(texture);
            }
            yield return null;
        }
        Debug.Log($"VIEWER_RESULT {item} {enabled} HP={player.Health.Hp}/{player.Health.MaxHp} shield={player.Health.Shield} damage={damage} cooldown={rewind.CooldownRemaining:0.00} charge={lastCharge:0.00}");
        id = null;
        UnityEngine.Random.state = random;
        yield return new WaitForSecondsRealtime(0.4f);
        Debug.Log("VIEWER_CAPTURE " + item + " " + enabled);
    }

    bool RunStep(string item, int frame)
    {
        switch (item)
        {
            case "LostMoment":
                if (frame == 12) player.Health.ApplyDirect(30);
                if (frame == 24) return MouseButton(1);
                break;
            case "ReclaimedStrike":
            case "PastAfterimage":
            case "TimeRefund":
            case "HistoryShard":
                if (frame == 12) return MouseButton(0);
                if (frame == 32) return MouseButton(1);
                if (item != "PastAfterimage" && frame > 32 && !RewindSystem.IsFrozen
                    && rewind.CooldownRemaining > 0 && !attackedAfterRewind)
                {
                    attackedAfterRewind = true;
                    return MouseButton(0);
                }
                break;
            case "TimeSaving":
            case "RepeatingFate":
                if (frame == 34) return MouseButton(1);
                if (item == "RepeatingFate" && frame > 34)
                {
                    var cue = new RepeatCue();
                    cue.Start();
                    cue.index = 0;
                    var lead = Mathf.Max(0f, 0.45f - (frame - 42) * 0.025f);
                    if (cue.ShowEarly(lead)) note = "반복 예고 활성 · 남은 시간 " + lead.ToString("0.00") + "초";
                }
                break;
            case "SharpSlash":
            case "BrokenNeedle":
                if (frame == 14) return MouseButton(0);
                break;
            case "CrackedPocketWatch":
            case "MoonShard":
                if (frame == 14)
                {
                    player.Health.Dodging = true;
                    player.Health.Invincible = true;
                    player.Health.TakeHit(20, player.transform.position);
                    player.Health.Dodging = false;
                    player.Health.Invincible = false;
                    note = "회피 성공 판정";
                }
                if (frame == 30)
                {
                    if (item == "CrackedPocketWatch") return MouseButton(0);
                    player.Health.ApplyDirect(30);
                }
                break;
            case "SolarWind":
            case "WideExpansion":
            case "LingeringSun":
            case "WanderingSun":
            case "DelayedRelease":
            case "BrokenSundial":
            case "SolarConstellation":
            case "SunCombo":
                if (frame == 12)
                {
                    InputSystem.QueueStateEvent(keyboard, new KeyboardState(Key.F));
                    return true;
                }
                if (frame == 30 && (item == "WanderingSun" || item == "SunCombo" || item == "SolarConstellation"))
                    MoveTo(start + Vector2.up * 4.5f);
                if (frame == 50 && (item == "SolarConstellation" || item == "SunCombo"))
                    MoveTo(start + Vector2.up);
                break;
        }
        return false;
    }

    void MoveTo(Vector2 position)
    {
        player.transform.position = position;
        var body = player.GetComponent<Rigidbody2D>();
        body.position = position;
        body.linearVelocity = Vector2.zero;
    }

    bool MouseButton(int button)
    {
        InputSystem.QueueStateEvent(mouse, new MouseState { buttons = (ushort)(1 << button) });
        return true;
    }

    void ResetInput()
    {
        InputSystem.QueueStateEvent(keyboard, new KeyboardState());
        InputSystem.QueueStateEvent(mouse, new MouseState());
    }

    void OnCharge(float amount) => lastCharge = amount;
    void OnDamage(Health target, int amount)
    {
        if (target != opponent) return;
        damage = amount;
        Debug.Log($"VIEWER_HIT {id} {elapsed:0.00} s {amount}");
    }

    void OnDestroy()
    {
        SunCoreCaster.SunriseChargeRequested -= OnCharge;
        Health.AnyDamaged -= OnDamage;
    }

    void OnGUI()
    {
        if (id == null || !player || !font) return;
        var old = GUI.skin.font;
        var depth = GUI.depth;
        GUI.depth = -1000;
        GUI.skin.font = font;
        var band = new Rect(0, Screen.height - 67, Screen.width, 67);
        GUI.DrawTexture(band, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0, new Color(0.06f, 0.08f, 0.12f, 1f), 0, 0);
        GUI.Label(new Rect(12, band.y + 3, Screen.width - 20, 29),
            $"HP {player.Health.Hp}/{player.Health.MaxHp}   보호막 {player.Health.Shield}   최근 적 피해 {damage}   역행 {rewind.CooldownRemaining:0.0}초");
        var core = FindObjectsByType<SunCore>(FindObjectsSortMode.None).FirstOrDefault(value => !value.IsAfterglow);
        string detail = core ? $"태양핵 반경 {core.Radius:0.00}m · 이동 보너스 {player.ZoneMoveBonus:P0}" : note;
        if (id == "DelayedRelease" && opponent && opponent.GetComponent<PatrolEnemy>() is { } enemy)
        {
            float left = Read<float>(enemy, "slowUntil") - Time.time;
            if (left > 0f) detail = $"적 감속 {Read<float>(enemy, "slowRatio"):P0} · {left:0.0}초 남음";
        }
        if (lastCharge > 0f) detail += $" · 충전 요청 {lastCharge:P0}";
        if (FindObjectsByType<SunCore>(FindObjectsSortMode.None).Any(value => value.IsAfterglow)) detail += " · 잔광 유지";
        GUI.Label(new Rect(12, band.y + 31, Screen.width - 20, 29), detail);
        GUI.skin.font = old;
        GUI.depth = depth;
    }
}
#endif
