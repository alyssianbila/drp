from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
input_path = BASE_DIR / "data" / "interim" / "01_bersih_duplikat.csv"
output_path = BASE_DIR / "data" / "interim" / "02_bersih_kategori_nan.csv"

output_path.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(input_path)

df["Sleep Disorder"] = df["Sleep Disorder"].fillna("No Disorder")
df["BMI Category"] = df["BMI Category"].replace({"Normal Weight": "Normal"})

df.to_csv(output_path, index=False)
print(f"[02] Tersimpan: {output_path} | Shape: {df.shape}")