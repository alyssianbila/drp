from pathlib import Path
import pandas as pd

# ==============================================================================
# TUJUAN DASHBOARD:
# Melihat kondisi durasi & kualitas tidur, tingkat stres, aktivitas fisik,
# serta perbandingan antar Sleep Disorder, Occupation, dan Kelompok Usia.
# ==============================================================================

BASE_DIR = Path(__file__).resolve().parent
INPUT_CSV = BASE_DIR / "data_bersih.csv"
OUTPUT_DIR = BASE_DIR / "output_analisis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------------------
# 1. PERSIAPAN DATA & 2. PEMETAAN KOLOM
# ------------------------------------------------------------------------------
df = pd.read_csv(INPUT_CSV)
df.columns = [c.strip() for c in df.columns]

# Pemetaan peran kolom pada data_bersih.csv:
# - Waktu     : (Tidak ada kolom tanggal di dataset ini; dipetakan ke Age/Kelompok_Usia)
# - Angka     : Sleep Duration, Quality of Sleep, Physical Activity Level,
#               Stress Level, Heart Rate, Daily Steps, Systolic_BP, Diastolic_BP
# - Kategori  : Gender, Occupation, BMI Category, Sleep Disorder, Blood Pressure
# - Identitas : Record_ID (dibuat otomatis karena dataset belum punya kolom ID)
df["Record_ID"] = [f"REC-{i + 1:03d}" for i in range(len(df))]

pemetaan_df = pd.DataFrame([
    {"peran": "Waktu / Rentang", "kolom": "Age (-> Kelompok_Usia)", "catatan": "Tidak ada kolom tanggal di CSV"},
    {"peran": "Angka", "kolom": "Sleep Duration, Quality of Sleep, Physical Activity Level, Stress Level, Heart Rate, Daily Steps, Systolic_BP, Diastolic_BP", "catatan": "Metrik numerik"},
    {"peran": "Kategori", "kolom": "Gender, Occupation, BMI Category, Sleep Disorder, Blood Pressure", "catatan": "Kolom pengelompokan"},
    {"peran": "Identitas", "kolom": "Record_ID", "catatan": "ID unik per responden (132 baris)"},
])
pemetaan_df.to_csv(OUTPUT_DIR / "01_pemetaan_kolom.csv", index=False)

# ------------------------------------------------------------------------------
# 3. KOLOM TURUNAN
# ------------------------------------------------------------------------------
df["Kelompok_Usia"] = pd.cut(
    df["Age"],
    bins=[20, 29, 39, 49, 65],
    labels=["20-29", "30-39", "40-49", "50+"],
    right=True,
)
df.to_csv(OUTPUT_DIR / "02_data_dengan_turunan.csv", index=False)

# ------------------------------------------------------------------------------
# 4. PERHITUNGAN KPI (5 KPI UTAMA)
# ------------------------------------------------------------------------------
total_responden = len(df)
rata_durasi_tidur = round(df["Sleep Duration"].mean(), 2)
rata_kualitas_tidur = round(df["Quality of Sleep"].mean(), 2)
rata_stres = round(df["Stress Level"].mean(), 2)
rata_langkah = round(df["Daily Steps"].mean(), 0)

kpi_df = pd.DataFrame([
    {"kpi": "Total Responden", "nilai": total_responden},
    {"kpi": "Rata-rata Durasi Tidur (jam)", "nilai": rata_durasi_tidur},
    {"kpi": "Rata-rata Kualitas Tidur (1-10)", "nilai": rata_kualitas_tidur},
    {"kpi": "Rata-rata Tingkat Stres (1-10)", "nilai": rata_stres},
    {"kpi": "Rata-rata Langkah Harian", "nilai": rata_langkah},
])
kpi_df.to_csv(OUTPUT_DIR / "03_kpi_ringkasan.csv", index=False)

# ------------------------------------------------------------------------------
# 5. PENGELOMPOKAN (GROUPING) PER KATEGORI
# ------------------------------------------------------------------------------
grouping_disorder = (
    df.groupby("Sleep Disorder", as_index=False)
    .agg(
        jumlah_responden=("Record_ID", "count"),
        total_sleep_duration=("Sleep Duration", "sum"),
        rata_rata_sleep_duration=("Sleep Duration", "mean"),
        rata_rata_stress=("Stress Level", "mean"),
        rata_rata_daily_steps=("Daily Steps", "mean"),
    )
    .sort_values(by="jumlah_responden", ascending=False)
)
grouping_disorder["porsi_responden_persen"] = (
    grouping_disorder["jumlah_responden"] / total_responden * 100
).round(2)
grouping_disorder[["total_sleep_duration", "rata_rata_sleep_duration", "rata_rata_stress", "rata_rata_daily_steps"]] = (
    grouping_disorder[["total_sleep_duration", "rata_rata_sleep_duration", "rata_rata_stress", "rata_rata_daily_steps"]].round(2)
)
grouping_disorder.to_csv(OUTPUT_DIR / "04_grouping_sleep_disorder.csv", index=False)

