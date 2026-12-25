from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dashboard Proyek UAS", layout="wide")
st.title("Dashboard Analisis Data Tidur & Gaya Hidup")
st.caption("Sumber: analisis_proyek/data_bersih.csv (file tugas lama tidak diubah)")

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "analisis_proyek" / "data_bersih.csv"


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


if not DATA_PATH.exists():
    st.error(f"File tidak ditemukan: {DATA_PATH}")
    st.stop()

df = load_data(DATA_PATH)
df_filtered = df.copy()

kolom_kategori = df.select_dtypes(include=["object", "string", "category"]).columns.tolist()
kolom_angka = df.select_dtypes(include="number").columns.tolist()

# Filter interaktif
st.sidebar.header("Filter Interaktif")
for col in kolom_kategori[:3]:
    opsi = sorted(df[col].dropna().astype(str).unique().tolist())
    pilihan = st.sidebar.multiselect(col, options=opsi, default=opsi)
    if pilihan:
        df_filtered = df_filtered[df_filtered[col].astype(str).isin(pilihan)]

if kolom_angka:
    col_slider = kolom_angka[0]
    min_val, max_val = float(df[col_slider].min()), float(df[col_slider].max())
    if min_val < max_val:
        rentang = st.sidebar.slider(
            f"Rentang {col_slider}", min_val, max_val, (min_val, max_val)
        )
        df_filtered = df_filtered[df_filtered[col_slider].between(rentang[0], rentang[1])]

# KPI dinamis
st.subheader("KPI Utama")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Jumlah Data", f"{len(df_filtered):,}")
k2.metric("Jumlah Kolom", f"{df_filtered.shape[1]}")
for idx, col in enumerate(kolom_angka[:2]):
    target = k3 if idx == 0 else k4
    val = df_filtered[col].mean() if len(df_filtered) > 0 else 0
    target.metric(f"Rata-rata {col}", f"{val:.2f}")

# Visualisasi berbasis pertanyaan & pivot table
st.subheader("Analisis Berbasis Pertanyaan")
if len(df_filtered) > 0 and kolom_kategori and kolom_angka:
    idx_col = st.selectbox("Kelompokkan berdasarkan", kolom_kategori, index=0)
    val_col = st.selectbox("Metrik (rata-rata)", kolom_angka, index=0)

    pivot_1 = (
        pd.pivot_table(df_filtered, values=val_col, index=idx_col, aggfunc="mean")
        .sort_values(val_col, ascending=False)
    )
    st.markdown(
        f"**Pertanyaan 1:** Kelompok `{idx_col}` mana yang punya rata-rata `{val_col}` tertinggi dan terendah?"
    )
    st.dataframe(pivot_1.round(2), use_container_width=True)

    fig, ax = plt.subplots(figsize=(8, 4))
    pivot_1[val_col].plot(kind="bar", ax=ax)
    ax.set_ylabel(f"Rata-rata {val_col}")
    ax.set_xlabel(idx_col)
    ax.set_title(f"Rata-rata {val_col} per {idx_col}")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    if len(kolom_kategori) >= 2:
        col_2 = kolom_kategori[1]
        pivot_2 = pd.pivot_table(
            df_filtered, values=val_col, index=idx_col, columns=col_2, aggfunc="mean"
        )
        st.markdown(
            f"**Pertanyaan 2:** Bagaimana perbandingan `{idx_col}` vs `{col_2}` terhadap `{val_col}`?"
        )
        st.dataframe(pivot_2.round(2), use_container_width=True)

    porsi = (
        df_filtered.groupby(idx_col)
        .size()
        .sort_values(ascending=False)
    )
    st.markdown(f"**Pertanyaan 3:** Kategori `{idx_col}` mana yang mendominasi jumlah data?")
    fig2, ax2 = plt.subplots(figsize=(8, 3.5))
    porsi.plot(kind="barh", ax=ax2)
    ax2.invert_yaxis()
    ax2.set_xlabel("Jumlah Data")
    ax2.set_title(f"Distribusi Jumlah Data per {idx_col}")
    plt.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)
else:
    st.warning("Data kosong setelah difilter atau kolom kategori/numerik tidak terdeteksi.")

# Dataset bersih
st.subheader("Dataset Bersih")
st.dataframe(df_filtered, use_container_width=True)