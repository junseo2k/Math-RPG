using System.Collections.Generic;
using UnityEngine;

// 스테이지마다 방을 코드로 생성한다. 규칙: Docs/SliceA/NormalRoom.md
public class RoomManager : MonoBehaviour, IRewindable
{
    struct Snapshot
    {
        public int alive;
        public bool exitOpen;
    }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Bootstrap() => GameScene.WhenLoaded(() =>
    {
        if (FindAnyObjectByType<RoomManager>()) return;
        new GameObject("RoomManager").AddComponent<RoomManager>();
    });

    [SerializeField] int[] enemiesPerRoom = { 2, 3, 3, 4, 4, 5 };
    [SerializeField] float safeDistanceFromEntrance = 10f;

    [System.Serializable]
    struct AnimSpeed
    {
        public string state;
        public float fps;
    }

    [Header("플레이어 애니메이션 속도 (초당 프레임)")]
    [SerializeField] AnimSpeed[] playerAnimSpeeds =
    {
        new() { state = "idle", fps = 8f },   // 숨쉬기 idle 8프레임 = 1.00초 (2026-11-03)
        new() { state = "run", fps = 6f },
        new() { state = "attack", fps = 18f },   // f4 = 0.22초 = CombatBalance.sword.hitDelay (2026-10-31)
        new() { state = "dash", fps = 12f },
        new() { state = "hurt", fps = 6f },
        new() { state = "death", fps = 6f },
    };

    static Sprite square;
    public static Sprite Square => square
        ? square
        : square = Sprite.Create(Texture2D.whiteTexture, new Rect(0, 0, 4, 4), new Vector2(0.5f, 0.5f), 4, 0, SpriteMeshType.FullRect);

    static readonly Color GroundColor = Color.gray;
    static readonly Color FloorColor = new(0.18f, 0.18f, 0.2f);
    static readonly Color EnemyColor = new(0.55f, 0.6f, 0.85f);

    public Health CurrentBoss { get; private set; }
    public string CurrentBossName { get; private set; }
    // 보스 처치·일반 스테이지 클리어 확정. 이후 역행 불가 (CombatDecisions 8장)
    public bool CombatConfirmed => flow && flow.Stage > 0 &&
        (flow.IsBossStage ? !CurrentBoss || CurrentBoss.IsDead : alive <= 0);

    GameFlow flow;
    PlayerController player;
    Rigidbody2D playerBody;
    CameraFollow follow;
    static readonly Vector2 ShopCenter = new(128f, 0f);
    Transform room;
    Transform shop;
    Vector2 shopReturn;
    ShopPassage shopPassage;
    RoomExit exit;
    RoomLayout currentLayout;
    int alive;
    int normalRoomsEntered;
    HealingPool[] pools = System.Array.Empty<HealingPool>();
    readonly List<PatrolEnemy> patrolEnemies = new();
    readonly List<RoomLayout> bag = new();
    readonly List<Collider2D> enemyColliders = new();

    void Awake()
    {
        player = CreatePlayer(RoomLayouts.Arena.Entrance);
        playerBody = player.GetComponent<Rigidbody2D>();

        var cam = Camera.main;
        if (cam)
        {
            cam.orthographic = true;
            // 640×360을 정수배(1080p = 3배)로: 카메라 크기·위치를 픽셀 격자에 맞춰 타일 틈 제거. ArtSpecification 1-2
            var ppc = cam.GetComponent<UnityEngine.Rendering.Universal.PixelPerfectCamera>();
            if (!ppc) ppc = cam.gameObject.AddComponent<UnityEngine.Rendering.Universal.PixelPerfectCamera>();
            ppc.assetsPPU = 32;
            ppc.refResolutionX = 640;
            ppc.refResolutionY = 360;
            ppc.gridSnapping = UnityEngine.Rendering.Universal.PixelPerfectCamera.GridSnapping.UpscaleRenderTexture;
            follow = cam.GetComponent<CameraFollow>();
            if (!follow) follow = cam.gameObject.AddComponent<CameraFollow>();
            follow.Target = player.transform;
        }
        Rewindables.All.Add(this);
    }

