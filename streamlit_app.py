import streamlit as st
import pandas as pd
import pickle
import numpy as np
import plotly.express as px
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

# 1. Konfigurasi Halaman & CSS
st.set_page_config(page_title="Analisis Sentimen", layout="wide")

# 2. Load Data & Model (Pastikan file ada di folder yang sama)
@st.cache_resource
def load_assets():
    model = load_model("gru_model.keras")
    with open("tokenizer.pkl", "rb") as f: tokenizer = pickle.load(f)
    with open("label_encoder.pkl", "rb") as f: label_encoder = pickle.load(f)
    return model, tokenizer, label_encoder

@st.cache_data
def load_data():
    return pd.read_excel("tokopedia-product-reviews-2019.xlsx")

model, tokenizer, label_encoder = load_assets()
df = load_data()

# 3. Sidebar Navigasi
st.sidebar.title("🛍️ Menu Navigasi")
menu = st.sidebar.radio("Pilih Halaman:", ["🏠 Home", "📊 Dashboard", "🔍 Prediksi"])

# 4. Logika Pindah Halaman
if menu == "🏠 Home":
    st.title("Analisis Sentimen Ulasan Tokopedia")
    st.metric("Total Data Ulasan", f"{len(df):,}")
    st.dataframe(df.head())

elif menu == "📊 Dashboard":
    st.title("📊 Visualisasi Data")
    
    # Kategori Sentimen
    def categorize(rating):
        if rating >= 4: return 'Positif'
        elif rating == 3: return 'Netral'
        else: return 'Negatif'
    df['kategori_sentimen'] = df['rating'].apply(categorize)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Distribusi Sentimen")
        fig = px.pie(df, names='kategori_sentimen', hole=0.4, 
                     color_discrete_sequence=['#10b981', '#f59e0b', '#ef4444'])
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.subheader("WordCloud")
        text = " ".join(review for review in df['text'].astype(str))
        wc = WordCloud(width=800, height=400, background_color='black').generate(text)
        fig, ax = plt.subplots()
        ax.imshow(wc, interpolation='bilinear')
        ax.axis('off')
        st.pyplot(fig)

elif menu == "🔍 Prediksi":

    st.title("🔍 Prediksi Sentimen")

    ulasan = st.text_area(
        "Masukkan Ulasan",
        placeholder="Contoh: Barangnya bagus sekali..."
    )

    if st.button("🔍 Analisis Sentimen", use_container_width=True):

        if ulasan.strip() == "":
            st.warning("Masukkan ulasan terlebih dahulu.")
            st.stop()

        # preprocessing
        sequence = tokenizer.texts_to_sequences([ulasan])
        padded = pad_sequences(sequence, maxlen=100)

        # prediksi
        prob = model.predict(padded, verbose=0)[0]

        # label
        idx = np.argmax(prob)
        hasil = label_encoder.inverse_transform([idx])[0]

        confidence = prob[idx] * 100

        # tampilkan badge
        if hasil.lower() == "positif":
            st.success(f"😊 Sentimen : **{hasil.upper()}**")

        elif hasil.lower() == "netral":
            st.warning(f"😐 Sentimen : **{hasil.upper()}**")

        else:
            st.error(f"😠 Sentimen : **{hasil.upper()}**")

        st.metric(
            "Confidence",
            f"{confidence:.2f}%"
        )

        st.divider()

        st.subheader("Probabilitas Semua Kelas")

        df_prob = pd.DataFrame({
            "Sentimen": label_encoder.classes_,
            "Probabilitas": prob
        })

        st.dataframe(df_prob, use_container_width=True)

        fig = px.bar(
            df_prob,
            x="Sentimen",
            y="Probabilitas",
            color="Sentimen",
            text_auto=".2%"
        )

        st.plotly_chart(fig, use_container_width=True)