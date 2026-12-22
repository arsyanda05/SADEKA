from pathlib import Path
import sys

import pandas as pd
import joblib
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    ConfusionMatrixDisplay,
    confusion_matrix,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = Path(__file__).resolve().parent
for path in [str(PROJECT_ROOT), str(SRC_ROOT)]:
    if path not in sys.path:
        sys.path.insert(0, path)

try:
    from preprocess import preprocess_text
except ModuleNotFoundError:
    from src.preprocess import preprocess_text






DATASET_PATH = PROJECT_ROOT / "dataset" / "dataset_intent_sadeka.csv"
TEST_DATASET_PATH = PROJECT_ROOT / "dataset" / "dataset_uji.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "model_intent_sadeka.pkl"

MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATASET_PATH)

print("=== DATASET ===")
print(f"Jumlah data : {len(df)}")
print(f"Jumlah intent : {df['intent'].nunique()}")

print("\nDistribusi data:")
print(df["intent"].value_counts())






df["pertanyaan_proses"] = df["pertanyaan"].apply(
    preprocess_text
)

X = df["pertanyaan_proses"]
y = df["intent"]






model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True
        )
    ),

    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            random_state=42
        )
    )
])











min_class_count = y.value_counts().min()
n_splits = min(5, min_class_count)

print(f"\n=== CROSS VALIDATION ({n_splits}-fold) ===")

if n_splits >= 2:
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X, y, cv=skf, scoring="accuracy")

    print(f"Akurasi tiap fold : {np.round(cv_scores, 4)}")
    print(f"Rata-rata akurasi : {cv_scores.mean():.4f}")
    print(f"Standar deviasi   : {cv_scores.std():.4f}")
else:
    print("Dilewati: ada kelas dengan jumlah contoh < 2, cross-validation "
          "tidak bisa dilakukan dengan stratifikasi. Tambah data untuk "
          "kelas tersebut.")






model.fit(X, y)
print("Training selesai.")

joblib.dump(model, MODEL_PATH)

print("\n=== MODEL ===")
print("Model berhasil disimpan di:")
print(MODEL_PATH)





test_df = pd.read_csv(TEST_DATASET_PATH)
required_columns = {"pertanyaan", "intent"}
missing_columns = required_columns.difference(test_df.columns)
if missing_columns:
    raise ValueError(
        f"{TEST_DATASET_PATH} tidak memiliki kolom yang diperlukan: "
        f"{', '.join(sorted(missing_columns))}"
    )
if test_df.empty:
    raise ValueError(f"{TEST_DATASET_PATH} tidak berisi data.")

X_test = test_df["pertanyaan"].apply(preprocess_text)
y_test = test_df["intent"]

print("\n=== EVALUASI DATA UJI TERPISAH ===")
print(f"Data latih final : {len(X)}")
print(f"Data uji         : {len(X_test)}")

saved_model = joblib.load(MODEL_PATH)
y_pred = saved_model.predict(X_test)

hasil_prediksi = pd.DataFrame({
    "Pertanyaan": test_df["pertanyaan"].reset_index(drop=True),
    "Ground Truth": y_test.reset_index(drop=True),
    "Predicted Intent": y_pred,
})
hasil_prediksi["Hasil"] = (
    hasil_prediksi["Ground Truth"] == hasil_prediksi["Predicted Intent"]
).map({True: "Benar", False: "Salah"})

print("\n=== HASIL PREDIKSI ===")
print(hasil_prediksi.to_string(index=False))

accuracy = accuracy_score(y_test, y_pred)
print("\n=== HASIL EVALUASI DATA UJI ===")
print(f"Accuracy : {accuracy:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

labels = saved_model.classes_
matrix = confusion_matrix(y_test, y_pred, labels=labels)

print("\nJumlah data confusion matrix:", int(matrix.sum()))

fig, ax = plt.subplots(figsize=(14, 11))
ConfusionMatrixDisplay(
    confusion_matrix=matrix,
    display_labels=labels,
).plot(
    ax=ax,
    cmap="Blues",
    values_format="d",
    xticks_rotation=45,
    colorbar=True,
)
ax.set_title("Confusion Matrix Asisten Data", fontsize=16, pad=20)
ax.set_xlabel("Predicted Label", fontsize=12)
ax.set_ylabel("True Label", fontsize=12)
plt.xticks(fontsize=9, ha="right")
plt.yticks(fontsize=9)
plt.tight_layout()

matrix_path = SRC_ROOT / "confusion_matrix.png"
plt.savefig(matrix_path, dpi=300, bbox_inches="tight")
print(f"\nConfusion matrix disimpan di: {matrix_path}")
plt.close(fig)

proba = saved_model.predict_proba(X_test)
max_proba = proba.max(axis=1)
benar = y_pred == y_test.values

print("\n=== DISTRIBUSI CONFIDENCE (data uji terpisah) ===")
print(f"Confidence rata-rata saat BENAR : {max_proba[benar].mean():.3f}")
if (~benar).sum() > 0:
    print(f"Confidence rata-rata saat SALAH : {max_proba[~benar].mean():.3f}")
