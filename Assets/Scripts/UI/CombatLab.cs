#if COMBAT_LAB
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;

[DefaultExecutionOrder(-1000)]
public sealed class CombatLab : MonoBehaviour
{
    static CombatLab instance;
    readonly Queue<string> log = new();
    readonly Dictionary<string, string> baseline = new();
    readonly Dictionary<string, string> edits = new();
    Dictionary<string, CombatLabPreset.Setting> settings;
    GameFlow flow;
    bool open;
    bool releaseNextFrame;
    EventSystem suspendedEventSystem;
    Font panelFont;
    int tab;
    int dropdown;
    int loadoutStage = 1;
    Vector2 scroll;
    string filter = "";
    string seed = "12345";
    string preset = "baseline";
    string status = "";
    string balanceHint = "";
    string[] files = Array.Empty<string>();

    static string PresetDirectory => Path.Combine(Application.persistentDataPath, "BalancePresets");

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    static void Install()
    {
        var lab = new GameObject("Combat Lab");
        DontDestroyOnLoad(lab);
        instance = lab.AddComponent<CombatLab>();
    }

    public static void Record(string message)
    {
        if (instance == null) return;
        if (instance.log.Count == 150) instance.log.Dequeue();
        instance.log.Enqueue($"{Time.time:0.00}s  {message}");
    }

    void OnEnable()
    {
        Health.AnyDamaged += OnDamage;
        SceneManager.sceneLoaded += OnSceneLoaded;
    }

    void OnDisable()
    {
        ReleasePanel();
        Health.AnyDamaged -= OnDamage;
        SceneManager.sceneLoaded -= OnSceneLoaded;
    }

    void OnSceneLoaded(Scene scene, LoadSceneMode mode)
    {
        ReleasePanel();
        flow = FindAnyObjectByType<GameFlow>();
        open = false;
        releaseNextFrame = false;
        if (flow && settings != null) RunAction(BindRewards);
    }

    void OnDamage(Health target, int damage) =>
        Record($"{target.name}: 피해 {damage} · HP {target.Hp}/{target.MaxHp} · 보호막 {target.Shield}");

    void Start()
    {
        panelFont = Font.CreateDynamicFontFromOSFont(new[] { "Malgun Gothic", "Arial" }, 15);
        settings = CombatLabPreset.Collect("CombatBalance", CombatBalance.Instance);
        foreach (var entry in CombatLabPreset.Collect("SolarCoreSettings", SolarCoreSettings.Instance))
            settings.Add(entry.Key, entry.Value);
        foreach (var entry in settings)
            baseline.Add(entry.Key, entry.Value.Value);
        if (flow) RunAction(BindRewards);
        RunAction(RefreshFiles);
    }

    void BindRewards()
    {
        var previous = Capture();
        foreach (string key in settings.Keys.Where(key => key.StartsWith("Rewards.", StringComparison.Ordinal)).ToArray())
        {
            settings.Remove(key);
            baseline.Remove(key);
            edits.Remove(key);
        }
        foreach (var entry in flow.Rewards.GetLabTuning())
        {
            settings.Add(entry.Key, entry.Value);
            baseline.Add(entry.Key, entry.Value.Value);
        }
        if (previous.changes.Count > 0) Apply(previous);
    }

    void Update()
    {
        if (!flow || settings == null) return;
        var keyboard = Keyboard.current;
        if (keyboard != null && keyboard.f8Key.wasPressedThisFrame)
        {
            if (open) ClosePanel();
            else OpenPanel();
            return;
        }
        var mouse = Mouse.current;
        if (open || mouse == null || !mouse.leftButton.wasPressedThisFrame) return;
        Vector2 point = mouse.position.ReadValue();
        if (OpenButton.Contains(new Vector2(point.x, Screen.height - point.y))) OpenPanel();
    }

    void LateUpdate()
    {
        if (releaseNextFrame)
        {
            releaseNextFrame = false;
            ReleasePanel();
        }
    }

    static Rect OpenButton => new(10, Screen.height - 32, 155, 26);