grouping_occupation = (
    df.groupby("Occupation", as_index=False)
    .agg(
        jumlah_responden=("Record_ID", "count"),
        total_sleep_duration=("Sleep Duration", "sum"),
        rata_rata_sleep_duration=("Sleep Duration", "mean"),
        rata_rata_stress=("Stress Level", "mean"),
        rata_rata_daily_steps=("Daily Steps", "mean"),
    )
    .sort_values(by="total_sleep_duration", ascending=False)
)
grouping_occupation["porsi_durasi_tidur_persen"] = (
    grouping_occupation["total_sleep_duration"] / df["Sleep Duration"].sum() * 100
).round(2)
grouping_occupation[["total_sleep_duration", "rata_rata_sleep_duration", "rata_rata_stress", "rata_rata_daily_steps"]] = (
    grouping_occupation[["total_sleep_duration", "rata_rata_sleep_duration", "rata_rata_stress", "rata_rata_daily_steps"]].round(2)
)
grouping_occupation.to_csv(OUTPUT_DIR / "05_grouping_occupation.csv", index=False)

# ------------------------------------------------------------------------------
# 6. ANALISIS TREN / PROGRESI ANTAR KELOMPOK USIA & PERINGKAT
# ------------------------------------------------------------------------------
tren_usia = (
    df.groupby("Kelompok_Usia", observed=False, as_index=False)
    .agg(
        jumlah_responden=("Record_ID", "count"),
        total_sleep_duration=("Sleep Duration", "sum"),
        rata_rata_sleep_duration=("Sleep Duration", "mean"),
        rata_rata_stress=("Stress Level", "mean"),
        rata_rata_daily_steps=("Daily Steps", "mean"),
    )
)
tren_usia["pertumbuhan_responden_persen"] = (
    tren_usia["jumlah_responden"].pct_change() * 100
).round(2)
tren_usia["pertumbuhan_rata_durasi_tidur_persen"] = (
    tren_usia["rata_rata_sleep_duration"].pct_change() * 100
).round(2)
tren_usia[["total_sleep_duration", "rata_rata_sleep_duration", "rata_rata_stress", "rata_rata_daily_steps"]] = (
    tren_usia[["total_sleep_duration", "rata_rata_sleep_duration", "rata_rata_stress", "rata_rata_daily_steps"]].round(2)
)
tren_usia.to_csv(OUTPUT_DIR / "06_tren_kelompok_usia.csv", index=False)

# Periode / kelompok usia tertinggi dan nilai / porsi terbesar
kelompok_usia_tertinggi = tren_usia.sort_values(by="jumlah_responden", ascending=False).iloc[0]
occupation_tertinggi = grouping_occupation.iloc[0]
disorder_tertinggi = grouping_disorder.iloc[0]

ringkasan_tertinggi = pd.DataFrame([
    {
        "aspek": "Kelompok Usia Terbanyak",
        "item": str(kelompok_usia_tertinggi["Kelompok_Usia"]),
        "nilai_utama": int(kelompok_usia_tertinggi["jumlah_responden"]),
        "porsi_persen": round(int(kelompok_usia_tertinggi["jumlah_responden"]) / total_responden * 100, 2),
    },
    {
        "aspek": "Sleep Disorder Terbanyak",
        "item": disorder_tertinggi["Sleep Disorder"],
        "nilai_utama": int(disorder_tertinggi["jumlah_responden"]),
        "porsi_persen": disorder_tertinggi["porsi_responden_persen"],
    },
    {
        "aspek": "Occupation Total Durasi Tidur Terbesar",
        "item": occupation_tertinggi["Occupation"],
        "nilai_utama": occupation_tertinggi["total_sleep_duration"],
        "porsi_persen": occupation_tertinggi["porsi_durasi_tidur_persen"],
    },
])
ringkasan_tertinggi.to_csv(OUTPUT_DIR / "07_peringkat_dan_porsi_terbesar.csv", index=False)

print("Selesai! Semua file CSV tersimpan di:", OUTPUT_DIR)