    void Start()
    {
        flow = FindAnyObjectByType<GameFlow>();
        if (flow)
        {
            flow.StageChanged += OnStageChanged;
            flow.StateChanged += OnStateChanged;
            flow.RunReset += OnRunReset;
        }
        if (!flow) Build(RoomLayouts.Arena);
        else if (flow.State != GameState.AbilitySelect) OnStageChanged(flow.Stage);
    }

    public object Capture() => new Snapshot { alive = alive, exitOpen = exit && exit.IsOpen };

    public void Restore(object state)
    {
        var s = (Snapshot)state;
        alive = s.alive;
        UpdatePools();
        if (!exit) return;
        exit.Remaining = alive;
        exit.SetOpen(s.exitOpen);
    }

    void OnDestroy()
    {
        CloseShop(restorePosition: false);
        Rewindables.All.Remove(this);
        if (!flow) return;
        flow.StageChanged -= OnStageChanged;
        flow.StateChanged -= OnStateChanged;
        flow.RunReset -= OnRunReset;
    }

    void OnStateChanged(GameState state)
    {
        if (state == GameState.Shop)
        {
            if (shop || !player) return;
            shopReturn = playerBody.position;
            var prefab = RoomLayoutPrefab.Load(RoomLayoutPrefab.ShopName);
            var layout = (spawn: RoomLayoutPrefab.ShopStart, portal: RoomLayoutPrefab.ShopReturn,
                bounds: RoomLayoutPrefab.ShopWalkBounds);
            if (prefab)
            {
                try { layout = RoomLayoutPrefab.ReadShop(prefab); }
                catch (System.InvalidOperationException error)
                {
                    Debug.LogError($"{prefab.name}: {error.Message}", prefab);
                    prefab = null;
                }
            }

            if (prefab) shop = Instantiate(prefab, ShopCenter, Quaternion.identity).transform;
            else
            {
                shop = new GameObject(RoomLayoutPrefab.ShopName).transform;
                shop.position = ShopCenter;
                AddShopVisual(shop, "Background", "shop_cosmic_background", Vector2.zero, new Vector2(48f, 27f), -12);
                AddShopVisual(shop, "Platform", "shop_cosmic_platform", new Vector2(0f, -3.8f), new Vector2(11f, 4f), -10);
                AddShopVisual(shop, "Merchant", "shop_cosmic_merchant", new Vector2(-2.5f, -2.7f), new Vector2(2f, 3f), 0);
            }
            shop.name = RoomLayoutPrefab.ShopName;
            HideAuthoring(shop);
            BuildShopWalls(layout.bounds);
            ShopPassage.Create(shop, "ReturnPortal", layout.portal, isReturn: true);
            player.StopForShop();
            MovePlayer(shop.TransformPoint(layout.spawn));
            if (follow)
            {
                follow.MinX = follow.MaxX = ShopCenter.x;
                follow.MinY = follow.MaxY = ShopCenter.y;
            }
        }
        else CloseShop(restorePosition: state == GameState.Playing);
    }

    public static void AddShopVisual(Transform parent, string label, string resource, Vector2 offset, Vector2 size, int order)
    {
        var sprite = Resources.Load<Sprite>("Art/" + resource);
        if (!sprite && label != "Background") return;
        var view = new GameObject(label).AddComponent<SpriteRenderer>();
        view.transform.SetParent(parent, false);
        view.transform.localPosition = offset;
        view.sprite = sprite ? sprite : Square;
        view.color = sprite ? Color.white : new Color(0.055f, 0.04f, 0.12f);
        view.sortingOrder = order;
        var bounds = view.sprite.bounds.size;
        view.transform.localScale = new Vector3(size.x / bounds.x, size.y / bounds.y, 1f);
    }

    static void HideAuthoring(Transform root)
    {
        var authoring = root.Find(RoomLayoutPrefab.Authoring);
        if (authoring) authoring.gameObject.SetActive(false);
    }

    void BuildShopWalls(Rect bounds)
    {
        AddShopWall(new Vector2(bounds.xMin - 0.5f, bounds.center.y), new Vector2(1f, bounds.height + 2f));
        AddShopWall(new Vector2(bounds.xMax + 0.5f, bounds.center.y), new Vector2(1f, bounds.height + 2f));
        AddShopWall(new Vector2(bounds.center.x, bounds.yMin - 0.5f), new Vector2(bounds.width, 1f));
        AddShopWall(new Vector2(bounds.center.x, bounds.yMax + 0.5f), new Vector2(bounds.width, 1f));
    }

