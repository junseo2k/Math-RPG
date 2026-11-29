"""Convert Unity capture frames into the offline viewer's GIFs and catalog."""
import json
from pathlib import Path

from PIL import Image

PROJECT = Path(__file__).resolve().parents[2]
FRAMES = PROJECT / "Build" / "CombatViewerCapture" / "frames"
DIST = Path(__file__).resolve().parent / "dist"


def main():
    if not (FRAMES / "finished").is_file():
        raise SystemExit("Unity capture is incomplete.")
    snapshot = json.loads((FRAMES / "catalog.json").read_text(encoding="utf-8-sig"))
    ids = [item["id"] for group in ("traits", "relics") for item in snapshot[group]]
    ids.extend(("HpCombo", "SunCombo"))
    media = DIST / "media"
    media.mkdir(exist_ok=True)
    snapshot["media"] = []
    for name in ids:
        for side in ("off", "on"):
            key = f"{name}-{side}"
            source = sorted((FRAMES / key).glob("*.png"))
            if name in {"DelayedRelease", "BrokenSundial", "LingeringSun"}:
                count = 100
            elif name in {"ReclaimedStrike", "PastAfterimage", "TimeRefund", "HistoryShard"}:
                count = 80
            else:
                count = 50
            if len(source) != count:
                raise SystemExit(f"{key}: expected {count} frames, found {len(source)}")
            frames = []
            for path in source:
                with Image.open(path) as frame:
                    frames.append(frame.convert("RGB").quantize(colors=128))
            frames[0].save(media / f"{key}.gif", save_all=True, append_images=frames[1:],
                           duration=[100] * (count - 1) + [850], loop=0, optimize=True, disposal=1)
            snapshot["media"].append(key)

    catalog = json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))
    (DIST / "catalog.js").write_text(f"window.combatCatalog = {catalog};\n", encoding="utf-8")


if __name__ == "__main__":
    main()
