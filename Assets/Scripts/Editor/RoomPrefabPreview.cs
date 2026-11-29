using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.IMGUI.Controls;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

// 방 프리팹(Resources/RoomPrefabs)을 프리팹 모드로 열면 게임과 같은 코드로 방을 미리 그리고,
// Authoring 마커·범위를 씬 뷰 핸들로 끌어 편집하게 한다. 미리보기는 프리팹 밖(스테이지 씬)에 두고 저장하지 않는다.
[InitializeOnLoad]
public static class RoomPrefabPreview
{
    public const string PreviewName = "__RoomPreview";
    const string Folder = "Assets/Resources/RoomPrefabs/";
    const float Snap = 0.5f;

    static GameObject preview;
    static string lastState;
    static readonly BoxBoundsHandle box = new();

    static readonly Color MarkerColor = new(1f, 0.85f, 0.2f);
    static readonly Color SpawnColor = new(1f, 0.45f, 0.35f);
    static readonly (string group, Color color)[] Regions =
    {
        ("Blocks", new Color(0.8f, 0.8f, 0.8f)),
        ("Water", new Color(0.3f, 0.55f, 1f)),
        ("Pools", new Color(0.4f, 0.9f, 1f)),
        ("Dry", new Color(0.85f, 0.65f, 0.35f)),
    };

    // 자식을 담는 그룹(위치 자체는 의미 없음)
    static readonly string[] Groups = { "Blocks", "Water", "Pools", "Dry", "Pillars", "EnemySpawns" };

    static RoomPrefabPreview()
    {
        EditorApplication.update += Refresh;
        SceneView.duringSceneGui += OnSceneGUI;
        PrefabStage.prefabStageClosing += _ => Clear();
    }

    static Transform Root(out string key)
    {
        key = null;
        var stage = PrefabStageUtility.GetCurrentPrefabStage();
        if (stage == null || !stage.assetPath.StartsWith(Folder)) return null;
        key = System.IO.Path.GetFileNameWithoutExtension(stage.assetPath);
        return stage.prefabContentsRoot ? stage.prefabContentsRoot.transform : null;
    }

    static Transform Authoring(Transform root) => root ? root.Find(RoomLayoutPrefab.Authoring) : null;

    // 마커·범위가 바뀐 때만 다시 그린다
    static void Refresh()
    {
        var root = Root(out var key);
        var authoring = Authoring(root);
        if (!authoring) { Clear(); return; }

        var state = State(authoring);
        if (preview && state == lastState) return;
        lastState = state;
        Rebuild(root, key);
    }

    static string State(Transform authoring)
    {
        var sb = new StringBuilder();
        foreach (var t in authoring.GetComponentsInChildren<Transform>(true))
        {
            sb.Append(t.name).Append(t.localPosition).Append(t.localScale);
            var c = t.GetComponent<BoxCollider2D>();
            if (c) sb.Append(c.size).Append(c.offset);
        }
        return sb.ToString();
    }

    public static void Clear()
    {
        if (preview) Object.DestroyImmediate(preview);
        preview = null;
        lastState = null;
    }

    static void Rebuild(Transform root, string key)
    {
        Clear();
        // 스크립트 다시 불러오기 뒤에는 참조를 잃은 이전 미리보기가 씬에 남아 있다
        foreach (var old in root.gameObject.scene.GetRootGameObjects())
            if (old.name == PreviewName) Object.DestroyImmediate(old);
        lastState = State(Authoring(root));
        preview = new GameObject(PreviewName) { hideFlags = HideFlags.DontSave };
        SceneManager.MoveGameObjectToScene(preview, root.gameObject.scene);
        preview.transform.position = root.position;

        try
        {
            if (key == RoomLayoutPrefab.ShopName) BuildShop(root);
            else BuildBattle(root, key);
        }
        catch (System.InvalidOperationException error)
        {
            Debug.LogWarning($"{key} 미리보기: {error.Message}");
        }

        foreach (var t in preview.GetComponentsInChildren<Transform>(true))
            t.gameObject.hideFlags = HideFlags.DontSave | HideFlags.NotEditable;
        SceneVisibilityManager.instance.DisablePicking(preview, true);
    }

    static void BuildBattle(Transform root, string key)
    {
        var layout = RoomLayoutPrefab.ReadBattle(root.gameObject, Defaults(key), key);
        bool aqueduct = RoomLayouts.AqueductNormal.Any(l => l.Name == key);
        RoomManager.BuildShell(preview.transform, layout);
        RoomDecor.Build(layout, preview.transform, aqueduct);

        bool boss = IsBossRoom(key);
        Figure("Entrance", layout.Entrance, "chr_player_idle_s");
        Figure("Exit", layout.ExitPos, "obj_exit_locked");
        if (IsNormalRoom(key)) Portal(layout.Passage);
        if (boss) Figure("Boss", layout.BossSpawn, BossArt(key), 2f);
        foreach (var spawn in layout.Spawns) Figure("Enemy", spawn, "enemy_sentinel_idle");
    }

    static void BuildShop(Transform root)
    {
        var (spawn, portal, _) = RoomLayoutPrefab.ReadShop(root.gameObject);
        Figure("PlayerStart", spawn, "chr_player_idle_s");
        Portal(portal);
    }