    void AddShopWall(Vector2 position, Vector2 size)
    {
        var wall = new GameObject("WalkBoundary").AddComponent<BoxCollider2D>();
        wall.transform.SetParent(shop, false);
        wall.transform.localPosition = position;
        wall.size = size;
    }

    void MovePlayer(Vector2 position)
    {
        playerBody.position = position;
        player.transform.position = position;
    }

    void CloseShop(bool restorePosition)
    {
        if (!shop) return;
        shop.gameObject.SetActive(false);
        Destroy(shop.gameObject);
        shop = null;
        if (!player) return;
        if (restorePosition)
        {
            MovePlayer(shopReturn);
            SetCameraBounds(currentLayout);
        }
        playerBody.linearVelocity = Vector2.zero;
    }

    void OnRunReset()
    {
        bag.Clear();
        normalRoomsEntered = 0;
    }

    void OnStageChanged(int stage)
    {
        if (stage == 0) Build(RoomLayouts.Arena, prefabKey: "StartRoom");
        else if (flow.IsBossStage) BuildBossRoom();
        else BuildNormalRoom();
    }

    void BuildNormalRoom()
    {
        var layout = NextLayout();
        bool isAqueduct = flow.BossIndex < 0;
        if (isAqueduct) layout = RoomLayouts.AqueductNormal[System.Array.IndexOf(RoomLayouts.Normal, layout)];
        layout = Build(layout, includePools: isAqueduct);

        int count = enemiesPerRoom[Mathf.Min(normalRoomsEntered, enemiesPerRoom.Length - 1)];
        normalRoomsEntered++;

        var spots = new List<Vector2>();
        foreach (var s in layout.Spawns)
            if (Vector2.Distance(s, layout.Entrance) >= safeDistanceFromEntrance) spots.Add(s);
        Shuffle(spots);
        count = Mathf.Min(count, spots.Count);

        enemyColliders.Clear();
        for (int i = 0; i < count; i++) SpawnEnemy(spots[i]);

        alive = count;
        exit = CreateExit(layout);
        exit.Remaining = alive;
        if (alive == 0) OnRoomCleared();
    }

    // 클리어 확정: 출구 개방, 보스 직전 일반 스테이지면 숨겨진 시간의 통로 개방 (CombatDecisions 11장)
    void OnRoomCleared()
    {
        UpdatePools();
        if (exit) exit.SetOpen(true);
        if (shopPassage || !flow || flow.IsBossStage || !flow.IsBossStageAt(flow.Stage + 1) || currentLayout == null) return;
        shopPassage = ShopPassage.Create(room, "ShopPassage", currentLayout.Passage, isReturn: false);
    }

    void UpdatePools()
    {
        foreach (var pool in pools)
        {
            if (alive > 0) pool.Open();
            else pool.Close();
        }
    }

    void BuildBossRoom()
    {
        Build(flow.BossIndex == 0 ? RoomLayouts.BranchingArena : RoomLayouts.Arena,
            prefabKey: flow.BossIndex switch { 1 => "DeferralArena", 2 => "ReversalArena", _ => null });
        switch (flow.BossIndex)
        {
            case 0:
                // 19시의 시종(2026-11-14). 시간 축적·시험판 보스(SliceBoss)는 코드만 남김(축적 자리는 시험판 A 이후 결정)
                SpawnBoss<BranchingBoss>("19시의 시종", "boss_branching", new Color(0.55f, 0.6f, 0.85f));
                break;
            case 1:
                SpawnBoss<DeferralBoss>("시간 유예", "boss_deferral", new Color(0.85f, 0.6f, 0.25f));
                break;
            case 2:
                SpawnBoss<ReversalBoss>("시간 역행", "boss_reversal", new Color(0.3f, 0.7f, 0.75f));
                break;
            default:
                // 1장 보스는 3명. 그 밖의 설정에서는 출구만 열어 둠
                exit = CreateExit(currentLayout);
                exit.SetOpen(true);
                break;
        }
    }

