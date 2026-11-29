using System;
using UnityEditor;
using UnityEngine;

public static class RoomPrefabMigration
{
    const string Folder = "Assets/Resources/RoomPrefabs";

    [MenuItem("Tools/Rooms/Generate Missing Prefabs")]
    public static void Generate()
    {
        if (!AssetDatabase.IsValidFolder(Folder))
            AssetDatabase.CreateFolder("Assets/Resources", "RoomPrefabs");

        GenerateBattle(RoomLayouts.Arena.Name, RoomLayouts.Arena);
        GenerateBattle("StartRoom", RoomLayouts.Arena);
        GenerateBattle(RoomLayouts.BranchingArena.Name, RoomLayouts.BranchingArena);
        GenerateBattle("DeferralArena", RoomLayouts.Arena);
        GenerateBattle("ReversalArena", RoomLayouts.Arena);
        foreach (var layout in RoomLayouts.Normal) GenerateBattle(layout.Name, layout);
        foreach (var layout in RoomLayouts.AqueductNormal) GenerateBattle(layout.Name, layout);
        SaveMissing(RoomLayoutPrefab.ShopName, BuildShop);
        Validate();
    }

    [MenuItem("Tools/Rooms/Validate Prefabs")]
    public static void Validate()
    {
        ValidateBattle(RoomLayouts.Arena.Name, RoomLayouts.Arena);
        ValidateBattle("StartRoom", RoomLayouts.Arena);
        ValidateBattle(RoomLayouts.BranchingArena.Name, RoomLayouts.BranchingArena);
        ValidateBattle("DeferralArena", RoomLayouts.Arena);
        ValidateBattle("ReversalArena", RoomLayouts.Arena);
        foreach (var layout in RoomLayouts.Normal) ValidateBattle(layout.Name, layout);
        foreach (var layout in RoomLayouts.AqueductNormal) ValidateBattle(layout.Name, layout);
        ValidateAsset(RoomLayoutPrefab.ShopName, asset =>
        {
            RoomLayoutPrefab.ReadShop(asset);
            foreach (var label in new[] { "Background", "Platform", "Merchant" })
            {
                var child = asset.transform.Find(label);
                var renderer = child ? child.GetComponent<SpriteRenderer>() : null;
                if (!renderer || !renderer.sprite)
                    Debug.LogWarning($"{asset.name}/{label} has no sprite reference.", asset);
            }
        });
    }

    static void ValidateBattle(string key, RoomLayout layout) =>
        ValidateAsset(key, asset => RoomLayoutPrefab.ReadBattle(asset, layout, key));

    static void ValidateAsset(string key, Action<GameObject> validate)
    {
        var path = $"{Folder}/{key}.prefab";
        var asset = AssetDatabase.LoadAssetAtPath<GameObject>(path);
        if (!asset)
        {
            Debug.LogWarning($"Missing room prefab: {path}");
            return;
        }

        try { validate(asset); }
        catch (InvalidOperationException error) { Debug.LogError($"{path}: {error.Message}", asset); }
    }

    static void GenerateBattle(string key, RoomLayout layout) => SaveMissing(key, root =>
    {
        var authoring = Marker(root, RoomLayoutPrefab.Authoring, Vector2.zero);
        Box(authoring, "Bounds", Vector2.zero, new Vector2(layout.Length, layout.Height));
        Marker(authoring, "Entrance", layout.Entrance);
        Marker(authoring, "Exit", layout.ExitPos);
        Marker(authoring, "ShopPassage", layout.Passage);
        Marker(authoring, "BossSpawn", layout.BossSpawn);
        Regions(authoring, "Blocks", layout.Blocks);
        Regions(authoring, "Water", layout.Water);
        Regions(authoring, "Pools", layout.Pools);
        Regions(authoring, "Dry", layout.Dry);
        Points(authoring, "Pillars", layout.Pillars);
        Points(authoring, "EnemySpawns", layout.Spawns);
    });

    static void BuildShop(Transform root)
    {
        var authoring = Marker(root, RoomLayoutPrefab.Authoring, Vector2.zero);
        var bounds = RoomLayoutPrefab.ShopWalkBounds;
        Box(authoring, "WalkBounds", bounds.center, bounds.size);
        Marker(authoring, "PlayerStart", RoomLayoutPrefab.ShopStart);
        Marker(authoring, "ReturnPortal", RoomLayoutPrefab.ShopReturn);
        ShopArt(root, "Background", "shop_cosmic_background", Vector2.zero, new Vector2(48f, 27f), -12);
        ShopArt(root, "Platform", "shop_cosmic_platform", new Vector2(0f, -3.8f), new Vector2(11f, 4f), -10);
        ShopArt(root, "Merchant", "shop_cosmic_merchant", new Vector2(-2.5f, -2.7f), new Vector2(2f, 3f), 0);
    }

    static void ShopArt(Transform root, string label, string resource, Vector2 offset, Vector2 size, int order)
    {
        if (Resources.Load<Sprite>("Art/" + resource))
            RoomManager.AddShopVisual(root, label, resource, offset, size, order);
        else
            Debug.LogWarning($"Assign the missing {label} sprite in SpaceShop: Art/{resource}.");
    }

    static void SaveMissing(string key, Action<Transform> build)
    {
        var path = $"{Folder}/{key}.prefab";
        if (AssetDatabase.LoadMainAssetAtPath(path)) return;
        var root = new GameObject(key);
        try
        {
            build(root.transform);
            if (!PrefabUtility.SaveAsPrefabAsset(root, path))
                throw new InvalidOperationException($"Could not save {path}.");
        }
        finally { UnityEngine.Object.DestroyImmediate(root); }
    }

    static Transform Marker(Transform parent, string name, Vector2 position)
    {
        var marker = new GameObject(name).transform;
        marker.SetParent(parent, false);
        marker.localPosition = position;
        return marker;
    }

    static void Box(Transform parent, string name, Vector2 center, Vector2 size)
    {
        var shape = Marker(parent, name, center).gameObject.AddComponent<BoxCollider2D>();
        shape.size = size;
        shape.enabled = false;
    }

    static void Regions(Transform parent, string name, (Vector2 center, Vector2 size)[] values)
    {
        var group = Marker(parent, name, Vector2.zero);
        for (int i = 0; i < values.Length; i++)
            Box(group, $"{name}_{i + 1}", values[i].center, values[i].size);
    }

    static void Points(Transform parent, string name, Vector2[] values)
    {
        var group = Marker(parent, name, Vector2.zero);
        for (int i = 0; i < values.Length; i++)
            Marker(group, $"{name}_{i + 1}", values[i]);
    }
}
