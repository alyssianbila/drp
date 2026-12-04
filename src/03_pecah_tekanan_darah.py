from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
input_path = BASE_DIR / "data" / "interim" / "02_bersih_kategori_nan.csv"
interim_out = BASE_DIR / "data" / "interim" / "03_pecah_tekanan_darah.csv"
final_out = BASE_DIR / "data" / "processed" / "sleep_health_clean.csv"

interim_out.parent.mkdir(parents=True, exist_ok=True)
final_out.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(input_path)

bp_parts = df["Blood Pressure"].str.split("/", expand=True)
df["Systolic_BP"] = bp_parts[0].astype(int)
df["Diastolic_BP"] = bp_parts[1].astype(int)

df.to_csv(interim_out, index=False)
df.to_csv(final_out, index=False)
print(f"[03] Tersimpan: {final_out} | Shape: {df.shape}")