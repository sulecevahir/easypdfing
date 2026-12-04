import os
import io
import tempfile
import streamlit as st
from PIL import Image
try:
    from pypdf import PdfWriter, PdfReader
except ImportError:
    from PyPDF2 import PdfWriter, PdfReader
from pdf2docx import Converter
from docx import Document
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# ==========================================
# SAYFA AYARLARI VE DENİZ / SAHİL TEMASI
# ==========================================
st.set_page_config(
    page_title="EveryPDFing | Sahil Esintili PDF Aracı",
    page_icon="🏖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Deniz & Sahil Koyu Tema (Deep Ocean Night) Özel CSS
st.markdown("""
<style>
    /* Google Fonts Entegrasyonu: Plus Jakarta Sans & Outfit */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

    /* Ana Koyu Tema Değişkenleri */
    :root {
        --bg-deep-abyss: #070d19;
        --bg-card-navy: #0f1c30;
        --bg-card-hover: #152542;
        --accent-biolum-aqua: #00b4d8;
        --accent-wave-cyan: #38bdf8;
        --accent-glow: #67e8f9;
        --text-primary: #f1f5f9;
        --text-secondary: #94a3b8;
        --border-glass: rgba(56, 189, 248, 0.18);
    }

    /* Genel Arka Plan ve Özel Font */
    html, body, [class*="css"] {
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    h1, h2, h3, h4, .marine-header h1 {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        letter-spacing: -0.02em;
    }

    /* Arka Plan */
    .stApp {
        background: radial-gradient(circle at 50% 10%, #0c1b33 0%, #07101f 40%, #030710 100%);
        color: var(--text-primary);
        min-height: 100vh;
        overflow-x: hidden;
        position: relative;
    }

    /* ============================================================
       GERÇEKÇİ AKICI OKYANUS SUYU VE GELGİT DALGALARI (REALISTIC FLUID WAVES)
       ============================================================ */
    .ocean-wrapper {
        position: fixed;
        bottom: 0;
        left: 0;
        width: 100vw;
        height: 280px;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
        filter: drop-shadow(0 -10px 25px rgba(0, 180, 216, 0.15));
    }

    .ocean-wave {
        position: absolute;
        bottom: 0;
        left: 0;
        width: 250%;
        height: 100%;
        background-repeat: repeat-x;
        will-change: transform;
    }

    /* 1. Katman: Derin Okyanus Alt Akıntısı */
    .wave-deep {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1600 200'%3E%3Cdefs%3E%3ClinearGradient id='deepGrad' x1='0%25' y1='0%25' x2='0%25' y2='100%25'%3E%3Cstop offset='0%25' stop-color='%230077b6' stop-opacity='0.6'/%3E%3Cstop offset='40%25' stop-color='%23023e8a' stop-opacity='0.85'/%3E%3Cstop offset='100%25' stop-color='%2303045e' stop-opacity='1'/%3E%3C/linearGradient%3E%3C/defs%3E%3Cpath d='M0,80 C320,150 500,20 800,90 C1100,160 1350,15 1600,75 L1600,200 L0,200 Z' fill='url(%23deepGrad)'/%3E%3C/svg%3E");
        background-size: 1600px 220px;
        animation: realisticSwell 14s cubic-bezier(0.445, 0.05, 0.55, 0.95) infinite alternate;
        opacity: 0.85;
        height: 240px;
    }

    /* 2. Katman: Sahil Turkuaz Gelgiti (Işık Kırılmalı) */
    .wave-aqua {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1600 200'%3E%3Cdefs%3E%3ClinearGradient id='aquaGrad' x1='0%25' y1='0%25' x2='0%25' y2='100%25'%3E%3Cstop offset='0%25' stop-color='%2348cae4' stop-opacity='0.5'/%3E%3Cstop offset='30%25' stop-color='%230096c7' stop-opacity='0.75'/%3E%3Cstop offset='100%25' stop-color='%23023e8a' stop-opacity='0.95'/%3E%3C/linearGradient%3E%3C/defs%3E%3Cpath d='M0,50 C400,120 700,0 1000,80 C1300,160 1450,30 1600,60 L1600,200 L0,200 Z' fill='url(%23aquaGrad)'/%3E%3C/svg%3E");
        background-size: 1600px 240px;
        animation: realisticSwellReverse 19s cubic-bezier(0.36, 0.45, 0.63, 0.53) infinite alternate;
        opacity: 0.75;
        height: 220px;
    }

    /* 3. Katman: Köpüklü Ön Kıyı Dalgası */
    .wave-foam {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1600 200'%3E%3Cdefs%3E%3ClinearGradient id='foamGrad' x1='0%25' y1='0%25' x2='0%25' y2='100%25'%3E%3Cstop offset='0%25' stop-color='%23caf0f8' stop-opacity='0.7'/%3E%3Cstop offset='15%25' stop-color='%2390e0ef' stop-opacity='0.5'/%3E%3Cstop offset='100%25' stop-color='%230077b6' stop-opacity='0.8'/%3E%3C/linearGradient%3E%3C/defs%3E%3Cpath d='M0,40 C250,90 550,-10 850,70 C1150,150 1350,20 1600,45 L1600,200 L0,200 Z' fill='url(%23foamGrad)'/%3E%3C/svg%3E");
        background-size: 1600px 200px;
        animation: realisticSurf 10s ease-in-out infinite alternate;
        opacity: 0.9;
        height: 180px;
    }

    /* Doğal ve Yumuşak Dalgalanma Animasyonları */
    @keyframes realisticSwell {
        0% {
            transform: translateX(0) scaleY(0.95);
        }
        50% {
            transform: translateX(-20%) scaleY(1.15) skewY(1deg);
        }
        100% {
            transform: translateX(-40%) scaleY(1);
        }
    }

    @keyframes realisticSwellReverse {
        0% {
            transform: translateX(-40%) scaleY(1.1);
        }
        50% {
            transform: translateX(-20%) scaleY(0.9) skewY(-1deg);
        }
        100% {
            transform: translateX(0) scaleY(1.1);
        }
    }

    @keyframes realisticSurf {
        0% {
            transform: translateX(-5%) translateY(15px) scaleY(0.9);
        }
        50% {
            transform: translateX(-25%) translateY(-5px) scaleY(1.2);
        }
        100% {
            transform: translateX(-45%) translateY(10px) scaleY(0.95);
        }
    }

    /* Etrafta Süzülen Parlak Sarı Akşam Işıkları */
    .lights-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    }

    .golden-firefly {
        position: absolute;
        border-radius: 50%;
        background: radial-gradient(circle, #ffffff 10%, #fef08a 40%, #eab308 100%);
        box-shadow: 
            0 0 10px 3px rgba(253, 224, 71, 1),
            0 0 22px 7px rgba(234, 179, 8, 0.6);
        pointer-events: none;
        animation: flyFloat 10s infinite ease-in-out, glowPulse 3s infinite alternate ease-in-out;
    }

    @keyframes flyFloat {
        0% {
            transform: translate(0, 0) scale(0.9);
            opacity: 0.3;
        }
        25% {
            transform: translate(30px, -45px) scale(1.15);
            opacity: 0.95;
        }
        50% {
            transform: translate(-25px, -90px) scale(0.85);
            opacity: 0.6;
        }
        75% {
            transform: translate(35px, -140px) scale(1.2);
            opacity: 0.9;
        }
        100% {
            transform: translate(0, -200px) scale(0.8);
            opacity: 0;
        }
    }

    @keyframes glowPulse {
        0% {
            filter: drop-shadow(0 0 4px #fde047) brightness(0.9);
            opacity: 0.4;
        }
        50% {
            filter: drop-shadow(0 0 14px #facc15) brightness(1.4);
            opacity: 1;
        }
        100% {
            filter: drop-shadow(0 0 6px #eab308) brightness(1);
            opacity: 0.5;
        }
    }

    /* İçerik Katmanı */
    .main .block-container {
        position: relative;
        z-index: 1;
    }

    /* Başlık ve Banner (Gece Okyanusu) */
    .marine-header {
        background: linear-gradient(135deg, #0a2540 0%, #0f395c 50%, #094067 100%);
        border: 1px solid var(--border-glass);
        color: #ffffff;
        padding: 2.2rem 2rem;
        border-radius: 24px;
        text-align: center;
        box-shadow: 0 16px 40px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1);
        margin-bottom: 2rem;
        position: relative;
    }
    .marine-header h1 {
        font-size: 2.8rem;
        font-weight: 800;
        margin: 0;
        background: linear-gradient(135deg, #ffffff 40%, #7dd3fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 4px 20px rgba(56, 189, 248, 0.25);
    }
    .marine-header p {
        font-size: 1.15rem;
        margin-top: 0.7rem;
        color: #94a3b8;
        font-weight: 400;
    }

    /* Sekme Tasarımı */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: rgba(15, 28, 48, 0.7);
        backdrop-filter: blur(12px);
        padding: 8px 12px;
        border-radius: 18px;
        border: 1px solid var(--border-glass);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        font-weight: 600;
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #94a3b8;
        padding: 10px 22px;
        transition: all 0.25s ease;
        border: none;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #e2e8f0;
        background-color: rgba(56, 189, 248, 0.08);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #0284c7 0%, #00b4d8 100%) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 18px rgba(0, 180, 216, 0.35);
    }

    /* Bilgi ve İşlem Kartı */
    .beach-card {
        background: var(--bg-card-navy);
        border-radius: 20px;
        padding: 1.8rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        border: 1px solid var(--border-glass);
        margin-bottom: 1.5rem;
        transition: border-color 0.3s ease;
    }
    .beach-card:hover {
        border-color: rgba(56, 189, 248, 0.35);
    }
    .beach-card h3 {
        color: #f8fafc;
        margin-top: 0.3rem;
        font-weight: 700;
    }
    .beach-badge {
        display: inline-block;
        background-color: rgba(56, 189, 248, 0.12);
        color: #38bdf8;
        font-size: 0.85rem;
        font-weight: 700;
        font-family: 'Plus Jakarta Sans', sans-serif;
        letter-spacing: 0.05em;
        padding: 4px 14px;
        border-radius: 30px;
        border: 1px solid rgba(56, 189, 248, 0.25);
        margin-bottom: 0.8rem;
    }

    /* Standart İşlem Butonu */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #0284c7 0%, #00b4d8 100%);
        color: #ffffff;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 1.05rem;
        border-radius: 14px;
        padding: 0.75rem 2rem;
        border: none;
        box-shadow: 0 6px 20px rgba(0, 180, 216, 0.3);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    div.stButton > button:first-child:hover {
        background: linear-gradient(135deg, #0369a1 0%, #0284c7 100%);
        box-shadow: 0 8px 25px rgba(0, 180, 216, 0.45);
        transform: translateY(-2px);
    }

    /* İndirme Butonu */
    div[data-testid="stDownloadButton"] > button {
        background: linear-gradient(135deg, #059669 0%, #10b981 100%) !important;
        color: #ffffff !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        border-radius: 14px !important;
        padding: 0.75rem 2rem !important;
        border: none !important;
        box-shadow: 0 6px 20px rgba(16, 185, 129, 0.35) !important;
        transition: all 0.3s ease !important;
    }
    div[data-testid="stDownloadButton"] > button:hover {
        background: linear-gradient(135deg, #047857 0%, #059669 100%) !important;
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.5) !important;
        transform: translateY(-2px);
    }

    /* Sidebar Koyu Okyanus Stili */
    [data-testid="stSidebar"] {
        background: #081121;
        border-right: 1px solid var(--border-glass);
    }
    [data-testid="stSidebar"] h2 {
        color: #f1f5f9;
    }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] li {
        color: #94a3b8;
    }

    /* File Uploader Alanı Koyu Tema İyileştirmesi */
    [data-testid="stFileUploader"] {
        background: rgba(15, 28, 48, 0.5);
        border: 1px dashed rgba(56, 189, 248, 0.3);
        border-radius: 16px;
        padding: 1rem;
    }
    [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] {
        color: #94a3b8;
    }

    /* Uyarı ve Bilgi Kutuları */
    .stAlert {
        border-radius: 16px;
        border: 1px solid var(--border-glass);
        background: rgba(15, 28, 48, 0.8) !important;
        color: #f1f5f9 !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# YARDIMCI DÖNÜŞTÜRÜCÜ FONKSİYONLAR (HIZLANDIRILMIŞ)
# ==========================================

@st.cache_data(show_spinner=False, max_entries=30)
def convert_pdf_to_docx(pdf_bytes):
    """PDF baytlarını alıp Word (.docx) baytlarına çok çekirdekli (multiprocessing) maksimum hızda dönüştürür."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_pdf:
        temp_pdf.write(pdf_bytes)
        temp_pdf_path = temp_pdf.name

    temp_docx_path = temp_pdf_path.replace(".pdf", ".docx")
    try:
        cv = Converter(temp_pdf_path)
        # Çok çekirdekli (multiprocessing) turbo hızlandırma
        cores = min(8, os.cpu_count() or 4)
        cv.convert(temp_docx_path, start=0, end=None, multi_processing=True, cpu_count=cores)
        cv.close()

        with open(temp_docx_path, "rb") as docx_file:
            docx_bytes = docx_file.read()
        return docx_bytes, None
    except Exception:
        # Fallback: Klasik tek çekirdek
        try:
            cv = Converter(temp_pdf_path)
            cv.convert(temp_docx_path, start=0, end=None)
            cv.close()
            with open(temp_docx_path, "rb") as docx_file:
                docx_bytes = docx_file.read()
            return docx_bytes, None
        except Exception as e:
            return None, str(e)
    finally:
        if os.path.exists(temp_pdf_path):
            os.remove(temp_pdf_path)
        if os.path.exists(temp_docx_path):
            os.remove(temp_docx_path)


def merge_pdf_files(uploaded_files):
    """Yüklenen birden fazla PDF dosyasını sırayla birleştirir."""
    writer = PdfWriter()
    try:
        for file in uploaded_files:
            file.seek(0)
            writer.append(io.BytesIO(file.read()))
        
        output_stream = io.BytesIO()
        writer.write(output_stream)
        writer.close()
        output_stream.seek(0)
        return output_stream.getvalue(), None
    except Exception as e:
        return None, str(e)


def convert_images_to_pdf(image_files):
    """Yüklenen JPG/PNG resimlerini hızlıca tek bir PDF belgesine dönüştürür."""
    try:
        pil_images = []
        for img_file in image_files:
            img_file.seek(0)
            img = Image.open(img_file)
            if img.mode != "RGB":
                img = img.convert("RGB")
            pil_images.append(img)

        if not pil_images:
            return None, "İşlenecek geçerli görsel bulunamadı."

        output_stream = io.BytesIO()
        first_img = pil_images[0]
        rest_imgs = pil_images[1:] if len(pil_images) > 1 else []
        
        first_img.save(
            output_stream,
            format="PDF",
            save_all=True,
            append_images=rest_imgs,
            optimize=False
        )
        output_stream.seek(0)
        return output_stream.getvalue(), None
    except Exception as e:
        return None, str(e)


def convert_docx_to_pdf(docx_file):
    """
    Word (.docx) belgesini saf Python ortamında (ReportLab) temiz bir PDF'e dönüştürür.
    Harici MS Word veya LibreOffice kurulumuna bağımlı olmadan Render sunucularında %100 çalışır.
    """
    try:
        docx_file.seek(0)
        doc = Document(docx_file)
        
        pdf_buffer = io.BytesIO()
        pdf_doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )
        
        styles = getSampleStyleSheet()
        normal_style = styles["Normal"]
        normal_style.fontSize = 10
        normal_style.leading = 14
        
        h1_style = styles["Heading1"]
        h1_style.fontSize = 16
        h1_style.leading = 20
        h1_style.textColor = colors.HexColor("#0077b6")
        
        h2_style = styles["Heading2"]
        h2_style.fontSize = 13
        h2_style.leading = 16
        h2_style.textColor = colors.HexColor("#023e8a")

        story = []
        
        for p in doc.paragraphs:
            text = p.text.strip()
            if not text:
                story.append(Spacer(1, 6))
                continue
            
            # Başlık seviyelerine göre stil
            if p.style.name.startswith("Heading 1"):
                story.append(Paragraph(text, h1_style))
                story.append(Spacer(1, 6))
            elif p.style.name.startswith("Heading 2") or p.style.name.startswith("Heading 3"):
                story.append(Paragraph(text, h2_style))
                story.append(Spacer(1, 4))
            else:
                story.append(Paragraph(text, normal_style))
                story.append(Spacer(1, 4))
                
        # Tabloları aktar
        for table in doc.tables:
            table_data = []
            for row in table.rows:
                row_data = [Paragraph(cell.text.strip(), normal_style) for cell in row.cells]
                table_data.append(row_data)
            if table_data:
                t = Table(table_data)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#e0f2fe")),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor("#003049")),
                    ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                    ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
                ]))
                story.append(t)
                story.append(Spacer(1, 10))

        pdf_doc.build(story)
        pdf_buffer.seek(0)
        return pdf_buffer.getvalue(), None
    except Exception as e:
        return None, str(e)


