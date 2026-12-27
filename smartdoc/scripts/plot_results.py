import csv
from pathlib import Path

import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parent.parent
RUN_DIR = PROJECT_DIR / "runs" / "document_segmentation_perspective"

with open(RUN_DIR / "results.csv", newline="", encoding="utf-8") as f:
    rows = [{k.strip(): v for k, v in r.items()} for r in csv.DictReader(f)]

losses = ["box_loss", "seg_loss", "cls_loss", "dfl_loss"]
metrics = ["precision", "recall", "mAP50", "mAP50-95"]
columns = (
    [f"train/{n}" for n in losses]
    + [f"metrics/{n}(B)" for n in metrics]
    + [f"val/{n}" for n in losses]
    + [f"metrics/{n}(M)" for n in metrics]
)

epochs = [int(r["epoch"]) for r in rows]
fig, axes = plt.subplots(2, 8, figsize=(24, 7))
for ax, name in zip(axes.flat, columns):
    ax.plot(epochs, [float(r[name]) for r in rows], marker=".")
    ax.set_title(name, fontsize=10)
    ax.set_xlabel("epoch")

fig.tight_layout()
output = RUN_DIR / "grafik_hasil.png"
fig.savefig(output, dpi=150)
print(f"Grafik tersimpan di: {output}")
plt.show()