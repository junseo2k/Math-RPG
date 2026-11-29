#if UNITY_EDITOR || COMBAT_LAB || COMBAT_VIEWER_CAPTURE
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.Reflection;
using UnityEngine;

public static class CombatLabPreset
{
    [Serializable]
    public class Change
    {
        public string path;
        public string before;
        public string after;
    }

    [Serializable]
    public class FileData
    {
        public int version = 1;
        public List<Change> changes = new();
    }

    public class Setting
    {
        public string Path;
        public string Tooltip;
        public object Target;
        public FieldInfo Field;
        public int Index = -1;
        public int Axis = -1;
        public Type Type => Axis >= 0 ? typeof(float)
            : Index >= 0 ? Target.GetType().GetElementType() : Field.FieldType;

        public string Value
        {
            get
            {
                object value = Index >= 0 ? ((Array)Target).GetValue(Index) : Field.GetValue(Target);
                if (Axis >= 0) value = ((Vector2)value)[Axis];
                return Convert.ToString(value, CultureInfo.InvariantCulture);
            }
        }

        public bool TryParse(string text, out object value)
        {
            value = null;
            if (Type == typeof(int) && int.TryParse(text, NumberStyles.Integer, CultureInfo.InvariantCulture, out int i))
                value = i;
            if (Type == typeof(float) && float.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out float f)
                && !float.IsNaN(f) && !float.IsInfinity(f))
                value = f;
            if (Type == typeof(bool) && bool.TryParse(text, out bool b))
                value = b;
            if (value == null) return false;
            if (Type == typeof(bool)) return true;
            float number = Convert.ToSingle(value, CultureInfo.InvariantCulture);
            var range = Field?.GetCustomAttribute<RangeAttribute>();
            var min = Field?.GetCustomAttribute<MinAttribute>();
            return (range == null || (number >= range.min && number <= range.max))
                && (min == null || number >= min.min);
        }

        public void Set(object value)
        {
            if (Axis >= 0)
            {
                var vector = (Vector2)Field.GetValue(Target);
                vector[Axis] = (float)value;
                Field.SetValue(Target, vector);
            }
            else if (Index >= 0) ((Array)Target).SetValue(value, Index);
            else Field.SetValue(Target, value);
        }
    }

    public static Dictionary<string, Setting> Collect(string prefix, object root)
    {
        var settings = new Dictionary<string, Setting>(StringComparer.Ordinal);
        Visit(prefix, root, settings);
        return settings;
    }

    static bool IsSetting(Type type) => type == typeof(float) || type == typeof(int) || type == typeof(bool);

    static void Visit(string path, object target, Dictionary<string, Setting> settings)
    {
        if (target == null) return;
        foreach (var field in target.GetType().GetFields(BindingFlags.Instance | BindingFlags.Public))
        {
            if (field.IsInitOnly || Attribute.IsDefined(field, typeof(NonSerializedAttribute))) continue;
            string key = path + "." + field.Name;
            object value = field.GetValue(target);
            if (IsSetting(field.FieldType))
            {
                settings.Add(key, new Setting { Path = key, Target = target, Field = field,
                    Tooltip = field.GetCustomAttribute<TooltipAttribute>()?.tooltip });
            }
            else if (field.FieldType == typeof(Vector2))
            {
                for (int axis = 0; axis < 2; axis++)
                {
                    string component = key + (axis == 0 ? ".x" : ".y");
                    settings.Add(component, new Setting { Path = component, Target = target, Field = field, Axis = axis,
                        Tooltip = field.GetCustomAttribute<TooltipAttribute>()?.tooltip });
                }
            }
            else if (value is IList list)
            {
                for (int i = 0; i < list.Count; i++)
                {
                    string itemKey = key + "[" + i + "]";
                    if (value is Array array && IsSetting(array.GetType().GetElementType()))
                        settings.Add(itemKey, new Setting { Path = itemKey, Target = array, Index = i });
                    else if (list[i] != null && list[i].GetType().IsClass && list[i] is not UnityEngine.Object)
                        Visit(itemKey, list[i], settings);
                }
            }
            else if (value != null && field.FieldType.IsClass && field.FieldType.IsSerializable
                && value is not string && value is not UnityEngine.Object)
            {
                Visit(key, value, settings);
            }
        }
    }

    public static List<(Setting setting, object value)> Validate(
        FileData file, Dictionary<string, Setting> settings, Dictionary<string, string> baseline = null)
    {
        if (file == null || file.version != 1 || file.changes == null)
            throw new FormatException("지원하지 않는 프리셋 형식입니다.");
        var changes = new List<(Setting, object)>();
        var seen = new HashSet<string>(StringComparer.Ordinal);
        foreach (var change in file.changes)
        {
            if (change == null || change.path == null || !seen.Add(change.path)
                || !settings.TryGetValue(change.path, out var setting)
                || !setting.TryParse(change.after, out var value))
                throw new FormatException("유효하지 않거나 중복된 설정: " + change?.path);
            string current = baseline == null ? setting.Value : baseline[change.path];
            if (change.before != current)
                throw new InvalidOperationException($"{change.path}: 기준값 {change.before}, 현재값 {current}. 최신 빌드에서 다시 저장하세요.");
            changes.Add((setting, value));
        }
        return changes;
    }
}
#endif
