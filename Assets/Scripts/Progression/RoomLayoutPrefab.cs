using System;
using UnityEngine;

public static class RoomLayoutPrefab
{
    public const string ResourceFolder = "RoomPrefabs/";
    public const string Authoring = "Authoring";
    public const string ShopName = "SpaceShop";
    public static readonly Vector2 ShopStart = new(0.5f, -3.7f);
    public static readonly Vector2 ShopReturn = new(4.4f, -4.3f);
    public static readonly Rect ShopWalkBounds = new(-5.2f, -5.1f, 10.4f, 2.8f);

    public static GameObject Load(string key) => Resources.Load<GameObject>(ResourceFolder + key);

    public static Vector2 DefaultPassage(RoomLayout layout) =>
        new(-layout.Length / 2f + 2.5f, 2.5f);

    public static RoomLayout ReadBattle(GameObject prefab, RoomLayout defaults, string key)
    {
        var root = prefab.transform;
        var bounds = Rectangle(root, Required(root, "Bounds"));
        if (bounds.center.sqrMagnitude > 0.0001f)
            throw new InvalidOperationException("Bounds must be centered on the prefab root.");

        var entrance = PointIn(bounds, root, "Entrance");
        var exit = PointIn(bounds, root, "Exit");
        var passage = PointIn(bounds, root, "ShopPassage");
        var boss = PointIn(bounds, root, "BossSpawn");
        var spawns = Points(root, "EnemySpawns");
        foreach (var spawn in spawns)
            if (!bounds.Contains(spawn)) throw new InvalidOperationException("EnemySpawns must be inside Bounds.");
        if (spawns.Length == 0 && defaults.Spawns.Length > 0)
            throw new InvalidOperationException("EnemySpawns requires at least one marker.");

        return new RoomLayout
        {
            Name = key,
            Length = bounds.width,
            Height = bounds.height,
            EntranceOverride = entrance,
            ExitOverride = exit,
            PassageOverride = passage,
            BossSpawn = boss,
            WalkableWater = defaults.WalkableWater,
            Blocks = Regions(root, "Blocks"),
            Water = Regions(root, "Water"),
            Pools = Regions(root, "Pools"),
            Dry = Regions(root, "Dry"),
            Pillars = Points(root, "Pillars"),
            Spawns = spawns,
        };
    }

    public static (Vector2 spawn, Vector2 portal, Rect bounds) ReadShop(GameObject prefab)
    {
        var root = prefab.transform;
        var bounds = Rectangle(root, Required(root, "WalkBounds"));
        return (PointIn(bounds, root, "PlayerStart"), PointIn(bounds, root, "ReturnPortal"), bounds);
    }

    static Transform Required(Transform root, string marker)
    {
        var result = root.Find(Authoring + "/" + marker);
        if (!result) throw new InvalidOperationException($"Missing {Authoring}/{marker}.");
        return result;
    }

    static Vector2 Point(Transform root, string name) => root.InverseTransformPoint(Required(root, name).position);

    static Vector2 PointIn(Rect bounds, Transform root, string name)
    {
        Vector2 point = Point(root, name);
        if (!bounds.Contains(point)) throw new InvalidOperationException($"{name} must be inside the room bounds.");
        return point;
    }

    static Vector2[] Points(Transform root, string name)
    {
        var group = Required(root, name);
        var positions = new Vector2[group.childCount];
        for (int i = 0; i < positions.Length; i++)
            positions[i] = root.InverseTransformPoint(group.GetChild(i).position);
        return positions;
    }

    static (Vector2 center, Vector2 size)[] Regions(Transform root, string name)
    {
        var group = Required(root, name);
        var regions = new (Vector2, Vector2)[group.childCount];
        for (int i = 0; i < regions.Length; i++)
        {
            var bounds = Rectangle(root, group.GetChild(i));
            regions[i] = (bounds.center, bounds.size);
        }
        return regions;
    }

    static Rect Rectangle(Transform root, Transform marker)
    {
        var box = marker.GetComponent<BoxCollider2D>();
        if (!box || Quaternion.Angle(root.rotation, marker.rotation) > 0.01f)
            throw new InvalidOperationException($"{marker.name} needs an unrotated BoxCollider2D.");
        Vector2 lower = root.InverseTransformPoint(marker.TransformPoint(box.offset - box.size / 2f));
        Vector2 upper = root.InverseTransformPoint(marker.TransformPoint(box.offset + box.size / 2f));
        Vector2 min = Vector2.Min(lower, upper);
        Vector2 max = Vector2.Max(lower, upper);
        if (Mathf.Min(max.x - min.x, max.y - min.y) <= 0.01f)
            throw new InvalidOperationException($"{marker.name} must have a positive size.");
        return Rect.MinMaxRect(min.x, min.y, max.x, max.y);
    }
}