    void OpenPanel()
    {
        open = true;
        releaseNextFrame = false;
        TimeControl.Stop(this);
        suspendedEventSystem = EventSystem.current;
        if (suspendedEventSystem) suspendedEventSystem.enabled = false;
    }

    void ClosePanel()
    {
        open = false;
        releaseNextFrame = true;
    }

    void ReleasePanel()
    {
        TimeControl.Release(this);
        if (suspendedEventSystem) suspendedEventSystem.enabled = true;
        suspendedEventSystem = null;
    }

    void OnGUI()
    {
        if (!flow || settings == null) return;
        var oldFont = GUI.skin.font;
        if (panelFont) GUI.skin.font = panelFont;
        try { DrawPanel(); }
        finally { GUI.skin.font = oldFont; }
    }

    void DrawPanel()
    {
        if (!open)
        {
            if (GUI.Button(OpenButton, "F8  전투 테스트기")) OpenPanel();
            return;
        }

        int width = Mathf.Min(630, Screen.width - 20);
        var area = new Rect(10, 10, width, Screen.height - 20);
        GUI.DrawTexture(area, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0,
            new Color(0.08f, 0.1f, 0.14f, 0.98f), 0, 8);
        GUILayout.BeginArea(area, GUI.skin.box);
        GUILayout.BeginHorizontal();
        GUILayout.Label("전투 테스트기");
        if (GUILayout.Button("닫기 / 전투 재개 (F8)", GUILayout.Width(170))) ClosePanel();
        GUILayout.EndHorizontal();
        int selected = GUILayout.Toolbar(tab, new[] { "특성·유물", "밸런스", "프리셋", "발동 내역" });
        if (selected != tab)
        {
            tab = selected;
            scroll = Vector2.zero;
            dropdown = 0;
            GUI.FocusControl(null);
        }
        if (!string.IsNullOrEmpty(status)) GUILayout.Label(status);
        var health = FindAnyObjectByType<PlayerController>()?.GetComponent<Health>();
        if (health) GUILayout.Label($"스테이지 {flow.Stage} · {flow.State} · HP {health.Hp}/{health.MaxHp} · 보호막 {health.Shield}");
        scroll = GUILayout.BeginScrollView(scroll);
        switch (tab)
        {
            case 0: DrawLoadout(); break;
            case 1: DrawBalance(); break;
            case 2: DrawPresets(); break;
            case 3:
                foreach (var line in log.Reverse()) GUILayout.Label(line);
                break;
        }
        GUILayout.EndScrollView();
        GUILayout.EndArea();
    }