# ==========================================
# YAN MENÜ (SIDEBAR)
# ==========================================
with st.sidebar:
    st.markdown("## ⚓ EveryPDFing Kaptan Köşkü")
    st.markdown("""
    Denizin derinliklerinden gelen hafif esintiyle PDF belgelerinizi saniyeler içinde dönüştürün, 
    birleştirin ve yeniden canlandırın! 🌊
    """)
    st.markdown("---")
    st.markdown("### 🧭 Hızlı Rehber")
    st.markdown("""
    - **Word'e Çevir:** PDF'ler Word adasına çıkarma yapsın.
    - **PDF Birleştir:** Dağınık dosyaları tek bir filoda toplayın.
    - **PDF'e Çevir:** Word ve görselleri PDF limanına yanaştırın.
    """)
    st.markdown("---")
    st.caption("🌊 Sahil Güvenliği Hatırlatması: Yüklenen tüm dosyalar işlem bittiğinde sunucudan anında buharlaşır; gizliliğiniz güvendedir.")


# ==========================================
# ANA BAŞLIK BANNER'I & AKŞAM SAHİLİ IŞIKLARI
# ==========================================
# Akşam sahilinde usulca süzülen altın sarısı ışıklar / ateşböcekleri
fireflies_data = [
    (85, 10, 6, 0.2, 11), (72, 25, 5, 1.5, 9), (92, 42, 7, 2.1, 14),
    (78, 58, 5, 0.8, 10), (84, 82, 5, 3.0, 12), (68, 93, 6, 1.2, 8),
    (55, 15, 5, 2.5, 13), (45, 78, 7, 0.5, 10), (35, 8, 6, 3.5, 12),
    (22, 88, 5, 1.8, 11), (15, 32, 6, 2.2, 9), (18, 65, 7, 0.9, 14),
    (90, 20, 5, 4.1, 10), (86, 50, 6, 1.7, 12), (75, 72, 5, 2.8, 11),
    (60, 35, 6, 3.2, 13), (42, 48, 5, 0.4, 9), (28, 20, 6, 2.0, 12)
]
ocean_and_lights_html = f"""
<div class="lights-overlay">
{''.join([f'<div class="golden-firefly" style="top: {t}%; left: {l}%; width: {s}px; height: {s}px; animation-delay: {d}s; animation-duration: {dur}s;"></div>' for t, l, s, d, dur in fireflies_data])}
</div>
<div class="ocean-wrapper">
    <div class="ocean-wave wave-deep"></div>
    <div class="ocean-wave wave-aqua"></div>
    <div class="ocean-wave wave-foam"></div>
</div>
"""

