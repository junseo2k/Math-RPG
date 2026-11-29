using System;
using UnityEngine;

public class RoomLayout
{
    public string Name;
    public float Length;
    public float Height;
    public (Vector2 center, Vector2 size)[] Blocks = Array.Empty<(Vector2, Vector2)>();
    public Vector2[] Spawns = Array.Empty<Vector2>();
    // 기둥은 2×2 충돌체. 물길과 마른 패치의 동작은 방 유형에 따라 결정한다.
    public (Vector2 center, Vector2 size)[] Water = Array.Empty<(Vector2, Vector2)>();
    // 얕은 물: 클리어 전까지 걸을 수 있음, 회복
    public (Vector2 center, Vector2 size)[] Pools = Array.Empty<(Vector2, Vector2)>();
    public (Vector2 center, Vector2 size)[] Dry = Array.Empty<(Vector2, Vector2)>();
    public Vector2[] Pillars = Array.Empty<Vector2>();

    public bool WalkableWater;
    public Vector2? EntranceOverride, ExitOverride, PassageOverride;
    public Vector2 BossSpawn = new(6f, 0f);
    public Vector2 Entrance => EntranceOverride ?? new Vector2(-Length / 2f + 2f, 0f);
    public Vector2 Passage => PassageOverride ?? RoomLayoutPrefab.DefaultPassage(this);
    public Vector2 ExitPos => ExitOverride ?? new Vector2(Length / 2f - 1.5f, 0f);
}

// 좌표 기준: 방 중심 = (0, 0), 탑다운. 규칙: Docs/SliceA/NormalRoom.md 1-3
public static class RoomLayouts
{
    // 시작 지점·보스 방. 보스 이동 범위(±8.5, ±5)와 맞춤
    public static readonly RoomLayout Arena = new() { Name = "Arena", Length = 20f, Height = 12f };

    public static readonly RoomLayout BranchingArena = new()
    {
        Name = "BranchingArena",
        WalkableWater = true,
        Length = 20f,
        Height = 18f,
        Blocks = new (Vector2, Vector2)[] { (new(-8f, 8f), new(4f, 2f)), (new(8f, -8f), new(4f, 2f)) },
        // Each outer region covers 94 units, with 8 occupied by its wall. The center covers 172.
        Water = new (Vector2, Vector2)[]
        {
            (new(-8f, -7f), new(4f, 4f)), (new(-7.5f, 0f), new(5f, 10f)), (new(-6.5f, 7f), new(7f, 4f)),
        },
        Dry = new (Vector2, Vector2)[]
        {
            (new(6.5f, -7f), new(7f, 4f)), (new(7.5f, 0f), new(5f, 10f)), (new(8f, 7f), new(4f, 4f)),
        },
    };

    public static readonly RoomLayout[] Normal =
    {
        new()
        {
            Name = "A_Empty",
            Pools = new (Vector2, Vector2)[] { (new Vector2(-8f, 6f), new Vector2(6f, 4f)) },
            Length = 32f,
            Height = 20f,
            Spawns = new Vector2[] { new(0f, 0f), new(4f, 5f), new(4f, -5f), new(9f, 2f), new(12f, -6f), new(12f, 6f) },
            Dry = new (Vector2, Vector2)[] { (new Vector2(-7f, -4f), new Vector2(5f, 4f)), (new Vector2(8f, 6f), new Vector2(4f, 3f)) },
        },
        new()
        {
            Name = "B_Pillars",
            Pools = new (Vector2, Vector2)[] { (new Vector2(-10f, -6f), new Vector2(4f, 6f)) },
            Length = 36f,
            Height = 22f,
            Pillars = new Vector2[] { new(-4f, 4f), new(-4f, -4f), new(6f, 4f), new(6f, -4f) },
            Dry = new (Vector2, Vector2)[] { (new Vector2(1f, 5f), new Vector2(4f, 5f)) },
            Spawns = new Vector2[] { new(-1f, 0f), new(1f, 7f), new(1f, -7f), new(6f, 0f), new(11f, 5f), new(11f, -5f), new(14f, 0f), new(14f, 8f) },
        },
        new()
        {
            Name = "C_CenterWall",
            Pools = new (Vector2, Vector2)[]
            {
                (new Vector2(-9f, -6f), new Vector2(4f, 4f)),
                (new Vector2(2f, 5f), new Vector2(2f, 6f)),
            },
            Length = 34f,
            Height = 22f,
            Water = new (Vector2, Vector2)[] { (new Vector2(2f, 0f), new Vector2(1f, 12f)) },
            Dry = new (Vector2, Vector2)[] { (new Vector2(-8f, 5f), new Vector2(4f, 4f)), (new Vector2(9f, -5f), new Vector2(5f, 3f)) },
            Spawns = new Vector2[] { new(-1f, 8f), new(-1f, -8f), new(6f, 0f), new(9f, 6f), new(9f, -6f), new(13f, 0f) },
        },
    };

    public static readonly RoomLayout[] AqueductNormal =
    {
        new()
        {
            Name = "A_CentralDivider",
            Length = 32f,
            Height = 20f,
            Blocks = new (Vector2, Vector2)[] { (new(0f, 0f), new(10f, 4f)) },
            Pools = new (Vector2, Vector2)[] { (new(-5f, 6f), new(10f, 4f)) },
            Dry = new (Vector2, Vector2)[] { (new(4f, -5f), new(12f, 4f)) },
            Spawns = new Vector2[] { new(0f, 5f), new(4f, 5f), new(4f, -5f), new(9f, 2f), new(12f, -6f), new(12f, 6f) },
        },
        new()
        {
            Name = "B_StaggeredPillars",
            Length = 36f,
            Height = 22f,
            Pillars = new Vector2[] { new(-4f, 2.5f), new(-4f, -2.5f), new(6f, 4f), new(6f, -1f) },
            Pools = new (Vector2, Vector2)[] { (new(-9f, -6f), new(8f, 4f)) },
            Dry = new (Vector2, Vector2)[] { (new(1f, 5f), new(4f, 6f)), (new(10f, -5f), new(6f, 4f)) },
            Spawns = new Vector2[] { new(-1f, 0f), new(1f, 7f), new(1f, -7f), new(7f, 1f), new(11f, 5f), new(11f, -5f), new(14f, 0f), new(14f, 8f) },
        },
        new()
        {
            Name = "C_BentChannel",
            Length = 34f,
            Height = 22f,
            Blocks = new (Vector2, Vector2)[] { (new(0f, 7.5f), new(6f, 3f)) },
            Pools = new (Vector2, Vector2)[]
            {
                (new(-9f, -6f), new(4f, 4f)),
                (new(2f, -1f), new(4f, 10f)),
                (new(5f, 2f), new(2f, 4f)),
                (new(7f, 5f), new(2f, 6f)),
            },
            Dry = new (Vector2, Vector2)[] { (new(-8f, 5f), new(6f, 4f)), (new(9f, -6f), new(6f, 4f)) },
            Spawns = new Vector2[] { new(-2f, 4f), new(-1f, -8f), new(9f, 0f), new(9f, 6f), new(9f, -6f), new(13f, 0f) },
        },
    };
}