    void DrawLoadout()
    {
        var rewards = flow.Rewards;
        GUILayout.BeginHorizontal();
        GUILayout.Label("스테이지 / 시드");
        loadoutStage = Mathf.Clamp(loadoutStage, 1, flow.StageCount);
        if (GUILayout.Button("◀")) loadoutStage = Mathf.Max(1, loadoutStage - 1);
        GUILayout.Label(loadoutStage.ToString());
        if (GUILayout.Button("▶")) loadoutStage = Mathf.Min(flow.StageCount, loadoutStage + 1);
        seed = GUILayout.TextField(seed, GUILayout.Width(100));
        if (GUILayout.Button("현재 조합으로 다시 시작")) RunAction(Restart);
        GUILayout.EndHorizontal();

        if (flow.State != GameState.Playing)
        {
            GUILayout.Label("보상과 상점은 F8로 닫은 뒤 본편 화면에서 진행하세요.");
            return;
        }
        if (GUILayout.Button("현재 방 클리어 처리 → 본편 보상"))
        {
            ClosePanel();
            StartCoroutine(ShowRewardsAfterPanelClick(flow, flow.Stage));
        }
        if (GUILayout.Button(dropdown == 1 ? "특성 선택 ▲" : "특성 선택 ▼"))
            dropdown = dropdown == 1 ? 0 : 1;
        if (dropdown == 1)
        {
            foreach (TraitId id in Enum.GetValues(typeof(TraitId)))
            {
                var def = rewards.Trait(id);
                if (def == null) continue;
                int level = rewards.Level(id);
                int max = def.maxLevel > 0 ? def.maxLevel : 3;
                GUILayout.BeginHorizontal();
                GUILayout.Label($"{def.displayName}  Lv.{level}/{max}");
                GUI.enabled = level > 0;
                if (GUILayout.Button("−", GUILayout.Width(45)))
                {
                    if (level == 1) flow.Run.traits.Remove(id);
                    else flow.Run.traits[id] = level - 1;
                    rewards.NotifyChanged();
                }
                GUI.enabled = level < max;
                if (GUILayout.Button("+", GUILayout.Width(45))) rewards.ChooseTrait(id);
                GUI.enabled = true;
                GUILayout.EndHorizontal();
            }
        }
        if (GUILayout.Button(dropdown == 2 ? "유물 선택 ▲" : "유물 선택 ▼"))
            dropdown = dropdown == 2 ? 0 : 2;
        if (dropdown == 2)
        {
            foreach (RelicId id in Enum.GetValues(typeof(RelicId)))
            {
                var def = rewards.Relic(id);
                if (def == null) continue;
                bool equipped = rewards.HasRelic(id);
                if (GUILayout.Toggle(equipped, def.displayName) == equipped) continue;
                if (equipped)
                {
                    flow.Run.relics.Remove(id);
                    rewards.NotifyChanged();
                }
                else rewards.AddRelic(id);
            }
        }
        if (GUILayout.Button("특성·유물 없이 같은 조건으로 시작")) RunAction(() => Restart(false));
        GUILayout.Label("장착 변경 후 이전 전투에서 남은 효과를 없애려면 다시 시작하세요.");
    }

    IEnumerator ShowRewardsAfterPanelClick(GameFlow currentFlow, int stage)
    {
        // InputSystemUIInputModule이 패널을 닫은 클릭을 먼저 처리한 뒤 보상 카드를 만든다.
        yield return null;
        yield return null;
        if (flow && flow == currentFlow && flow.Stage == stage && flow.State == GameState.Playing)
            flow.ClearStage();
    }

    void Restart() => Restart(true);

    void Restart(bool keepLoadout)
    {
        if (!int.TryParse(seed, out int value)) throw new FormatException("시드는 정수로 입력하세요.");
        var traits = flow.Run.traits.ToArray();
        var relics = flow.Run.relics.ToArray();
        UnityEngine.Random.InitState(value);
        log.Clear();
        flow.DebugStartAt(loadoutStage);
        if (keepLoadout)
        {
            foreach (var pair in traits) flow.Run.traits.Add(pair.Key, pair.Value);
            foreach (var relic in relics) flow.Run.relics.Add(relic);
            flow.Rewards.NotifyChanged();
        }
        TimeControl.Stop(this);
        Record($"스테이지 {flow.Stage} 시작 · 시드 {value} · 특성 {flow.Run.traits.Count} · 유물 {flow.Run.relics.Count}");
    }

