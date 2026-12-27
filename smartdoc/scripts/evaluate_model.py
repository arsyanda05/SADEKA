import sys
from pathlib import Path

from ultralytics import YOLO

PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = (
    PROJECT_DIR / "runs" / "document_segmentation_perspective" / "weights" / "best.pt"
)

if __name__ == "__main__":
    split = sys.argv[1] if len(sys.argv) > 1 else "val"
    metrics = YOLO(str(MODEL_PATH)).val(
        data=str(PROJECT_DIR / "configs" / "data.yaml"),
        split=split,
        imgsz=640,
        batch=4,
        device="cpu",
        plots=True,
        project=str(PROJECT_DIR / "runs"),
        name=f"evaluasi_{split}",
    )
    print(f"\nPrecision mask : {metrics.seg.mp:.4f}")
    print(f"Recall mask    : {metrics.seg.mr:.4f}")
    print(f"mAP50 mask     : {metrics.seg.map50:.4f}")
    print(f"mAP50-95 mask  : {metrics.seg.map:.4f}")
    print(f"Hasil tersimpan di: {metrics.save_dir}")