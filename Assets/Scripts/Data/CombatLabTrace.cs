public static class CombatLabTrace
{
    [System.Diagnostics.Conditional("COMBAT_LAB")]
    public static void Record(string message)
    {
#if COMBAT_LAB
        CombatLab.Record(message);
#endif
    }
}
