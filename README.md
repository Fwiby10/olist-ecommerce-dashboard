# 🛒 Olist E-Commerce Dashboard

Dashboard interaktif untuk menganalisis data **Olist E-Commerce Public Dataset**
mencakup segmentasi pelanggan berbasis RFM dan distribusi geografis keterlambatan pengiriman di Brazil.

---

## 📁 Struktur Proyek

```
submission/
├── dashboard/
│   ├── dashboard.py          # Aplikasi Streamlit
│   ├── main_data_rfm.csv     # Data RFM per pelanggan
│   ├── main_data_geo.csv     # Data pengiriman per state
│   └── main_data_monthly.csv # Data revenue bulanan
├── data/
│   └── (file CSV dataset asli Olist)
├── notebook.ipynb            # Notebook analisis lengkap
├── README.md
├── requirements.txt
└── url.txt                   # URL dashboard (Streamlit Cloud)
```

---

## 🚀 Cara Menjalankan Dashboard (Local)

### 1. Clone / download proyek ini

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Jalankan dashboard

```bash
streamlit run dashboard/dashboard.py
```

### 4. Buka browser

Dashboard akan otomatis terbuka di `http://localhost:8501`

---

## 🌐 Live Demo

Lihat `url.txt` untuk link dashboard yang sudah di-deploy ke Streamlit Community Cloud.

---

## 📊 Fitur Dashboard

| Halaman | Konten |
|---|---|
| 📊 Overview | KPI utama, distribusi segmen, tren revenue bulanan |
| 👥 Segmentasi RFM | Tabel ringkasan, bar chart, boxplot per segmen |
| 🗺️ Distribusi Geografis | Peta interaktif Folium, top 10 late rate, volume order |

---

## 🔍 Pertanyaan Bisnis yang Dijawab

1. **Bagaimana profil segmentasi pelanggan Olist berdasarkan RFM Score selama periode 2017–2018, dan segmen mana yang paling berkontribusi terhadap total revenue?**

2. **Bagaimana distribusi keterlambatan pengiriman antar negara bagian di Brazil selama periode 2017–2018, dan state mana yang memiliki late delivery rate tertinggi?**

---

## 📦 Dataset

- **Sumber**: [Olist E-Commerce Public Dataset — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- **Periode**: 2017–2018
- **Jumlah pelanggan unik**: 93.082

---

## 👤 Author

- **Nama**: Fadhiil Wibysono  
- **Platform**: Dicoding Indonesia — Belajar Fundamental Analisis Data