    void SpawnBoss<T>(string displayName, string art, Color color) where T : Component
    {
        var boss = Block(typeof(T).Name, currentLayout.BossSpawn, new Vector2(2f, 2f), color);
        boss.GetComponent<BoxCollider2D>().isTrigger = true;
        AssetLibrary.ApplyCharacter(boss.GetComponent<SpriteRenderer>(), art + "_idle");
        boss.AddComponent<SpriteAnimator>().BaseName = art;
        if (boss.AddComponent<T>() is BranchingBoss branching)
            branching.BaseTerrain = currentLayout;
        boss.AddComponent<HitFlash>();
        CurrentBoss = boss.GetComponent<Health>();
        CurrentBossName = displayName;
    }

    // 모든 형태를 한 번씩 쓴 뒤에 다시 섞는다
    RoomLayout NextLayout()
    {
        if (bag.Count == 0)
        {
            bag.AddRange(RoomLayouts.Normal);
            Shuffle(bag);
        }
        var layout = bag[0];
        bag.RemoveAt(0);
        return layout;
    }

    RoomLayout Build(RoomLayout layout, bool includePools = false, string prefabKey = null)
    {
        CloseShop(restorePosition: false);
        shopPassage = null;
        if (room)
        {
            foreach (var pool in pools) pool.enabled = false;
            room.gameObject.SetActive(false);
            Destroy(room.gameObject);
        }
        patrolEnemies.Clear();
        prefabKey ??= layout.Name;
        var prefab = RoomLayoutPrefab.Load(prefabKey);
        if (prefab)
        {
            try { layout = RoomLayoutPrefab.ReadBattle(prefab, layout, prefabKey); }
            catch (System.InvalidOperationException error)
            {
                Debug.LogError($"{prefab.name}: {error.Message}", prefab);
                prefab = null;
            }
        }

        room = prefab ? Instantiate(prefab, Vector3.zero, Quaternion.identity).transform : new GameObject().transform;
        room.name = $"Room_{prefabKey}";
        HideAuthoring(room);
        exit = null;
        CurrentBoss = null;
        CurrentBossName = null;

        BuildShell(room, layout);
        pools = RoomDecor.Build(layout, room, includePools);
        player.NormalTerrain = includePools ? layout : null;
        var playerCollider = player.GetComponent<Collider2D>();
        foreach (var pool in pools) pool.Initialize(player.Health, playerCollider, patrolEnemies);

        currentLayout = layout;
        MovePlayer(layout.Entrance);
        playerBody.linearVelocity = Vector2.zero;
        SetCameraBounds(layout);
        return layout;
    }

    void SetCameraBounds(RoomLayout layout)
    {
        float halfW = layout.Length / 2f;
        float halfH = layout.Height / 2f;
        if (follow)
        {
            follow.MinX = -halfW;
            follow.MaxX = halfW;
            follow.MinY = -halfH;
            follow.MaxY = halfH;
        }
    }

    void SpawnEnemy(Vector2 pos)
    {
        var go = Block("PatrolEnemy", pos, Vector2.one, EnemyColor);
        AssetLibrary.ApplyCharacter(go.GetComponent<SpriteRenderer>(), "enemy_sentinel_idle");
        go.AddComponent<SpriteAnimator>().BaseName = "enemy_sentinel";
        var enemy = go.AddComponent<PatrolEnemy>();
        enemy.Removed += OnEnemyRemoved;
        patrolEnemies.Add(enemy);

        // 적끼리, 적과 플레이어는 서로 밀치지 않음(접촉 피해 없음 규칙)
        var col = go.GetComponent<Collider2D>();
        Physics2D.IgnoreCollision(col, player.GetComponent<Collider2D>());
        foreach (var other in enemyColliders) Physics2D.IgnoreCollision(col, other);
        enemyColliders.Add(col);
    }

    void OnEnemyRemoved()
    {
        alive--;
        if (!exit) return;
        exit.Remaining = alive;
        if (alive <= 0) OnRoomCleared();
    }

    RoomExit CreateExit(RoomLayout layout)
    {
        var go = Sized("Exit", layout.ExitPos, new Vector2(1f, 2f), RoomManager.Square, Color.white);
        return go.AddComponent<RoomExit>();
    }

