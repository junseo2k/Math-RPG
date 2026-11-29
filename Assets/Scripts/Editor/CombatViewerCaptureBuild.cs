using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;

public static class CombatViewerCaptureBuild
{
    public static void BuildWindows()
    {
        string output = "Build/CombatViewerCapture/CombatViewerCapture.exe";
        Directory.CreateDirectory(Path.GetDirectoryName(output));
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
            scenes = new[] { "Assets/Scenes/VerticalSlice.unity" },
            target = BuildTarget.StandaloneWindows64,
            locationPathName = output,
            extraScriptingDefines = new[] { "COMBAT_VIEWER_CAPTURE" }
        });
        if (report.summary.result != BuildResult.Succeeded)
            throw new BuildFailedException(report.summary.result.ToString());
    }
}
