using System.Collections.Generic;
using System.Reflection;
using NUnit.Framework;
using UnityEngine;

public class HealingPoolTests
{
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;

    GameObject root;
    Health health;
    BoxCollider2D playerShape;
    BoxCollider2D area;
    HealingPool pool;
    List<PatrolEnemy> enemies;

    [SetUp]
    public void SetUp()
    {
        root = new GameObject("HealingPoolTests");
        var player = Child("Player");
        playerShape = player.AddComponent<BoxCollider2D>();
        player.AddComponent<Rigidbody2D>();
        health = player.AddComponent<Health>();
        health.Init(100, 0f);
        health.TakeHit(50, Vector2.zero);
        var water = Child("Water");
        area = water.AddComponent<BoxCollider2D>();
        area.size = Vector2.one * 3f;
        pool = water.AddComponent<HealingPool>();
        enemies = new List<PatrolEnemy>();
        pool.Initialize(health, playerShape, enemies);
        Physics2D.SyncTransforms();
    }

    [TearDown]
    public void TearDown() => Object.DestroyImmediate(root);

    [Test]
    public void HealsTwoPercentAfterOneSecondWithoutAwareness()
    {
        for (int i = 0; i < 50; i++) pool.Tick(0.02f, 0.02f);
        Assert.That(health.Hp, Is.EqualTo(52));
    }

    [Test]
    public void AttackingEnemyPreventsHealing()
    {
        var enemy = Child("Enemy").AddComponent<PatrolEnemy>();
        var attack = typeof(PatrolEnemy).GetField("attack", Private);
        attack.SetValue(enemy, System.Enum.Parse(attack.FieldType, "Recover"));
        enemies.Add(enemy);
        pool.Tick(1f, 0.02f);
        Assert.That(health.Hp, Is.EqualTo(50));
    }

    [Test]
    public void HealingCapsAtMaxHealth()
    {
        health.Heal(49);
        pool.Tick(1f, 0.02f);
        pool.Tick(1f, 0.02f);
        Assert.That(health.Hp, Is.EqualTo(100));
    }

    [Test]
    public void ClosingPoolMovesPlayerPastNearestUnblockedEdge()
    {
        playerShape.attachedRigidbody.position = new Vector2(-1f, 0.25f);
        var wall = Child("Wall").AddComponent<BoxCollider2D>();
        wall.transform.position = new Vector2(-2f, 0.25f);

        pool.Close();
        Physics2D.SyncTransforms();

        Assert.That(area.isTrigger, Is.False);
        Assert.That(playerShape.bounds.Intersects(area.bounds), Is.False);
        Assert.That(playerShape.attachedRigidbody.position.y, Is.EqualTo(2.05f).Within(0.001f));
    }

    [Test]
    public void RestoringUnclearedRoomReopensPool()
    {
        var manager = Child("RoomManager").AddComponent<RoomManager>();
        typeof(RoomManager).GetField("pools", Private).SetValue(manager, new[] { pool });
        var alive = typeof(RoomManager).GetField("alive", Private);
        alive.SetValue(manager, 1);
        var uncleared = manager.Capture();
        alive.SetValue(manager, 0);
        manager.Restore(manager.Capture());
        Assert.That(area.isTrigger, Is.False);

        manager.Restore(uncleared);
        Assert.That(area.isTrigger, Is.True);
    }

    [Test]
    public void AqueductWaterSlowsWalkingOnlyWhileInside()
    {
        var player = playerShape.gameObject.AddComponent<PlayerController>();
        var terrainSpeed = typeof(PlayerController).GetMethod("TerrainSpeed", Private);
        float SpeedAt(Vector2 position) => (float)terrainSpeed.Invoke(player, new object[] { position });

        foreach (var layout in RoomLayouts.AqueductNormal)
        {
            player.NormalTerrain = layout;
            Assert.That(SpeedAt(layout.Entrance), Is.EqualTo(1f));
            foreach (var (center, _) in layout.Pools)
                Assert.That(SpeedAt(center), Is.EqualTo(0.7f));
            Assert.That(SpeedAt(layout.ExitPos), Is.EqualTo(1f));
        }
    }

    GameObject Child(string name)
    {
        var child = new GameObject(name);
        child.transform.SetParent(root.transform);
        return child;
    }
}
