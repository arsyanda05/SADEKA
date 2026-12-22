from pathlib import Path
import sys

import matplotlib.pyplot as plt
import joblib
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = Path(__file__).resolve().parent
for path in [str(PROJECT_ROOT), str(SRC_ROOT)]:
    if path not in sys.path:
        sys.path.insert(0, path)

try:
    from preprocess import preprocess_text
except ModuleNotFoundError:
    from src.preprocess import preprocess_text


TEST_DATA_PATH = PROJECT_ROOT / "dataset" / "dataset_uji.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "model_intent_sadeka.pkl"


def load_dataset(path):
    data = pd.read_csv(path)
    required_columns = {"pertanyaan", "intent"}
    missing_columns = required_columns.difference(data.columns)
    if missing_columns:
        raise ValueError(
            f"{path} tidak memiliki kolom yang diperlukan: "
            f"{', '.join(sorted(missing_columns))}"
        )
    if data.empty:
        raise ValueError(f"{path} tidak berisi data.")
    return data


def main():
    test_data = load_dataset(TEST_DATA_PATH)
    model = joblib.load(MODEL_PATH)
    X_test = test_data["pertanyaan"].apply(preprocess_text)
    y_test = test_data["intent"]
    y_pred = model.predict(X_test)
    labels = model.classes_
    matrix = confusion_matrix(y_test, y_pred, labels=labels)

    from sklearn.metrics import accuracy_score, classification_report

    print("Jumlah data uji:", len(y_test))
    print("Jumlah prediksi:", len(y_pred))
    print("Jumlah data confusion matrix:", matrix.sum())
    print("Accuracy:", accuracy_score(y_test, y_pred))

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))

    fig, ax = plt.subplots(figsize=(14, 11))

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=labels,
    )
    display.plot(
        ax=ax,
        cmap="Blues",
        values_format="d",
        xticks_rotation=45,
        colorbar=True,
    )

    ax.set_title(
        "Confusion Matrix Asisten Data",
        fontsize=16,
        pad=20,
    )
    ax.set_xlabel("Predicted Label", fontsize=12)
    ax.set_ylabel("True Label", fontsize=12)

    plt.xticks(fontsize=9, ha="right")
    plt.yticks(fontsize=9)
    plt.tight_layout()
    matrix_path = SRC_ROOT / "confusion_matrix.png"
    plt.savefig(matrix_path, dpi=300, bbox_inches="tight")
    print(f"\nConfusion matrix disimpan di: {matrix_path}")
    plt.close(fig)


if __name__ == "__main__":
    main()
