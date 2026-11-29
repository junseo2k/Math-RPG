using UnityEngine;
using UnityEngine.InputSystem;

// 숨겨진 시간의 통로: 보스 직전 일반 스테이지 클리어 후 입구 뒤쪽에 열림. E 키로 진입 (CombatDecisions 11장)
// 다음 스테이지로 가면 방과 함께 사라진다.
[RequireComponent(typeof(BoxCollider2D), typeof(SpriteRenderer))]
public class ShopPassage : MonoBehaviour
{
    public static readonly Color HiddenColor = new(0.6f, 0.85f, 1f, 0.35f);

    [SerializeField] float pulseSpeed = 2f;

    static int lastInteractionFrame = -1;

    GameFlow flow;
    FxPlayer portal;
    bool isReturn;

    public static ShopPassage Create(Transform parent, string name, Vector2 localPosition, bool isReturn)
    {
        var go = new GameObject(name);
        go.SetActive(false);
        go.transform.SetParent(parent, false);
        go.transform.localPosition = localPosition;
        var passage = go.AddComponent<ShopPassage>();
        passage.isReturn = isReturn;
        go.SetActive(true);
        return passage;
    }
    SpriteRenderer view;
    bool playerInside;

    void Awake()
    {
        var trigger = GetComponent<BoxCollider2D>();
        trigger.isTrigger = true;
        trigger.size = new Vector2(1.5f, 1.9f);
        trigger.offset = new Vector2(0f, 0.9f);
        view = GetComponent<SpriteRenderer>();
        view.sprite = RoomManager.Square;
        view.drawMode = SpriteDrawMode.Sliced;
        view.size = new Vector2(1.5f, 1.9f);
        view.color = HiddenColor;
        flow = FindAnyObjectByType<GameFlow>();
        if (!isReturn) SoundPlayer.Play("sfx_passage_open");
    }

    void OnEnable()
    {
        portal = FxPlayer.Spawn("fx_return_portal", transform.position, sortingOrder: 0);
        if (portal) portal.transform.SetParent(transform, true);
        view.enabled = !portal;
    }

    void OnDisable()
    {
        playerInside = false;
        if (!portal) return;
        portal.Stop();
        portal = null;
    }

    bool Available => flow && !TimeControl.IsStopped &&
        (isReturn ? flow.State == GameState.Shop : flow.State == GameState.Playing);

    void OnTriggerEnter2D(Collider2D other)
    {
        if (other.GetComponent<PlayerController>()) playerInside = true;
    }

    void OnTriggerExit2D(Collider2D other)
    {
        if (other.GetComponent<PlayerController>()) playerInside = false;
    }

    void Update()
    {
        if (view.enabled)
        {
            var color = HiddenColor;
            color.a *= 0.6f + 0.4f * Mathf.Sin(Time.time * pulseSpeed);
            view.color = color;
        }

        var kb = Keyboard.current;
        if (!playerInside || !Available || lastInteractionFrame == Time.frameCount ||
            kb == null || !kb.eKey.wasPressedThisFrame) return;
        lastInteractionFrame = Time.frameCount;
        if (isReturn) flow.ExitShop();
        else flow.EnterShop();
    }

    void OnGUI()
    {
        if (!playerInside || !Available) return;
        var cam = Camera.main;
        if (!cam) return;
        Vector3 s = cam.WorldToScreenPoint(transform.position + Vector3.up * 1.6f);
        GUI.Label(new Rect(s.x - 70f, Screen.height - s.y - 10f, 140f, 20f), isReturn ? "[E] 돌아가기" : "[E] 시간의 통로");
    }
}
