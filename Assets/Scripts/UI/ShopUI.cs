using UnityEngine;

// 시간이 정지된 상점 (최소 기능, 임시 IMGUI). 규칙: Docs/SliceA/CombatDecisions.md 11장
public class ShopUI : MonoBehaviour
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Bootstrap() => GameScene.WhenLoaded(() =>
    {
        if (FindAnyObjectByType<ShopUI>()) return;
        new GameObject("ShopUI").AddComponent<ShopUI>();
    });

    GameFlow flow;
    PotionUser potion;
    string message = "";
    Vector2 scroll;
    GUIStyle text;
    GUIStyle button;

    void Start() => flow = FindAnyObjectByType<GameFlow>();

    void OnGUI()
    {
        if (!flow || flow.State != GameState.Shop) { message = ""; scroll = Vector2.zero; return; }
        if (!potion) potion = FindAnyObjectByType<PotionUser>();
        text ??= new GUIStyle(GUI.skin.label) { fontSize = Mathf.Clamp(Mathf.RoundToInt(Screen.width / 52f), 12, 22), wordWrap = true };
        button ??= new GUIStyle(GUI.skin.button) { fontSize = Mathf.Clamp(Mathf.RoundToInt(Screen.width / 56f), 11, 20), wordWrap = true };
        var rewards = flow.Rewards;
        var run = flow.Run;

        float width = Mathf.Min(440f, Screen.width * 0.27f);
        float height = Mathf.Min(520f, Screen.height - 48f);
        GUILayout.BeginArea(new Rect(Screen.width - width - 24f, (Screen.height - height) / 2f, width, height), GUI.skin.box);
        GUILayout.Label("시간이 멈춘 상점", text);
        GUILayout.Label($"보유 {run.gold}G   포션 {(potion ? potion.Count : 0)}/{(potion ? potion.MaxCount : 0)}", text);
        GUILayout.Space(10f);

        scroll = GUILayout.BeginScrollView(scroll);
        if (GUILayout.Button($"체력 회복 포션  {rewards.PotionPrice}G", button, GUILayout.Height(50f)))
            message = rewards.TryBuyPotion(potion) ? "포션 구매" : "구매 불가 (G 부족 또는 보유 한도)";

        foreach (var id in run.shopStock.ToArray())
        {
            var def = rewards.Relic(id);
            if (def == null) continue;
            string grade = def.rare ? "희귀" : "일반";
            if (GUILayout.Button($"[{grade}] {def.displayName}  {rewards.RelicPrice(def)}G\n{def.description}", button, GUILayout.Height(70f)))
                message = rewards.TryBuyRelic(id) ? $"{def.displayName} 구매" : "G 부족";
        }
        if (run.shopStock.Count == 0) GUILayout.Label("판매할 유물 없음", text);
        GUILayout.EndScrollView();

        GUILayout.Space(10f);
        GUILayout.Label(message, text);
        if (GUILayout.Button("나가기", button, GUILayout.Height(50f))) flow.ExitShop();
        GUILayout.EndArea();
    }
}