    PlayerController CreatePlayer(Vector2 pos)
    {
        var go = new GameObject("Player");
        go.transform.position = pos;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = Square;
        sr.color = new Color(1f, 0.8f, 0.3f);
        sr.sortingOrder = 1;
        if (!AssetLibrary.ApplyCharacter(sr, "chr_player_idle_s")) AssetLibrary.ApplyCharacter(sr, "chr_player_idle");
        var anim = go.AddComponent<SpriteAnimator>();
        anim.BaseName = "chr_player";
        foreach (var s in playerAnimSpeeds) anim.SetFps(s.state, s.fps);
        // 그림(64px, 투명 여백 포함) 크기를 따라가지 않게 기존 판정 1x1 유지
        go.AddComponent<BoxCollider2D>().size = Vector2.one;
        var controller = go.AddComponent<PlayerController>();
        go.AddComponent<PlayerAttack>();
        // 시험판 A: 시작 능력(AbilityEffects) 미사용. 우클릭은 역행
        go.AddComponent<DeferredDamage>();
        go.AddComponent<PotionUser>();
        go.AddComponent<RewardEffects>();
        go.AddComponent<HitFlash>();
        return controller;
    }

    GameObject Block(string name, Vector2 pos, Vector2 size, Color color)
    {
        var go = new GameObject(name);
        go.transform.SetParent(room);
        go.transform.position = pos;
        go.transform.localScale = size;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = Square;
        sr.color = color;
        go.AddComponent<BoxCollider2D>();
        return go;
    }

    // 바닥·사방 벽·블록. 게임과 프리팹 편집 미리보기(RoomPrefabPreview)가 같이 쓴다
    public static void BuildShell(Transform parent, RoomLayout layout)
    {
        float halfW = layout.Length / 2f;
        float halfH = layout.Height / 2f;
        var floorTile = AssetLibrary.LoadSprite("tile_ground_ch1");
        var floor = Sized(parent, "Floor", Vector2.zero, new Vector2(layout.Length, layout.Height),
            floorTile ? floorTile : Square, floorTile ? Color.white : FloorColor, collider: false);
        floor.GetComponent<SpriteRenderer>().sortingOrder = -10;
        Terrain(parent, "WallL", new Vector2(-halfW - 0.5f, 0f), new Vector2(1f, layout.Height + 2f));
        Terrain(parent, "WallR", new Vector2(halfW + 0.5f, 0f), new Vector2(1f, layout.Height + 2f));
        Terrain(parent, "WallT", new Vector2(0f, halfH + 0.5f), new Vector2(layout.Length, 1f));
        Terrain(parent, "WallB", new Vector2(0f, -halfH - 0.5f), new Vector2(layout.Length, 1f));
        foreach (var (center, size) in layout.Blocks) Terrain(parent, "Block", center, size);
    }

    // 지형(벽·기둥): 크기를 스케일이 아니라 충돌·타일 크기로 지정(타일 그림이 늘어나지 않게)
    static void Terrain(Transform parent, string name, Vector2 pos, Vector2 size)
    {
        var tile = AssetLibrary.LoadSprite("tile_wall_ch1");
        Sized(parent, name, pos, size, tile ? tile : Square, tile ? Color.white : GroundColor);
    }

    GameObject Sized(string name, Vector2 pos, Vector2 size, Sprite sprite, Color color) =>
        Sized(room, name, pos, size, sprite, color);

    static GameObject Sized(Transform parent, string name, Vector2 pos, Vector2 size, Sprite sprite, Color color,
        bool collider = true)
    {
        var go = new GameObject(name);
        go.transform.SetParent(parent);
        go.transform.position = pos;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = sprite;
        sr.color = color;
        sr.drawMode = SpriteDrawMode.Tiled;
        sr.size = size;
        if (collider) go.AddComponent<BoxCollider2D>().size = size;
        return go;
    }

    static void Shuffle<T>(List<T> list)
    {
        for (int i = list.Count - 1; i > 0; i--)
        {
            int j = Random.Range(0, i + 1);
            (list[i], list[j]) = (list[j], list[i]);
        }
    }
}
