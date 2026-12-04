# 🌊 EveryPDFing

**EveryPDFing**, deniz ve sahil renkleri temasında tasarlanmış, neşeli ve modern arayüzlü bir PDF dönüştürme ve birleştirme istasyonudur.

---

## 🏖️ Özellikler

1. **📄 PDF'i Word'e (.docx) Dönüştürme:**
   - `pdf2docx` altyapısı ile metinleri, tabloları ve biçimleri koruyarak Word belgesine çevirir.
2. **📑 PDF Birleştirme (Filo):**
   - `pypdf` / `PyPDF2` ile birden fazla PDF belgesini sırasıyla birleştirip tek bir dosya haline getirir. Sayfa sayılarını önceden listeler.
3. **🔄 Formatları PDF'e Dönüştürme:**
   - **Görseller (JPG, JPEG, PNG, WEBP):** `Pillow` ile resimleri yüksek kalitede tek bir PDF dosyasına çevirir.
   - **Word (.docx) Belgeleri:** `python-docx` ve `reportlab` ile harici MS Word lisansı veya LibreOffice bağımlılığı olmadan saf Python ile PDF üretir.
4. **🎨 Sahil ve Deniz Renk Paleti:**
   - Marina mavisi (`#0077b6`), Turkuaz (`#00b4d8`), Deniz köpüğü (`#e0f2fe`), Sahil kumu tonları ve modern gölgeler.
5. **😄 Denizci & Samimi Esprili Hitap:**
   - Kaptan köşkü bildirimleri, dalga animasyonları ve neşeli başarı mesajları!

---

## 🚀 Yerel Olarak Çalıştırma

Terminal veya komut satırında:

```bash
# 1. Gerekli kütüphaneleri yükleyin
pip install -r requirements.txt

# 2. Streamlit uygulamasını başlatın
streamlit run app.py
```

Tarayıcınızda otomatik olarak `http://localhost:8501` adresi açılacaktır.

---

## 🌐 Render'da Canlıya Alma (Deploy) Adımları

1. Bu proje dosyalarını bir **GitHub** deposuna yükleyin (Push edin).
2. [Render.com](https://render.com) paneline giriş yapın ve **New + > Web Service** seçeneğine tıklayın.
3. GitHub deponuzu bağlayın.
4. Ayarları şu şekilde doldurun:
   - **Name:** `everypdfing` (veya istediğiniz bir ad)
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
5. **Create Web Service** butonuna tıklayın. Birkaç dakika içinde uygulamanız canlıda olacaktır!

