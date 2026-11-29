using NUnit.Framework;
using UnityEditor;
using UnityEngine;

// pixelfx 시트 가져오기: JSON(왼쪽 위 원점) → Unity 스프라이트(왼쪽 아래 원점), 피벗, 실제 가져온 결과
public class PixelFxImportTests
{
    const string Json = @"{""frames"":[
        {""filename"":""a 0"",""frame"":{""x"":0,""y"":0,""w"":72,""h"":120}},
        {""filename"":""a 1"",""frame"":{""x"":72,""y"":0,""w"":72,""h"":120}},
        {""filename"":""a 2"",""frame"":{""x"":0,""y"":120,""w"":72,""h"":120}}],
      ""meta"":{""size"":{""w"":144,""h"":240},""pixelfx"":{""fps"":30,""loop"":true,""frames"":3,""frameSize"":[72,120],""pivot"":[36,94]}}}";

    [Test]
    public void TopLeftRowsFlipToBottomLeft()
    {
        var r = PixelFxImporter.Rects(Json, "a");
        Assert.AreEqual(new Rect(0, 120, 72, 120), r[0].rect);
        Assert.AreEqual(new Rect(72, 120, 72, 120), r[1].rect);
        Assert.AreEqual(new Rect(0, 0, 72, 120), r[2].rect);
        Assert.AreEqual("a_2", r[2].name);
    }

    [Test]
    public void PivotMeasuredFromFrameTop()
    {
        var p = PixelFxImporter.Rects(Json, "a")[0].pivot;
        Assert.AreEqual(0.5f, p.x, 1e-4f);
        Assert.AreEqual(1f - 94f / 120f, p.y, 1e-4f);
    }

    [Test]
    public void SameNameKeepsSameId()
    {
        Assert.AreEqual(PixelFxImporter.Rects(Json, "a")[1].spriteID, PixelFxImporter.Rects(Json, "a")[1].spriteID);
        Assert.AreNotEqual(PixelFxImporter.Rects(Json, "a")[0].spriteID, PixelFxImporter.Rects(Json, "a")[1].spriteID);
    }

    [Test]
    public void PlayerSpawnsFramesInOrderAndMissingIsNull()
    {
        Assert.IsNull(FxPlayer.Spawn("no_such_fx", Vector3.zero));
        var fx = FxPlayer.Spawn("fx_melee_sword_slash", Vector3.zero);
        if (!fx) Assert.Ignore("fx_melee_sword_slash 없음");
        try { Assert.AreEqual("fx_melee_sword_slash_0", fx.GetComponent<SpriteRenderer>().sprite.name); }
        finally { Object.DestroyImmediate(fx.gameObject); }
    }

    [Test]
    public void ImportedSheetsAreSlicedPerFrame()
    {
        foreach (var guid in AssetDatabase.FindAssets("t:Texture2D", new[] { PixelFxImporter.Folder }))
        {
            var path = AssetDatabase.GUIDToAssetPath(guid);
            var json = AssetDatabase.LoadAssetAtPath<TextAsset>(System.IO.Path.ChangeExtension(path, ".json"));
            if (!json) continue;
            var expected = JsonUtility.FromJson<PixelFxImporter.Sheet>(json.text).frames.Length;
            var importer = (TextureImporter)AssetImporter.GetAtPath(path);
            Assert.AreEqual(SpriteImportMode.Multiple, importer.spriteImportMode, path);
            Assert.AreEqual(FilterMode.Point, importer.filterMode, path);
            Assert.AreEqual(expected, AssetDatabase.LoadAllAssetsAtPath(path).Length - 1, path);
        }
    }
}