    void DrawBalance()
    {
        GUILayout.Label("필드 이름으로 검색 · 적용 후 전투를 다시 시작하면 생성 시점 수치도 반영됩니다.");
        GUILayout.BeginHorizontal();
        if (GUILayout.Button("전체")) filter = "";
        if (GUILayout.Button("전투")) filter = "CombatBalance.";
        if (GUILayout.Button("태양핵")) filter = "SolarCoreSettings.";
        if (GUILayout.Button("특성·유물")) filter = "Rewards.";
        GUILayout.EndHorizontal();
        filter = GUILayout.TextField(filter);
        if (GUILayout.Button("입력값 적용")) RunAction(ApplyEdits);
        if (GUILayout.Button("기준값 복원")) RunAction(() => Apply(new CombatLabPreset.FileData()));
        var hint = new GUIStyle(GUI.skin.label) { wordWrap = true };
        GUILayout.Label(string.IsNullOrEmpty(balanceHint) ? "항목에 마우스를 올리면 설명을 표시합니다." : balanceHint, hint,
            GUILayout.Height(38));
        foreach (var setting in settings.Values)
        {
            if (setting.Path.IndexOf(filter, StringComparison.OrdinalIgnoreCase) < 0) continue;
            string input = edits.TryGetValue(setting.Path, out var draft) ? draft : setting.Value;
            GUILayout.BeginHorizontal();
            GUILayout.Label(new GUIContent(setting.Path, setting.Tooltip), GUILayout.ExpandWidth(true));
            if (setting.Type == typeof(bool))
                input = GUILayout.Toggle(bool.Parse(input), "").ToString();
            else
                input = GUILayout.TextField(input, GUILayout.Width(92));
            if (input != setting.Value) edits[setting.Path] = input;
            else edits.Remove(setting.Path);
            GUILayout.EndHorizontal();
        }
        if (Event.current.type == EventType.Repaint) balanceHint = GUI.tooltip;
    }

    void ApplyEdits()
    {
        var file = Capture();
        foreach (var item in edits)
        {
            file.changes.RemoveAll(change => change.path == item.Key);
            file.changes.Add(new CombatLabPreset.Change { path = item.Key, before = baseline[item.Key], after = item.Value });
        }
        Apply(file);
    }

    CombatLabPreset.FileData Capture()
    {
        var file = new CombatLabPreset.FileData();
        foreach (var setting in settings.Values)
            if (setting.Value != baseline[setting.Path])
                file.changes.Add(new CombatLabPreset.Change
                    { path = setting.Path, before = baseline[setting.Path], after = setting.Value });
        return file;
    }

    void Apply(CombatLabPreset.FileData file)
    {
        var changes = CombatLabPreset.Validate(file, settings, baseline);
        foreach (var setting in settings.Values)
        {
            if (setting.Value == baseline[setting.Path]) continue;
            if (!setting.TryParse(baseline[setting.Path], out var original))
                throw new InvalidOperationException("기준값을 복원할 수 없습니다: " + setting.Path);
            setting.Set(original);
        }
        foreach (var (setting, value) in changes) setting.Set(value);
        edits.Clear();
        flow.Rewards.NotifyChanged();
        status = $"{changes.Count}개 밸런스 값 적용";
    }

    void DrawPresets()
    {
        GUILayout.Label(PresetDirectory);
        preset = GUILayout.TextField(preset, 60);
        if (GUILayout.Button("새 이름으로 프리셋 저장")) RunAction(Save);
        foreach (var file in files)
            if (GUILayout.Button(Path.GetFileNameWithoutExtension(file)))
                RunAction(() => Apply(JsonUtility.FromJson<CombatLabPreset.FileData>(File.ReadAllText(file))));
    }

    void Save()
    {
        string name = preset.Trim();
        if (name.Length == 0 || name.IndexOfAny(Path.GetInvalidFileNameChars()) >= 0)
            throw new FormatException("유효한 프리셋 이름을 입력하세요.");
        if (edits.Count > 0) throw new InvalidOperationException("밸런스 탭에서 입력값을 먼저 적용하세요.");
        var file = Capture();
        string path = Path.Combine(PresetDirectory, name + ".json");
        string temporary = Path.Combine(PresetDirectory, Guid.NewGuid() + ".tmp");
        try
        {
            File.WriteAllText(temporary, JsonUtility.ToJson(file, true));
            File.Move(temporary, path);
        }
        finally
        {
            if (File.Exists(temporary)) File.Delete(temporary);
        }
        RefreshFiles();
        status = $"프리셋 저장: {name} ({file.changes.Count}개 변경)";
    }

    void RefreshFiles()
    {
        Directory.CreateDirectory(PresetDirectory);
        files = Directory.GetFiles(PresetDirectory, "*.json").OrderBy(path => path).ToArray();
    }

    void RunAction(Action action)
    {
        status = "";
        try { action(); }
        catch (Exception exception) { status = exception.Message; }
    }
}
#endif
