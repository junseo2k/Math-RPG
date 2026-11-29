using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;
using UnityEngine;

public static class CombatLabBuild
{
    const string Output = "Build/CombatLab/CombatLab.exe";

    [MenuItem("Tools/전투 테스트기/Windows 빌드")]
    public static void BuildWindows()
    {
        var scenes = EditorBuildSettings.scenes.Where(scene => scene.enabled).Select(scene => scene.path).ToArray();
        if (!scenes.Contains("Assets/Scenes/VerticalSlice.unity"))
            throw new BuildFailedException("본편 전투 씬이 활성 빌드 씬에 없습니다.");

        Directory.CreateDirectory(Path.GetDirectoryName(Output));
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = scenes,
            target = BuildTarget.StandaloneWindows64,
            locationPathName = Output,
            extraScriptingDefines = new[] { "COMBAT_LAB" },
        });
        if (report.summary.result != BuildResult.Succeeded)
            throw new BuildFailedException($"전투 테스트기 빌드 실패: {report.summary.result}");
        Debug.Log($"전투 테스트기 빌드 완료: {Path.GetFullPath(Output)}");
    }

    [MenuItem("Tools/전투 테스트기/프리셋 검토 및 반영")]
    public static void ImportPreset()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode)
        {
            EditorUtility.DisplayDialog("밸런스 프리셋", "플레이를 종료한 뒤 반영하세요.", "닫기");
            return;
        }
        string file = EditorUtility.OpenFilePanel("밸런스 프리셋 선택", "", "json");
        if (string.IsNullOrEmpty(file)) return;
        try
        {
            var data = JsonUtility.FromJson<CombatLabPreset.FileData>(File.ReadAllText(file));
            var combat = Resources.Load<CombatBalance>(CombatBalance.ResourcePath);
            var solar = Resources.Load<SolarCoreSettings>(SolarCoreSettings.ResourcePath);
            if (!combat || !solar) throw new InvalidOperationException("게임의 밸런스 리소스를 찾을 수 없습니다.");
            var fields = CombatLabPreset.Collect("CombatBalance", combat);
            foreach (var entry in CombatLabPreset.Collect("SolarCoreSettings", solar))
                fields.Add(entry.Key, entry.Value);
            RunRewards rewards = null;
            if (data?.changes != null && data.changes.Any(change => change?.path?.StartsWith("Rewards.", StringComparison.Ordinal) == true))
            {
                var scene = SceneManager.GetSceneByPath("Assets/Scenes/VerticalSlice.unity");
                if (!scene.isLoaded || scene.isDirty)
                    throw new InvalidOperationException("특성·유물 값을 반영하려면 VerticalSlice 씬을 열고 기존 변경을 저장하세요.");
                rewards = scene.GetRootGameObjects().SelectMany(root => root.GetComponentsInChildren<RunRewards>(true)).SingleOrDefault();
                if (!rewards) throw new InvalidOperationException("전투 씬의 RunRewards를 찾을 수 없습니다.");
                foreach (var entry in rewards.GetLabTuning()) fields.Add(entry.Key, entry.Value);
            }
            var changes = CombatLabPreset.Validate(data, fields);
            if (changes.Count == 0) throw new InvalidOperationException("변경 사항이 없는 프리셋입니다.");
            var preview = string.Join("\n", data.changes.Select(change => $"{change.path}: {change.before} → {change.after}"));
            if (!EditorUtility.DisplayDialog("게임 밸런스에 반영", preview, "반영", "취소")) return;

            var targets = changes.Select(change => change.setting.Path.StartsWith("CombatBalance.", StringComparison.Ordinal)
                ? (UnityEngine.Object)combat
                : change.setting.Path.StartsWith("SolarCoreSettings.", StringComparison.Ordinal) ? solar : (UnityEngine.Object)rewards)
                .Distinct().ToArray();
            Undo.RecordObjects(targets, "Apply Combat Lab preset");
            foreach (var (setting, value) in changes) setting.Set(value);
            foreach (var target in targets)
            {
                EditorUtility.SetDirty(target);
                if (target != rewards) AssetDatabase.SaveAssetIfDirty(target);
            }
            if (rewards)
            {
                var scene = rewards.gameObject.scene;
                EditorSceneManager.MarkSceneDirty(scene);
                if (!EditorSceneManager.SaveScene(scene))
                    throw new IOException("전투 씬 저장에 실패했습니다. 변경은 에디터에 남아 있습니다.");
            }
        }
        catch (Exception exception)
        {
            EditorUtility.DisplayDialog("프리셋 반영 실패", exception.Message, "닫기");
        }
    }
}
