using NUnit.Framework;
using UnityEditor;
using UnityEngine;

// 방 프리팹 편집 미리보기: 저장된 프리팹에 미리보기가 섞이지 않고, 옮긴 마커가 게임이 읽는 값이 된다
public class RoomPrefabPreviewTests
{
    const string Folder = "Assets/Resources/RoomPrefabs/";

    [Test]
    public void SavedRoomPrefabsHaveNoPreview()
    {
        foreach (var guid in AssetDatabase.FindAssets("t:Prefab", new[] { Folder.TrimEnd('/') }))
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(guid));
            foreach (var t in prefab.GetComponentsInChildren<Transform>(true))
                Assert.AreNotEqual(RoomPrefabPreview.PreviewName, t.name, prefab.name);
            if (prefab.name != RoomLayoutPrefab.ShopName)
                Assert.AreEqual(0, prefab.GetComponentsInChildren<Renderer>(true).Length, prefab.name);
        }
    }

    [Test]
    public void MovedMarkerIsWhatTheGameReads()
    {
        var root = PrefabUtility.LoadPrefabContents(Folder + "A_CentralDivider.prefab");
        try
        {
            var entrance = root.transform.Find("Authoring/Entrance");
            entrance.localPosition = new Vector3(-12.5f, 1.5f, 0f);
            var layout = RoomLayoutPrefab.ReadBattle(root, RoomLayouts.AqueductNormal[0], "A_CentralDivider");
            Assert.AreEqual(new Vector2(-12.5f, 1.5f), layout.Entrance);
        }
        finally { PrefabUtility.UnloadPrefabContents(root); }
    }

    [Test]
    public void ShellMatchesLayoutSize()
    {
        var parent = new GameObject("shell").transform;
        try
        {
            var layout = new RoomLayout { Length = 20f, Height = 12f };
            RoomManager.BuildShell(parent, layout);
            var floor = parent.Find("Floor").GetComponent<SpriteRenderer>();
            Assert.AreEqual(new Vector2(20f, 12f), floor.size);
            Assert.IsNull(floor.GetComponent<Collider2D>());
            Assert.AreEqual(new Vector2(1f, 14f), parent.Find("WallL").GetComponent<BoxCollider2D>().size);
        }
        finally { Object.DestroyImmediate(parent.gameObject); }
    }
}
