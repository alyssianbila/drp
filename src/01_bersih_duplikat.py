from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
input_path = BASE_DIR / "data" / "raw" / "Sleep_health_and_lifestyle_dataset.csv"
output_path = BASE_DIR / "data" / "interim" / "01_bersih_duplikat.csv"

output_path.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(input_path)
df = df.drop_duplicates()

if "Person ID" in df.columns:
    df = df.drop(columns=["Person ID"])
    df = df.drop_duplicates()

df.to_csv(output_path, index=False)
print(f"[01] Tersimpan: {output_path} | Shape: {df.shape}")