    // Arena = 시작 방(보스·통로 없음), *Arena = 보스 방, 나머지 = 일반 방(통로 있음)
    static bool IsBossRoom(string key) => key != null && key.EndsWith("Arena") && key != RoomLayouts.Arena.Name;
    static bool IsNormalRoom(string key) => key != null && !key.EndsWith("Arena");

    static RoomLayout Defaults(string key) =>
        RoomLayouts.Normal.Concat(RoomLayouts.AqueductNormal).Append(RoomLayouts.BranchingArena)
            .FirstOrDefault(l => l.Name == key) ?? RoomLayouts.Arena;

    static string BossArt(string key) => key switch
    {
        "BranchingArena" => "boss_branching_idle",
        "DeferralArena" => "boss_deferral_idle",
        "ReversalArena" => "boss_reversal_idle",
        _ => "boss_branching_idle",
    };

    static void Figure(string name, Vector2 position, string art, float fallbackSize = 1f)
    {
        var go = new GameObject(name);
        go.transform.SetParent(preview.transform, false);
        go.transform.localPosition = position;
        var view = go.AddComponent<SpriteRenderer>();
        view.sortingOrder = 1;
        if (AssetLibrary.ApplyCharacter(view, art)) return;
        view.sprite = RoomManager.Square;
        view.color = new Color(1f, 1f, 1f, 0.5f);
        go.transform.localScale = Vector3.one * fallbackSize;
    }

    // 포탈 그림은 아래 가운데가 피벗 = 마커 위치
    static void Portal(Vector2 position)
    {
        var frame = Resources.LoadAll<Sprite>("Art/FX/fx_return_portal").FirstOrDefault(s => s.name.EndsWith("_0"));
        if (!frame) { Figure("Portal", position, "fx_return_portal"); return; }
        var go = new GameObject("Portal");
        go.transform.SetParent(preview.transform, false);
        go.transform.localPosition = position;
        var view = go.AddComponent<SpriteRenderer>();
        view.sprite = frame;
        view.sortingOrder = 2;
    }

    // ---- 씬 뷰 핸들 ----

    static void OnSceneGUI(SceneView view)
    {
        var root = Root(out var key);
        var authoring = Authoring(root);
        if (!authoring) return;

        // 일반 방은 보스 위치를, 보스 방은 상점 통로를 쓰지 않는다
        bool boss = IsBossRoom(key);
        foreach (var c in authoring.GetComponentsInChildren<BoxCollider2D>(true))
            BoxHandle(root, c);
        foreach (var t in authoring.GetComponentsInChildren<Transform>(true))
        {
            if (t == authoring || t.GetComponent<BoxCollider2D>() || Groups.Contains(t.name)) continue;
            if (t.name == "ShopPassage" && !IsNormalRoom(key) || t.name == "BossSpawn" && !boss) continue;
            PointHandle(root, t);
        }

        Handles.BeginGUI();
        GUI.Label(new Rect(60, 8, 560, 22),
            "방 편집: 노란 점 = 위치 마커(끌기), 색 상자 = 범위(가장자리 끌기). 0.5칸 단위로 맞춰짐",
            EditorStyles.helpBox);
        Handles.EndGUI();
    }

    static void PointHandle(Transform root, Transform t)
    {
        bool spawn = t.parent && t.parent.name == "EnemySpawns";
        Handles.color = spawn ? SpawnColor : MarkerColor;
        var world = t.position;
        float size = HandleUtility.GetHandleSize(world) * 0.08f;
        EditorGUI.BeginChangeCheck();
        var moved = Handles.FreeMoveHandle(world, size, Vector3.zero, Handles.DotHandleCap);
        if (EditorGUI.EndChangeCheck())
        {
            Undo.RecordObject(t, "Move " + t.name);
            t.position = SnapPoint(moved);
        }
        Handles.Label(world + Vector3.up * 0.4f, t.name, EditorStyles.whiteMiniLabel);
    }

    static void BoxHandle(Transform root, BoxCollider2D c)
    {
        var t = c.transform;
        bool bounds = t.name == "Bounds";
        var color = bounds ? Color.white : RegionColor(t);
        using (new Handles.DrawingScope(color, t.localToWorldMatrix))
        {
            box.center = c.offset;
            box.size = c.size;
            box.axes = PrimitiveBoundsHandle.Axes.X | PrimitiveBoundsHandle.Axes.Y;
            box.SetColor(color);
            EditorGUI.BeginChangeCheck();
            box.DrawHandle();
            if (EditorGUI.EndChangeCheck())
            {
                Undo.RecordObjects(new Object[] { t, c }, "Resize " + t.name);
                var size = new Vector2(SnapValue(box.size.x), SnapValue(box.size.y));
                c.size = new Vector2(Mathf.Max(Snap, size.x), Mathf.Max(Snap, size.y));
                // Bounds는 방 중심(0,0)에 고정해야 한다(RoomLayoutPrefab.ReadBattle 검사)
                if (!bounds) t.position = SnapPoint(t.TransformPoint((Vector2)box.center));
                c.offset = Vector2.zero;
            }
        }
        if (!bounds) Handles.Label(t.position, t.name, EditorStyles.whiteMiniLabel);
    }

    static Color RegionColor(Transform t)
    {
        foreach (var (group, color) in Regions)
            if (t.parent && t.parent.name == group) return color;
        return MarkerColor;
    }

    static float SnapValue(float v) => Mathf.Round(v / Snap) * Snap;
    static Vector3 SnapPoint(Vector3 p) => new(SnapValue(p.x), SnapValue(p.y), 0f);
}