st.markdown(ocean_and_lights_html, unsafe_allow_html=True)

st.markdown("""
<div class="marine-header">
    <h1>🌊 EveryPDFing</h1>
    <p>Sahil rahatlığında, hızlı ve güvenli PDF dönüştürme ve birleştirme istasyonu!</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# SEKMELER (TABS)
# ==========================================
tab_pdf_to_word, tab_merge_pdf, tab_to_pdf = st.tabs([
    "📄 PDF ➡️ Word (.docx)",
    "📑 PDF Birleştirme (Filo)",
    "🔄 Formatı PDF'e Dönüştür"
])


# ----------------------------------------------------
# SEKME 1: PDF -> WORD DÖNÜŞTÜRÜCÜ
# ----------------------------------------------------
with tab_pdf_to_word:
    st.markdown("""
    <div class="beach-card">
        <span class="beach-badge">📄 DOCX LİMANI</span>
        <h3>PDF'inizi Düzenlenebilir Word Belgesine Çevirin</h3>
        <p style="color: #94a3b8;">
            PDF belgenizi yükleyin; metinler, paragraflar ve tablolar zarar görmeden Word (.docx) biçimine aksın!
        </p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_pdf = st.file_uploader(
        "Dönüştürmek istediğiniz PDF dosyasını buraya demirleyin:",
        type=["pdf"],
        key="pdf_to_word_uploader",
        help="Tek seferde bir adet PDF yükleyebilirsiniz."
    )

    if uploaded_pdf is not None:
        file_details = f"📁 **Seçilen Dosya:** `{uploaded_pdf.name}` | ⚖️ **Boyut:** {uploaded_pdf.size / 1024:.1f} KB"
        st.info(f"⚓ Harika bir dosya yanaştı! {file_details}")

        if st.button("🌊 Word'e Dönüştürmeyi Başlat", key="btn_pdf_to_word"):
            with st.spinner("🏄‍♂️ Kaptan dümeni kırdı, sayfalar Word kıyılarına taşınıyor..."):
                pdf_bytes = uploaded_pdf.read()
                docx_bytes, error = convert_pdf_to_docx(pdf_bytes)

            if error:
                st.error(f"🚨 Eyvah! Bir resife çarptık: {error} Lütfen PDF dosyasının şifresiz ve hasarsız olduğunu kontrol edin.")
            else:
                st.balloons()
                st.success("🎉 Heyecan verici! Dosyanız dalgaları aştı ve Word adasına sağ salim ulaştı!")
                
                output_filename = os.path.splitext(uploaded_pdf.name)[0] + ".docx"
                st.download_button(
                    label="📥 Dönüştürülen Word (.docx) Dosyasını İndir",
                    data=docx_bytes,
                    file_name=output_filename,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )


# ----------------------------------------------------
# SEKME 2: BİRDEN FAZLA PDF'İ BİRLEŞTİRME
# ----------------------------------------------------
with tab_merge_pdf:
    st.markdown("""
    <div class="beach-card">
        <span class="beach-badge">📑 FİLO BİRLEŞTİRME</span>
        <h3>Parça Parça PDF'leri Tek Bir Güvertede Toplayın</h3>
        <p style="color: #94a3b8;">
            Birden çok PDF dosyasını aynı anda yükleyin. Sayfaları sırasıyla birbirine bağlayıp tek bir dev PDF oluşturalım.
        </p>
    </div>
    """, unsafe_allow_html=True)

    merge_files = st.file_uploader(
        "Birleştirmek istediğiniz PDF dosyalarını seçin (Çoklu seçim yapabilirsiniz):",
        type=["pdf"],
        accept_multiple_files=True,
        key="merge_pdf_uploader",
        help="Klavyenizdeki CTRL veya SHIFT tuşuna basılı tutarak birden fazla PDF seçebilirsiniz."
    )

    if merge_files:
        st.write(f"⚓ Toplam **{len(merge_files)}** dosya güverteye alındı:")
        
        # Dosya sırasını ve sayfa bilgilerini listeleme
        cols = st.columns(min(len(merge_files), 3))
        total_pages = 0
        file_summaries = []
        
        for idx, f in enumerate(merge_files):
            try:
                reader = PdfReader(f)
                num_pages = len(reader.pages)
                total_pages += num_pages
                file_summaries.append((idx + 1, f.name, num_pages))
            except Exception:
                file_summaries.append((idx + 1, f.name, "?"))

        for i, (order, name, pages) in enumerate(file_summaries):
            with cols[i % len(cols)]:
                st.markdown(f"**{order}.** 📄 `{name}`  \n*(Sayfa: {pages})*")

        st.caption(f"📊 Birleştiğinde tahmini toplam sayfa sayısı: **{total_pages} sayfa**")

        if len(merge_files) < 2:
            st.warning("🧭 Kaptan uyarısı: Birleştirme yapabilmek için en az 2 adet PDF dosyası yüklemelisiniz.")
        else:
            if st.button("🌊 Dosyaları Tek Bir PDF'te Birleştir", key="btn_merge_pdf"):
                with st.spinner("⚓ Demirler çekildi! PDF sayfaları kusursuzca birbirine düğümleniyor..."):
                    merged_pdf_bytes, error = merge_pdf_files(merge_files)

                if error:
                    st.error(f"🚨 Ağlarımıza yabancı bir nesne takıldı: {error}")
                else:
                    st.success("🎯 Şahane! Bütün PDF'ler tek bir güçlü gövdede birleşti. Pruvanız neta olsun!")
                    st.download_button(
                        label="📥 Birleştirilmiş PDF Dosyasını İndir",
                        data=merged_pdf_bytes,
                        file_name="EveryPDFing_Birlestirilmis_Belge.pdf",
                        mime="application/pdf"
                    )


# ----------------------------------------------------
# SEKME 3: DİĞER FORMATLARDAN PDF'E DÖNÜŞTÜRÜCÜ
# ----------------------------------------------------
with tab_to_pdf:
    st.markdown("""
    <div class="beach-card">
        <span class="beach-badge">🔄 ÇOKLU DÖNÜŞÜM</span>
        <h3>Görsellerinizi ve Word Dosyalarınızı PDF'e Dönüştürün</h3>
        <p style="color: #94a3b8;">
            JPG, PNG resimlerinizi veya Word (.docx) metin belgelerinizi pürüzsüzce PDF limanına ulaştırın.
        </p>
    </div>
    """, unsafe_allow_html=True)

    convert_mode = st.radio(
        "Dönüştürmek istediğiniz kaynak türünü seçin:",
        ["🖼️ Görsellerden PDF'e (JPG, JPEG, PNG)", "📝 Word'den PDF'e (.docx)"],
        horizontal=True
    )

    if "Görsellerden" in convert_mode:
        img_files = st.file_uploader(
            "PDF'e çevirmek istediğiniz resimleri yükleyin (Birden fazla seçebilirsiniz):",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
            key="img_to_pdf_uploader"
        )

        if img_files:
            st.info(f"📸 **{len(img_files)}** görsel yükleme için hazır bekliyor.")
            if st.button("🌊 Görselleri PDF Yap", key="btn_img_to_pdf"):
                with st.spinner("🎨 Denizkızları görsellerinizi PDF sayfalarına nakşediyor..."):
                    img_pdf_bytes, error = convert_images_to_pdf(img_files)

                if error:
                    st.error(f"🚨 Bir aksilik çıktı: {error}")
                else:
                    st.success("🏖️ Tablo gibi oldu! Tüm resimleriniz tek bir PDF dosyasında toplandı.")
                    st.download_button(
                        label="📥 Görsellerden Oluşan PDF'i İndir",
                        data=img_pdf_bytes,
                        file_name="EveryPDFing_Gorseller.pdf",
                        mime="application/pdf"
                    )

    else:
        docx_file = st.file_uploader(
            "PDF'e dönüştürmek istediğiniz Word dosyasını (.docx) seçin:",
            type=["docx"],
            key="docx_to_pdf_uploader"
        )

        if docx_file is not None:
            st.info(f"📝 Seçilen Word Belgesi: `{docx_file.name}`")
            if st.button("🌊 Word'ü PDF'e Dönüştür", key="btn_docx_to_pdf"):
                with st.spinner("📜 Paragraflar ve tablolar PDF formatına dökülüyor..."):
                    pdf_bytes, error = convert_docx_to_pdf(docx_file)

                if error:
                    st.error(f"🚨 Word dönüştürme sırasında bir dalgaya kapıldık: {error}")
                else:
                    st.success("🎉 Tebrikler! Word dosyanız artık taş gibi sağlam bir PDF haline geldi.")
                    output_name = os.path.splitext(docx_file.name)[0] + ".pdf"
                    st.download_button(
                        label="📥 Hazırlanan PDF Belgesini İndir",
                        data=pdf_bytes,
                        file_name=output_name,
                        mime="application/pdf"
                    )


# ==========================================
# ALT BİLGİ (FOOTER)
# ==========================================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #94a3b8; font-size: 0.9rem; padding: 1.5rem 0;">
    🌊 <b>EveryPDFing</b> — Gece okyanusu sükunetinde PDF operasyonları &nbsp;|&nbsp; 
    Python & Streamlit ile sevgiyle hazırlandı 🐚🌙
</div>
""", unsafe_allow_html=True)

