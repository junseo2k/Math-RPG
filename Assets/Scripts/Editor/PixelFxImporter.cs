using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using UnityEditor;
using UnityEditor.U2D.Sprites;
using UnityEngine;
using Debug = UnityEngine.Debug;

// pixelfx 스프라이트 시트(PNG + 같은 이름 JSON)를 JSON의 프레임·피벗대로 잘라 가져온다.
// 대상: Resources/Art/FX/. 시트는 Tools/pixelfx/export.mjs가 만든다 (메뉴 Tools/pixelfx/이펙트 가져오기)
public class PixelFxImporter : AssetPostprocessor
{
    public const string Folder = "Assets/Resources/Art/FX";
    const float PixelsPerUnit = 32f;

    // PixelArtImporter(Single 스프라이트 설정) 다음에 실행해 Multiple로 덮어쓴다
    public override int GetPostprocessOrder() => 10;

    [Serializable] public class Sheet { public Frame[] frames; public Meta meta; }
    [Serializable] public class Frame { public string filename; public Box frame; }
    [Serializable] public class Box { public int x, y, w, h; }
    [Serializable] public class Size { public int w, h; }
    [Serializable] public class Meta { public Size size; public Fx pixelfx; }
    [Serializable] public class Fx { public string id; public int fps; public bool loop; public int frames; public int[] frameSize; public int[] pivot; }

    void OnPreprocessTexture()
    {
        var path = assetPath.Replace('\\', '/');
        if (!path.StartsWith(Folder + "/")) return;
        var jsonPath = Path.ChangeExtension(path, ".json");
        if (!File.Exists(jsonPath)) return;

        var importer = (TextureImporter)assetImporter;
        importer.textureType = TextureImporterType.Sprite;
        importer.spriteImportMode = SpriteImportMode.Multiple;
        importer.spritePixelsPerUnit = PixelsPerUnit;
        importer.filterMode = FilterMode.Point;
        importer.textureCompression = TextureImporterCompression.Uncompressed;
        importer.mipmapEnabled = false;
        importer.npotScale = TextureImporterNPOTScale.None;
        importer.alphaIsTransparency = true;

        var rects = Rects(File.ReadAllText(jsonPath), Path.GetFileNameWithoutExtension(path));
        var factory = new SpriteDataProviderFactories();
        factory.Init();
        var provider = factory.GetSpriteEditorDataProviderFromObject(importer);
        provider.InitSpriteEditorDataProvider();
        provider.SetSpriteRects(rects);
        provider.GetDataProvider<ISpriteNameFileIdDataProvider>()
            .SetNameFileIdPairs(rects.Select(r => new SpriteNameFileIdPair(r.name, r.spriteID)));
        provider.Apply();
    }

    // JSON 좌표(왼쪽 위 원점) → Unity 스프라이트 좌표(왼쪽 아래 원점). 프레임 이름: <이름>_0, _1 …
    public static SpriteRect[] Rects(string json, string baseName)
    {
        var sheet = JsonUtility.FromJson<Sheet>(json);
        int sheetH = sheet.meta.size.h;
        var fx = sheet.meta.pixelfx;
        return sheet.frames.Select((f, i) =>
        {
            var b = f.frame;
            var name = $"{baseName}_{i}";
            return new SpriteRect
            {
                name = name,
                spriteID = StableId(name),
                rect = new Rect(b.x, sheetH - b.y - b.h, b.w, b.h),
                alignment = SpriteAlignment.Custom,
                pivot = new Vector2((float)fx.pivot[0] / b.w, 1f - (float)fx.pivot[1] / b.h),
            };
        }).ToArray();
    }

    // 다시 가져와도 같은 ID → 프레임을 참조한 곳이 끊기지 않는다
    static GUID StableId(string name)
    {
        using var md5 = MD5.Create();
        var hex = string.Concat(md5.ComputeHash(Encoding.UTF8.GetBytes(name)).Select(b => b.ToString("x2")));
        return new GUID(hex);
    }
}

public class PixelFxWindow : EditorWindow
{
    string id = "fire/torch", fxName = "", opts = "", seed = "";
    string log = "";
    Vector2 scroll;

    [MenuItem("Tools/pixelfx/이펙트 가져오기")]
    static void Open() => GetWindow<PixelFxWindow>("pixelfx");

    void OnGUI()
    {
        EditorGUILayout.HelpBox("이펙트 목록: Tools/pixelfx/vendor/docs/CATALOG.md (첫 실행 뒤 생김). Node 18 이상 필요.", MessageType.None);
        id = EditorGUILayout.TextField("이펙트 id", id);
        fxName = EditorGUILayout.TextField(new GUIContent("저장 이름", "비우면 fx_<분류>_<이름>"), fxName);
        opts = EditorGUILayout.TextField(new GUIContent("옵션 JSON", "예: {\"palette\":[\"#102\",\"#8cf\",\"#fff\"]}"), opts);
        seed = EditorGUILayout.TextField("seed", seed);
        using (new EditorGUI.DisabledScope(string.IsNullOrWhiteSpace(id)))
            if (GUILayout.Button("렌더 → 시트 → 가져오기")) Run();
        scroll = EditorGUILayout.BeginScrollView(scroll);
        EditorGUILayout.TextArea(log, GUILayout.ExpandHeight(true));
        EditorGUILayout.EndScrollView();
    }

    void Run()
    {
        var args = new StringBuilder("Tools/pixelfx/export.mjs ").Append(Quote(id.Trim()));
        if (fxName.Trim() != "") args.Append(" --name ").Append(Quote(fxName.Trim()));
        if (opts.Trim() != "") args.Append(" --opts ").Append(Quote(opts.Trim()));
        if (seed.Trim() != "") args.Append(" --seed ").Append(Quote(seed.Trim()));

        var psi = new ProcessStartInfo("node", args.ToString())
        {
            WorkingDirectory = Path.GetDirectoryName(Application.dataPath),
            UseShellExecute = false, CreateNoWindow = true,
            RedirectStandardOutput = true, RedirectStandardError = true,
            StandardOutputEncoding = Encoding.UTF8, StandardErrorEncoding = Encoding.UTF8,
        };
        try
        {
            EditorUtility.DisplayProgressBar("pixelfx", $"{id} 렌더 중 (첫 실행은 저장소를 받느라 오래 걸림)", 0.5f);
            using var p = Process.Start(psi);
            var err = p.StandardError.ReadToEndAsync();
            var output = p.StandardOutput.ReadToEnd();
            p.WaitForExit();
            log = output + err.Result;
            if (p.ExitCode == 0) AssetDatabase.Refresh();
            else Debug.LogError($"pixelfx 내보내기 실패 (exit {p.ExitCode})\n{log}");
        }
        catch (Exception e) { log = "node를 실행하지 못함: " + e.Message; Debug.LogError(log); }
        finally { EditorUtility.ClearProgressBar(); }
    }

    static string Quote(string s) => "\"" + s.Replace("\"", "\\\"") + "\"";
}
