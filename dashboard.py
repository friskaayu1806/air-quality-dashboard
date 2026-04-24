import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==============================
# LOAD DATA
# ==============================
df = pd.read_csv("main_data.csv")

# ==============================
# PREPROCESSING - SEASON
# ==============================
def get_season(month):
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Spring"
    elif month in [6, 7, 8]:
        return "Summer"
    else:
        return "Autumn"

df["season"] = df["month"].apply(get_season)

# ==============================
# TITLE
# ==============================
st.title("Dashboard Air Quality - Stasiun Tiantan (2013–2015)")

# ==============================
# SIDEBAR FILTER (INTERAKTIF FIX REVIEWER)
# ==============================
st.sidebar.header("Filter Data")

# Tahun filter
year_filter = st.sidebar.selectbox(
    "Pilih Tahun",
    sorted(df["year"].unique())
)

# Bulan filter (dynamic sesuai tahun biar tidak kosong)
month_filter = st.sidebar.multiselect(
    "Pilih Bulan",
    sorted(df[df["year"] == year_filter]["month"].unique()),
    default=sorted(df[df["year"] == year_filter]["month"].unique())
)

# APPLY FILTER
df_filtered = df[
    (df["year"] == year_filter) &
    (df["month"].isin(month_filter))
]

# CEK DATA KOSONG GLOBAL
if df_filtered.empty:
    st.warning("Tidak ada data untuk kombinasi filter yang dipilih. Silakan ubah filter.")
    st.stop()

# ==============================
# MENU ANALISIS
# ==============================
menu = st.sidebar.selectbox(
    "Pilih Analisis",
    ["Overview", "PM2.5 per Musim", "Hubungan WSPM vs PM2.5"]
)

# ==============================
# OVERVIEW
# ==============================
if menu == "Overview":
    st.subheader("Statistik Data (Setelah Filter)")
    st.write(df_filtered.describe())

    st.subheader("Preview Data")
    st.write(df_filtered.head())

# ==============================
# PERTANYAAN 1 - PM2.5 PER MUSIM
# ==============================
elif menu == "PM2.5 per Musim":
    st.subheader("Rata-rata PM2.5 Berdasarkan Musim")

    season_data = df_filtered.groupby("season")["PM2.5"].mean().dropna()

    # SAFE CHECK
    if season_data.empty:
        st.warning("Tidak ada data untuk musim pada filter ini.")
        st.stop()

    fig, ax = plt.subplots()
    season_data.plot(kind="bar", ax=ax)

    ax.set_xlabel("Musim")
    ax.set_ylabel("PM2.5")

    st.pyplot(fig)

    st.write("Rata-rata PM2.5 per musim:")
    st.write(season_data)

# ==============================
# PERTANYAAN 2 - WSPM vs PM2.5
# ==============================
elif menu == "Hubungan WSPM vs PM2.5":
    st.subheader("Hubungan Kecepatan Angin dan PM2.5")

    fig, ax = plt.subplots()
    sns.scatterplot(
        data=df_filtered,
        x="WSPM",
        y="PM2.5",
        alpha=0.3,
        ax=ax
    )

    ax.set_xlabel("Kecepatan Angin (WSPM)")
    ax.set_ylabel("PM2.5")

    st.pyplot(fig)

    corr = df_filtered["WSPM"].corr(df_filtered["PM2.5"])
    st.write("Korelasi WSPM vs PM2.5:", corr)