from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
target_path = BASE_DIR / "data" / "processed" / "sleep_health_clean.csv"

df = pd.read_csv(target_path)

print("=== VALIDASI DATASET AKHIR ===")
print("Path file:", target_path)
print("Shape:", df.shape)
print("Total missing values:", int(df.isnull().sum().sum()))
print("Duplikat penuh:", int(df.duplicated().sum()))

print("\n-- BMI Category --")
print(df["BMI Category"].value_counts(dropna=False))

print("\n-- Sleep Disorder --")
print(df["Sleep Disorder"].value_counts(dropna=False))

print("\n-- Tipe Data Kolom --")
print(df.dtypes)

print("\n-- Ringkasan Numerik Utama --")
cols_num = [
    "Age",
    "Sleep Duration",
    "Quality of Sleep",
    "Stress Level",
    "Systolic_BP",
    "Diastolic_BP",
    "Heart Rate",
    "Daily Steps",
]
print(df[cols_num].describe().T[["min", "50%", "max"]])