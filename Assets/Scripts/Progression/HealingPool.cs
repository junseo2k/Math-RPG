using System;
using System.Collections.Generic;
using UnityEngine;

[RequireComponent(typeof(BoxCollider2D))]
public class HealingPool : MonoBehaviour
{
    BoxCollider2D area;
    Collider2D playerCollider;
    Health health;
    IReadOnlyList<PatrolEnemy> enemies;
    double pendingHeal;

    public void Initialize(Health playerHealth, Collider2D playerShape, IReadOnlyList<PatrolEnemy> roomEnemies)
    {
        area = GetComponent<BoxCollider2D>();
        health = playerHealth;
        playerCollider = playerShape;
        enemies = roomEnemies;
        Open();
    }

    public void Open()
    {
        pendingHeal = 0;
        area.isTrigger = true;
    }

    public void Close()
    {
        if (!area.isTrigger) return;
        pendingHeal = 0;
        Physics2D.SyncTransforms();
        if (playerCollider && area.bounds.Intersects(playerCollider.bounds))
            MovePlayerOutside();
        area.isTrigger = false;
    }

    void FixedUpdate()
    {
        if (health && !TimeControl.IsStopped)
            Tick(Time.fixedDeltaTime, CombatBalance.Instance.poolHealPerSecond);
    }

    public void Tick(float dt, float healPerSecond)
    {
        if (!area.isTrigger || health.IsDead || health.Hp >= health.MaxHp ||
            !ContainsPlayerCenter())
        {
            pendingHeal = 0;
            return;
        }

        foreach (var enemy in enemies)
        {
            if (!enemy || !enemy.AwareOfPlayer) continue;
            pendingHeal = 0;
            return;
        }

        pendingHeal += (double)(healPerSecond * health.MaxHp) * dt;
        int whole = (int)(pendingHeal + 0.000001);
        if (whole <= 0) return;
        pendingHeal = Math.Max(0, pendingHeal - whole);
        health.Heal(whole);
    }

    bool ContainsPlayerCenter()
    {
        var bounds = area.bounds;
        var center = playerCollider.bounds.center;
        // A shared edge belongs to only one pool.
        return center.x >= bounds.min.x && center.x < bounds.max.x &&
            center.y >= bounds.min.y && center.y < bounds.max.y;
    }

    void MovePlayerOutside()
    {
        var pool = area.bounds;
        var player = playerCollider.bounds;
        Vector2 center = player.center;
        const float clearance = 0.05f;
        var candidates = new[]
        {
            new Vector2(pool.min.x - player.extents.x - clearance, center.y),
            new Vector2(pool.max.x + player.extents.x + clearance, center.y),
            new Vector2(center.x, pool.min.y - player.extents.y - clearance),
            new Vector2(center.x, pool.max.y + player.extents.y + clearance),
        };
        Array.Sort(candidates, (a, b) => (a - center).sqrMagnitude.CompareTo((b - center).sqrMagnitude));

        foreach (var candidate in candidates)
        {
            if (Blocked(candidate, player.size)) continue;
            Vector2 offset = candidate - center;
            var body = playerCollider.attachedRigidbody;
            if (body) body.position += offset;
            else playerCollider.transform.position += (Vector3)offset;
            return;
        }
    }

    static bool Blocked(Vector2 center, Vector2 size)
    {
        foreach (var hit in Physics2D.OverlapBoxAll(center, size, 0f))
            if (!hit.isTrigger && !hit.attachedRigidbody) return true;
        return false;
    }
}
