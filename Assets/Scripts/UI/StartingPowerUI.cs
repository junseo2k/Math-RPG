using TMPro;
using UnityEngine;
using UnityEngine.UI;

// 시작 방의 권능 선택(역행·정지·가속). 대사·말풍선은 2026-11-29 삭제
[DefaultExecutionOrder(20)]
public class StartingPowerUI : MonoBehaviour
{
    GameFlow flow;
    GameObject powers;

    void Start()
    {
        flow = FindAnyObjectByType<GameFlow>();
        BuildPowerChoices();
    }

    void BuildPowerChoices()
    {
        var overlay = GameUI.MakeImage(transform, "StartingPower", new Color(0f, 0f, 0f, 0.55f));
        GameUI.Fill(overlay.rectTransform);
        powers = overlay.gameObject;
        var title = GameUI.MakeText(overlay.transform, "시작 권능을 선택하세요", 52f, GameUI.Gold);
        GameUI.Place(title.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0f, 180f), new Vector2(1100f, 90f));
        AddPower(overlay.transform, "역행", -400f, StartingPower.Rewind, true);
        AddPower(overlay.transform, "정지\n선택 불가", 0f, StartingPower.Stop, false);
        AddPower(overlay.transform, "가속\n선택 불가", 400f, StartingPower.Accelerate, false);
        powers.SetActive(false);
    }

    void AddPower(Transform parent, string label, float x, StartingPower power, bool available)
    {
        var button = GameUI.MakeButton(parent, label, new Vector2(x, 0f), new Vector2(340f, 150f),
            () => flow.ChooseStartingPower(power));
        button.interactable = available;
        if (available) return;
        button.GetComponentInChildren<TextMeshProUGUI>().color = new Color(0.72f, 0.72f, 0.77f);
        button.GetComponent<Outline>().effectColor = GameUI.Dim;
    }

    void LateUpdate() => powers.SetActive(flow && flow.State == GameState.PowerSelect);
}
