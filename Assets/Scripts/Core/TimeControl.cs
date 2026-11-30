using System.Collections.Generic;
using UnityEngine;

// 시간 정지 요청을 모은다. 요청이 하나라도 남아 있으면 멈춘 상태. timeScale은 여기서만 쓴다
public static class TimeControl
{
    static readonly HashSet<object> holders = new();

    static readonly Dictionary<object, float> slowRequests = new();

    public static bool IsStopped => holders.Count > 0;

    public static void Stop(object holder)
    {
        holders.Add(holder);
        RefreshScale();
    }

    public static void Release(object holder)
    {
        holders.Remove(holder);
        slowRequests.Remove(holder);
        RefreshScale();
    }

    public static void Slow(object holder, float scale)
    {
        slowRequests[holder] = Mathf.Clamp(scale, 0.01f, 1f);
        RefreshScale();
    }

    static void RefreshScale()
    {
        float scale = 1f;
        foreach (float request in slowRequests.Values)
            scale = Mathf.Min(scale, request);
        Time.timeScale = IsStopped ? 0f : scale;
    }

    // 씬을 떠날 때 정리되지 않은 요청이 남아도 다음 씬은 정상 속도로 시작
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void ResetOnSceneLoad() => UnityEngine.SceneManagement.SceneManager.sceneLoaded += (_, _) =>
    {
        holders.Clear();
        slowRequests.Clear();
        RefreshScale();
    };
}
