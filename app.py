"""
Şeffaf Toprak - Ana Web Uygulaması (app.py)

Doğal üretim yapan küçük köy çiftçileri, köylerden doğrudan ürün tedarik edip
uzaktaki müşterilere ulaştıran yerel dağıtıcılar ve temiz gıda arayan tüketiciler
için rol tabanlı akıllı üretici ve tedarik platformu.

Çalıştırmak için terminalde:
    python -m streamlit run app.py
"""

from datetime import date
import html
import importlib
import folium
import streamlit as st
from streamlit_folium import st_folium

import logic
importlib.reload(logic)

from logic import (
    KATEGORI_URUNLERI,
    SEHIRLER,
    SEHIR_KOORDINATLARI,
    akilli_bildirim_yonlendir,
    akilli_ciftlik_filtrele,
    bildirimi_okundu_isaretle,
    bildirimleri_getir,
    ciftlik_yorum_ozeti_hesapla,
    ciftlikleri_getir,
    distributorleri_getir,
    google_harita_linki_olustur,
    kullaniciya_ozel_bildirimleri_getir,
    kus_ucusu_mesafe_hesapla,
    okunmamis_bildirim_sayisi,
    sepet_icin_uygun_distributorleri_bul,
    siparis_tutari_hesapla,
    soguk_zincir_gerekli_mi,
    urun_fiyati_getir,
    uygun_distributorleri_bul,
    yeni_ciftlik_sozlugu_olustur,
    yeni_distributor_sozlugu_olustur,
)


# Sayfa yapılandırması en başta çağrılmalıdır
st.set_page_config(
    page_title="Şeffaf Toprak | Doğal ve Güvenilir Üretici Ağı",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def oturum_durumunu_baslat():
    """
    Rol, tema, sepet, siparişler, bildirimler ve dinamik kayıt güncellemelerini
    session_state içinde güvenli şekilde başlatır.
    """
    st.session_state.setdefault("user_role", "musteri")
    st.session_state.setdefault("aktif_kullanici_adi", "")
    st.session_state.setdefault("aktif_sayfa", "Harita")
    st.session_state.setdefault("tema", "light")
    st.session_state.setdefault("sepet", [])
    st.session_state.setdefault("siparisler", [])
    st.session_state.setdefault("eklenen_ciftlikler", [])
    st.session_state.setdefault("eklenen_distributorler", [])
    st.session_state.setdefault("ciftlik_guncellemeleri", {})
    st.session_state.setdefault("distributor_guncellemeleri", {})
    st.session_state.setdefault("bekleyen_bildirim", "")
    st.session_state.setdefault("son_onaylanan_siparis", None)
    st.session_state.setdefault("vitrin_kategori", "Tümü")
    st.session_state.setdefault("vitrinden_geldi", False)
    st.session_state.setdefault("auth_modu", "giris")
    st.session_state.setdefault("secili_rol_karti", "uretici")
    if "bildirimler" not in st.session_state:
        st.session_state["bildirimler"] = bildirimleri_getir()


def vitrin_bayragini_sifirla():
    """
    Kullanıcı şehir veya ürün filtresini değiştirdiğinde vitrin seçimini sıfırlar.
    """
    st.session_state["vitrinden_geldi"] = False


def tum_urun_listesini_al():
    """
    KATEGORI_URUNLERI içindeki tüm ürünleri tek bir sıralı listede toplar.
    """
    urunler = []
    for kategori_urunleri in KATEGORI_URUNLERI.values():
        for urun in kategori_urunleri:
            urunler.append(urun)
    return urunler


def toplam_sepet_adedi_al():
    """
    Sepetteki toplam ürün miktarını hesaplar.
    """
    toplam = 0
    for kalem in st.session_state["sepet"]:
        toplam = toplam + kalem["adet"]
    return toplam


def guncel_verileri_birlestir():
    """
    JSON dosyalarındaki verileri, yeni kayıtları ve oturum içi güncellemeleri
    tek bir güncel çiftlik ve dağıtıcı listesinde birleştirir.
    """
    ham_ciftlikler = ciftlikleri_getir() + st.session_state["eklenen_ciftlikler"]
    ciftlik_guncellemeler = st.session_state["ciftlik_guncellemeleri"]
    tum_ciftlikler = []
    for c in ham_ciftlikler:
        kopya = dict(c)
        if c["ad"] in ciftlik_guncellemeler:
            kopya.update(ciftlik_guncellemeler[c["ad"]])
        tum_ciftlikler.append(kopya)

    ham_distributorler = distributorleri_getir() + st.session_state["eklenen_distributorler"]
    dist_guncellemeler = st.session_state["distributor_guncellemeleri"]
    tum_distributorler = []
    for d in ham_distributorler:
        kopya = dict(d)
        if d["ad"] in dist_guncellemeler:
            kopya.update(dist_guncellemeler[d["ad"]])
        tum_distributorler.append(kopya)

    return tum_ciftlikler, tum_distributorler


# =============================================================================
# İnce Çizgili Minimal SVG İkon Yardımcıları
# =============================================================================

def ikon_konum_svg():
    return (
        '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px; margin-right:3px;">'
        '<path d="M12 21s-6-5.33-6-10a6 6 0 1 1 12 0c0 4.67-6 10-6 10z"/>'
        '<circle cx="12" cy="11" r="2.2"/>'
        '</svg>'
    )


def ikon_soguk_svg():
    return (
        '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px; margin-right:4px;">'
        '<line x1="12" y1="2" x2="12" y2="22"/>'
        '<line x1="4.93" y1="7" x2="19.07" y2="17"/>'
        '<line x1="19.07" y1="7" x2="4.93" y2="17"/>'
        '</svg>'
    )


def ikon_yaprak_svg():
    return (
        '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px; margin-right:4px;">'
        '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z"/>'
        '<path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>'
        '</svg>'
    )


def ikon_sepet_hasir_svg():
    """
    Boş sepet ekranı için sıcak toprak/yosun yeşili tonlarında minimal hasır sepet ve başak SVG'si.
    """
    return (
        '<div class="bos-sepet-madalyon">'
        '<svg width="78" height="78" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg">'
        '<path d="M24 44 L31 74 C31.8 77.2 34.6 79.5 38 79.5 H58 C61.4 79.5 64.2 77.2 65 74 L72 44" '
        'stroke="#A65D37" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        '<rect x="19" y="38" width="58" height="6.5" rx="3.2" stroke="#A65D37" stroke-width="2.2"/>'
        '<path d="M34 38 C36 24 42 18 48 18 C54 18 60 24 62 38" stroke="#2F4532" stroke-width="2.1" stroke-linecap="round"/>'
        '<line x1="33" y1="53" x2="63" y2="53" stroke="#A65D37" stroke-width="1.6" stroke-opacity="0.65" stroke-linecap="round"/>'
        '<line x1="35" y1="64" x2="61" y2="64" stroke="#A65D37" stroke-width="1.6" stroke-opacity="0.65" stroke-linecap="round"/>'
        '<line x1="48" y1="45" x2="48" y2="78" stroke="#A65D37" stroke-width="1.5" stroke-opacity="0.55"/>'
        '<path d="M62 38 C66 29 73 24 79 23 C79 30 74 36 65 38" stroke="#6D9B58" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M35 38 C31 29 24 25 18 25 C19 32 24 37 32 38" stroke="#6D9B58" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
        '</svg>'
        '</div>'
    )


def ikon_uretici_svg():
    return (
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 21V9"/>'
        '<path d="M12 13C12 9.5 15 7 18.5 7C18.5 10.5 15.8 13 12 13Z"/>'
        '<path d="M12 15C12 11.5 9 9 5.5 9C5.5 12.5 8.2 15 12 15Z"/>'
        '<path d="M7 21h10"/>'
        '</svg>'
    )


def ikon_dagitici_svg():
    return (
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3 10h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-8z"/>'
        '<path d="M3 10l2.5-5h13L21 10"/>'
        '<line x1="8" y1="14" x2="16" y2="14"/>'
        '</svg>'
    )


def ozel_css_yukle(aktif_sayfa, tema, panel_okunmamis_sayisi):
    """
    Editoryal & Butik görsel kimlik:
    - Başlıklarda Playfair Display (serif), gövde ve kontrollerde DM Sans (sans-serif)
    - Light Mode (#F6F2EA, #EDE6D8, #2F4532, #A65D37) ve Dark Mode (#161B17, #ECE7DD)
    - Smooth & Cozy gündüz/gece animasyonlu tema geçişi ve WCAG AA kontrast kuralları
    """
    aktif_sinif_map = {
        "Harita": ".st-key-nav_harita",
        "Üreticiler": ".st-key-nav_ureticiler",
        "Nasıl Çalışır?": ".st-key-nav_nasil",
        "Sepet": ".st-key-nav_sepet",
        "Üretici Panelim": ".st-key-nav_panel",
        "Dağıtıcı Panelim": ".st-key-nav_panel",
        "Giriş Yap / Kayıt Ol": ".st-key-nav_giris_kayit",
    }
    aktif_secici = aktif_sinif_map.get(aktif_sayfa, ".st-key-nav_harita")

    gunes_svg = (
        "data:image/svg+xml;utf8,"
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>"
        "<circle cx='50' cy='50' r='22' fill='%23F59E0B'/>"
        "<g stroke='%23D97706' stroke-width='7' stroke-linecap='round'>"
        "<line x1='50' y1='10' x2='50' y2='20'/><line x1='50' y1='80' x2='50' y2='90'/>"
        "<line x1='10' y1='50' x2='20' y2='50'/><line x1='80' y1='50' x2='90' y2='50'/>"
        "<line x1='22' y1='22' x2='29' y2='29'/><line x1='71' y1='71' x2='78' y2='78'/>"
        "<line x1='78' y1='22' x2='71' y2='29'/><line x1='29' y1='71' x2='22' y2='78'/>"
        "</g></svg>"
    )
    hilal_svg_altin = (
        "data:image/svg+xml;utf8,"
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>"
        "<path d='M44 12 A38 38 0 1 0 88 58 A30 30 0 1 1 44 12 Z' fill='%23FDE68A'/>"
        "<path d='M63 15 Q63 21 69 21 Q63 21 63 27 Q63 21 57 21 Q63 21 63 15 Z' fill='%23FDE68A'/>"
        "<path d='M51 30 Q51 39 60 39 Q51 39 51 48 Q51 39 42 39 Q51 39 51 30 Z' fill='%23FDE68A'/>"
        "<path d='M78 24 Q78 34 88 34 Q78 34 78 44 Q78 34 68 34 Q78 34 78 24 Z' fill='%23FDE68A'/>"
        "<path d='M66 45 Q66 51 72 51 Q66 51 66 57 Q66 51 60 51 Q66 51 66 45 Z' fill='%23FDE68A'/>"
        "</svg>"
    )
    gece_yildiz_arka_svg = (
        "data:image/svg+xml;utf8,"
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 40'>"
        "<path d='M14 8 Q14 13 19 13 Q14 13 14 18 Q14 13 9 13 Q14 13 14 8 Z' fill='%23FDE68A'/>"
        "<path d='M28 19 Q28 24 33 24 Q28 24 28 29 Q28 24 23 24 Q28 24 28 19 Z' fill='%23FDE68A' fill-opacity='0.85'/>"
        "<path d='M24 5 Q24 8 27 8 Q24 8 24 11 Q24 8 21 8 Q24 8 24 5 Z' fill='%23FFFFFF' fill-opacity='0.75'/>"
        "</svg>"
    )
    gunduz_bulut_arka_svg = (
        "data:image/svg+xml;utf8,"
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 40'>"
        "<circle cx='34' cy='24' r='9' fill='%23FFFFFF' fill-opacity='0.75'/>"
        "<circle cx='44' cy='25' r='7' fill='%23FFFFFF' fill-opacity='0.75'/>"
        "<rect x='26' y='23' width='24' height='10' rx='5' fill='%23FFFFFF' fill-opacity='0.75'/>"
        "</svg>"
    )

    if tema == "dark":
        degiskenler = """
    --bg-main: #161B17;
    --bg-panel: #1C221D;
    --bg-card: #212822;
    --bg-card-alt: #273029;
    --bg-input: #28312A;
    --text-primary: #ECE7DD;
    --text-secondary: #D2CEC3;
    --text-muted: #B8B4A9;
    --border-color: rgba(236, 231, 221, 0.14);
    --accent-green: #6D9B58;
    --accent-solid: #3F6434;
    --accent-hover: #4D7840;
    --terracotta: #C87A53;
    --terracotta-bg: #32241D;
    --terracotta-text: #F3C8B2;
    --focus-ring: rgba(109, 155, 88, 0.30);
    --btn-outline-text: #ECE7DD;
    --link-green: #A8D294;
    --header-bg: #1B251D;
    --expander-closed: #252E27;
    --expander-open: #303D32;
    --pill-bg: #2A382C;
    --pill-text: #D3EBC8;
    --alert-bg: #2D251A;
    --alert-text: #F6DFB0;
    --cold-bg: #1A2F3A;
    --cold-text: #9AD7F5;
    --shadow-card: 0 10px 30px rgba(0, 0, 0, 0.28);
    --shadow-cozy: 0 12px 32px rgba(0, 0, 0, 0.24);
    --shadow-hover: 0 18px 40px rgba(0, 0, 0, 0.40);
    --konum-input-bg: #253028;
    --konum-input-border: rgba(236, 231, 221, 0.26);
    --konum-input-text: #F7F4EC;
    --konum-icon-color: #E5E0D5;
    --surface-idle: #1B211C;
    --surface-lit: #2B362D;
    --surface-lit-btn: #324135;
    --surface-lit-text: #F5F2EB;
    --surface-lit-glow: 0 8px 22px rgba(0, 0, 0, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.09);
    --chip-idle-bg: #232C25;
    --chip-idle-text: #D7D2C7;
    --chip-lit-bg: #364A39;
    --chip-lit-text: #FAF8F2;
"""
        track_bg = "linear-gradient(135deg, #0F172A 0%, #1E2F27 100%)"
        track_border = "#6D9B58"
        track_glow = "0 0 16px rgba(253, 230, 138, 0.28), inset 0 1px 4px rgba(0,0,0,0.6)"
        orb_transform = "translateX(39px) rotate(360deg) scale(1.02)"
        orb_hover_transform = "translateX(36px) rotate(346deg) scale(1.08)"
        orb_bg = "#1E293B"
        orb_glow = "0 0 12px rgba(253, 230, 138, 0.68)"
        orb_svg = hilal_svg_altin
        scenery_svg = gece_yildiz_arka_svg
        scenery_pos = "left: 5px; right: auto;"
    else:
        degiskenler = """
    --bg-main: #F6F2EA;
    --bg-panel: #EDE6D8;
    --bg-card: #FCFBF8;
    --bg-card-alt: #F2ECE1;
    --bg-input: #FFFFFF;
    --text-primary: #1D241E;
    --text-secondary: #3A443B;
    --text-muted: #525C53;
    --border-color: rgba(47, 69, 50, 0.14);
    --accent-green: #2F4532;
    --accent-solid: #2F4532;
    --accent-hover: #233526;
    --terracotta: #A65D37;
    --terracotta-bg: #F6ECE6;
    --terracotta-text: #7D3F1F;
    --focus-ring: rgba(47, 69, 50, 0.18);
    --btn-outline-text: #2F4532;
    --link-green: #2F4532;
    --header-bg: #263829;
    --expander-closed: #F1ECE1;
    --expander-open: #E3D7C1;
    --pill-bg: #E7EFE5;
    --pill-text: #213624;
    --alert-bg: #FBF1DE;
    --alert-text: #6E4315;
    --cold-bg: #E5F1F8;
    --cold-text: #15567A;
    --shadow-card: 0 10px 28px rgba(47, 69, 50, 0.06);
    --shadow-cozy: 0 10px 30px rgba(47, 69, 50, 0.055);
    --shadow-hover: 0 18px 38px rgba(47, 69, 50, 0.11);
    --konum-input-bg: #FFFFFF;
    --konum-input-border: rgba(47, 69, 50, 0.28);
    --konum-input-text: #141A15;
    --konum-icon-color: #2F4532;
    --surface-idle: #ECE5D7;
    --surface-lit: #FCFBF8;
    --surface-lit-btn: #E6EFE4;
    --surface-lit-text: #1D241E;
    --surface-lit-glow: 0 8px 22px rgba(47, 69, 50, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.9);
    --chip-idle-bg: #EFE9DC;
    --chip-idle-text: #39443A;
    --chip-lit-bg: #FCFBF8;
    --chip-lit-text: #1D241E;
"""
        track_bg = "linear-gradient(135deg, #FEF08A 0%, #F59E0B 100%)"
        track_border = "#FBBF24"
        track_glow = "0 0 15px rgba(251, 191, 36, 0.42), inset 0 1px 3px rgba(255,255,255,0.75)"
        orb_transform = "translateX(0px) rotate(0deg) scale(1)"
        orb_hover_transform = "translateX(3px) rotate(22deg) scale(1.08)"
        orb_bg = "#FFFBEB"
        orb_glow = "0 2px 10px rgba(217, 119, 6, 0.55)"
        orb_svg = gunes_svg
        scenery_svg = gunduz_bulut_arka_svg
        scenery_pos = "right: 4px; left: auto;"

    panel_rozet_css = ""
    if panel_okunmamis_sayisi > 0:
        panel_rozet_css = f"""
.st-key-nav_panel button::after {{
    content: "{panel_okunmamis_sayisi}";
    background-color: var(--terracotta);
    color: #FFFFFF !important;
    border-radius: 999px;
    padding: 0.08rem 0.45rem;
    font-size: 0.72rem;
    font-weight: 700;
    margin-left: 0.38rem;
    line-height: 1.2;
}}
"""

    vitrin_kat = st.session_state.get("vitrin_kategori", "Tümü")
    vitrin_chip_sinif_map = {
        "Tümü": ".st-key-vitrin_kat_Tumu",
        "Et": ".st-key-vitrin_kat_Et",
        "Süt": ".st-key-vitrin_kat_Sut",
        "Süt Ürünleri": ".st-key-vitrin_kat_SutUrunleri",
        "Sebze": ".st-key-vitrin_kat_Sebze",
        "Meyve": ".st-key-vitrin_kat_Meyve",
    }
    aktif_chip_secici = vitrin_chip_sinif_map.get(vitrin_kat, ".st-key-vitrin_kat_Tumu")

    auth_modu = st.session_state.get("auth_modu", "giris")
    aktif_auth_secici = ".st-key-auth_tab_giris" if auth_modu == "giris" else ".st-key-auth_tab_kayit"

    secili_rol = st.session_state.get("secili_rol_karti", "uretici")
    aktif_rol_secici = ".st-key-rol_sec_uretici" if secili_rol == "uretici" else ".st-key-rol_sec_dagitici"

    if aktif_sayfa == "Giriş Yap / Kayıt Ol":
        aktif_nav_css = """
.st-key-ust_menu_bar .st-key-nav_giris_kayit div[data-testid="stButton"] button[data-testid^="stBaseButton"],
.st-key-ust_menu_bar .st-key-nav_giris_kayit div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active) {
    background-color: #EFE1BA !important;
    filter: brightness(1.06);
    box-shadow: 0 4px 16px rgba(239, 225, 186, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.72) !important;
    border: none !important;
    outline: none !important;
}
"""
    else:
        aktif_nav_css = f"""
.st-key-ust_menu_bar {aktif_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"],
.st-key-ust_menu_bar {aktif_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"] p {{
    color: #FFFFFF !important;
    font-weight: 700 !important;
}}

.st-key-ust_menu_bar {aktif_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"],
.st-key-ust_menu_bar {aktif_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active) {{
    background-color: rgba(255, 255, 255, 0.14) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.18) !important;
    filter: brightness(1.06);
    border: none !important;
    outline: none !important;
}}
"""

    css_kodlari = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&display=swap');

:root {{
{degiskenler}
    --primary-color: var(--accent-green) !important;
    --background-color: var(--bg-main) !important;
    --secondary-background-color: var(--bg-panel) !important;
    --text-color: var(--text-primary) !important;
}}

/* Editoryal Tipografi: Başlıklar Playfair Display, gövde DM Sans */
html, body, .stApp, p, a, button, input, textarea, label,
div:not([data-testid="stIconMaterial"]) {{
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}}

h1, h2, h3, h4,
.marka-baslik,
.detay-baslik,
.vitrin-ad,
.kart-secenek-ad,
.bos-sepet-baslik,
.giris-sol-baslik,
.bolum-basligi {{
    font-family: 'Playfair Display', Georgia, serif !important;
    letter-spacing: -0.01em;
}}

[data-testid="stIconMaterial"] {{
    font-family: 'Material Symbols Rounded' !important;
}}

.stApp {{
    background-color: var(--bg-main) !important;
    color: var(--text-primary) !important;
    transition: background-color 0.45s cubic-bezier(0.4, 0, 0.2, 1), color 0.45s cubic-bezier(0.4, 0, 0.2, 1);
}}

/* Genel metin kontrast kuralları */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] b,
[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] span {{
    color: var(--text-primary) !important;
    transition: color 0.35s ease;
}}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {{
    color: var(--text-secondary) !important;
}}

/* Streamlit varsayılan başlık, footer ve sidebar gizle */
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu,
footer,
[data-testid="stSidebar"],
[data-testid="collapsedControl"] {{
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
}}

.block-container {{
    padding-top: 0.85rem !important;
    padding-bottom: 2.6rem !important;
    padding-left: 1.75rem !important;
    padding-right: 1.75rem !important;
    max-width: 100% !important;
}}

/* Formlar ve yüksek kontrastlı, yumuşak odak parlamalı inputlar */
[data-testid="stForm"] {{
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 18px !important;
    padding: 1.15rem 1.2rem !important;
}}

.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stDateInput input,
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div,
div[data-baseweb="base-input"] > div {{
    background-color: var(--bg-input) !important;
    border: 1px solid var(--border-color) !important;
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
    border-radius: 11px !important;
    transition: border-color 0.25s ease, box-shadow 0.25s ease, background-color 0.35s ease;
}}

/* Selectbox (özellikle "Konumun" seçicisi) için yüksek kontrast kuralları */
[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
.st-key-sol_panel [data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
    background-color: var(--konum-input-bg) !important;
    border: 1.5px solid var(--konum-input-border) !important;
    border-radius: 12px !important;
    min-height: 44px !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04) !important;
    transition: border-color 0.25s ease, box-shadow 0.25s ease, background-color 0.35s ease !important;
}}

[data-testid="stSelectbox"] div[data-baseweb="select"] > div div,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div span:not([data-baseweb="tag"]):not([data-baseweb="tag"] span),
div[data-baseweb="select"] > div div,
div[data-baseweb="select"] > div span:not([data-baseweb="tag"]):not([data-baseweb="tag"] span) {{
    background-color: transparent !important;
}}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder,
div[data-baseweb="select"] input::placeholder {{
    color: var(--text-muted) !important;
    -webkit-text-fill-color: var(--text-muted) !important;
    opacity: 1 !important;
}}

[data-testid="stSelectbox"] div[data-baseweb="select"] *,
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
div[data-baseweb="select"] input,
.st-key-sol_panel [data-testid="stSelectbox"] div[data-baseweb="select"] *,
.st-key-sol_panel div[data-baseweb="select"] span,
.st-key-sol_panel div[data-baseweb="select"] div,
.st-key-sol_panel div[data-baseweb="select"] input {{
    color: var(--konum-input-text) !important;
    -webkit-text-fill-color: var(--konum-input-text) !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}}

div[data-baseweb="select"] svg,
div[data-baseweb="select"] svg path,
div[data-baseweb="select"] [data-baseweb="icon"],
.st-key-sol_panel div[data-baseweb="select"] svg,
.st-key-sol_panel div[data-baseweb="select"] svg path {{
    fill: var(--konum-icon-color) !important;
    color: var(--konum-icon-color) !important;
    opacity: 1 !important;
}}

div[data-baseweb="select"] > div:focus-within,
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="textarea"] > div:focus-within,
div[data-baseweb="base-input"] > div:focus-within {{
    border-color: var(--accent-green) !important;
    box-shadow: 0 0 0 3px var(--focus-ring) !important;
}}

.stNumberInput button {{
    background-color: var(--bg-card-alt) !important;
    color: var(--text-primary) !important;
    border-color: var(--border-color) !important;
}}

/* Dropdown menüler (Popover / Listbox) */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-baseweb="menu"],
ul[data-baseweb="menu"],
[role="listbox"] {{
    background-color: var(--bg-input) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 10px !important;
}}

li[role="option"],
li[role="option"] * {{
    background-color: var(--bg-input) !important;
    color: var(--text-primary) !important;
}}

li[role="option"]:hover,
li[role="option"]:hover *,
li[aria-selected="true"],
li[aria-selected="true"] * {{
    background-color: var(--accent-solid) !important;
    color: #FFFFFF !important;
}}

span[data-baseweb="tag"],
span[data-baseweb="tag"] span {{
    background-color: var(--pill-bg) !important;
    color: var(--pill-text) !important;
}}

/* Checkbox, Radio ve Sekmeler */
[data-testid="stCheckbox"] input,
[data-testid="stRadio"] input {{
    accent-color: var(--accent-green) !important;
}}

[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] label p,
[data-testid="stCheckbox"] label span,
[data-testid="stRadio"] label,
[data-testid="stRadio"] label p,
[data-testid="stRadio"] label span {{
    color: var(--text-primary) !important;
}}

[data-testid="stCheckbox"] label:has(input:checked) > span:first-child,
label[data-baseweb="checkbox"]:has(input:checked) > span:first-child {{
    background-color: var(--accent-solid) !important;
    border-color: var(--accent-solid) !important;
}}

[data-testid="stRadio"] label:has(input:checked) > div:first-child,
label[data-baseweb="radio"]:has(input:checked) > div:first-child {{
    background-color: var(--accent-solid) !important;
    border-color: var(--accent-solid) !important;
}}

div[data-baseweb="tab-highlight"] {{
    background-color: var(--accent-green) !important;
}}

button[data-baseweb="tab"],
button[data-baseweb="tab"] p {{
    color: var(--text-secondary) !important;
}}

button[data-baseweb="tab"][aria-selected="true"],
button[data-baseweb="tab"][aria-selected="true"] p {{
    color: var(--link-green) !important;
    font-weight: 700 !important;
}}

[data-testid="stAlert"],
[data-testid="stAlert"] p {{
    background-color: var(--bg-card-alt) !important;
    border: 1px solid var(--border-color) !important;
    color: var(--text-primary) !important;
    border-radius: 12px !important;
}}

/* =====================================================================
   Üst Menü Barı & Cozy Tema Anahtarı
   ===================================================================== */
.st-key-ust_menu_bar {{
    background-color: var(--header-bg) !important;
    padding: 0.62rem 1.35rem !important;
    border-radius: 14px !important;
    margin-bottom: 1rem !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    box-shadow: 0 6px 20px rgba(24, 34, 25, 0.14) !important;
    transition: background-color 0.45s cubic-bezier(0.4, 0, 0.2, 1);
}}

.marka-kapsayici {{
    display: flex;
    align-items: center;
    gap: 0.78rem;
}}

.marka-baslik {{
    color: #FCFBF8 !important;
    font-size: 1.24rem;
    font-weight: 600;
    line-height: 1.12;
    margin: 0;
}}

.marka-alt {{
    color: #D6E1D3 !important;
    font-size: 0.74rem;
    font-weight: 400;
    line-height: 1.25;
    margin: 0.1rem 0 0 0;
}}

.st-key-nav_harita button,
.st-key-nav_ureticiler button,
.st-key-nav_nasil button,
.st-key-nav_sepet button,
.st-key-nav_panel button,
.st-key-nav_harita button p,
.st-key-nav_ureticiler button p,
.st-key-nav_nasil button p,
.st-key-nav_sepet button p,
.st-key-nav_panel button p {{
    background: transparent !important;
    border: none !important;
    border-radius: 10px !important;
    color: #E7EDE4 !important;
    font-weight: 500 !important;
    font-size: 0.87rem !important;
    box-shadow: none !important;
    outline: none !important;
    padding: 0.38rem 0.62rem !important;
    min-height: 0 !important;
    white-space: nowrap !important;
    transition: background-color 0.32s cubic-bezier(0.22, 1, 0.36, 1), filter 0.32s ease, color 0.25s ease !important;
}}

.st-key-nav_harita button:hover,
.st-key-nav_ureticiler button:hover,
.st-key-nav_nasil button:hover,
.st-key-nav_sepet button:hover,
.st-key-nav_panel button:hover {{
    background-color: rgba(255, 255, 255, 0.09) !important;
    border: none !important;
    outline: none !important;
    filter: brightness(1.04);
}}

{panel_rozet_css}

{aktif_nav_css}

@keyframes yildizParla {{
    0%, 100% {{ opacity: 0.85; transform: scale(0.95); }}
    50% {{ opacity: 1; transform: scale(1.08); }}
}}

.st-key-nav_tema_toggle button {{
    width: 76px !important;
    height: 36px !important;
    min-width: 76px !important;
    max-width: 76px !important;
    min-height: 36px !important;
    border-radius: 999px !important;
    background-image: {track_bg} !important;
    border: 1.5px solid {track_border} !important;
    box-shadow: {track_glow} !important;
    padding: 0 !important;
    margin: 0 auto !important;
    position: relative !important;
    overflow: hidden !important;
    display: block !important;
    font-size: 0 !important;
    line-height: 0 !important;
    color: transparent !important;
    transition: background-image 0.55s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.55s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.55s cubic-bezier(0.4, 0, 0.2, 1), transform 0.35s cubic-bezier(0.4, 0, 0.2, 1) !important;
}}

.st-key-nav_tema_toggle button p,
.st-key-nav_tema_toggle button span {{
    display: none !important;
}}

.st-key-nav_tema_toggle button::after {{
    content: "";
    position: absolute;
    top: 4px;
    {scenery_pos}
    width: 34px;
    height: 26px;
    background-image: url("{scenery_svg}");
    background-repeat: no-repeat;
    background-position: center;
    background-size: contain;
    animation: yildizParla 3.2s ease-in-out infinite;
    pointer-events: none;
}}

.st-key-nav_tema_toggle button::before {{
    content: "";
    position: absolute;
    top: 2.5px;
    left: 3px;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background-color: {orb_bg};
    background-image: url("{orb_svg}");
    background-repeat: no-repeat;
    background-position: center;
    background-size: 20px 20px;
    box-shadow: {orb_glow};
    transform: {orb_transform};
    transition: transform 0.55s cubic-bezier(0.4, 0, 0.2, 1), background-color 0.55s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.55s cubic-bezier(0.4, 0, 0.2, 1);
    z-index: 2;
}}

.st-key-nav_tema_toggle button:hover {{
    transform: scale(1.04) !important;
}}

.st-key-nav_tema_toggle button:hover::before {{
    transform: {orb_hover_transform};
}}

.st-key-nav_giris_kayit button,
.st-key-nav_cikis button {{
    background-color: #DFCA96 !important;
    border: none !important;
    outline: none !important;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.14) !important;
    border-radius: 10px !important;
    padding: 0.42rem 0.85rem !important;
    min-height: 0 !important;
    white-space: nowrap !important;
    transition: background-color 0.3s ease, filter 0.3s ease, box-shadow 0.3s ease !important;
}}

.st-key-nav_giris_kayit button,
.st-key-nav_giris_kayit button p,
.st-key-nav_giris_kayit button span,
.st-key-nav_cikis button,
.st-key-nav_cikis button p,
.st-key-nav_cikis button span {{
    color: #1D241E !important;
    font-weight: 700 !important;
    font-size: 0.84rem !important;
}}

.st-key-nav_giris_kayit button:hover,
.st-key-nav_cikis button:hover {{
    background-color: #EAD9AC !important;
    filter: brightness(1.04);
    border: none !important;
    outline: none !important;
}}

/* =====================================================================
   Sol Panel, Harita, Harita Altı Çiftlik Gridi ve Detay Kartı
   ===================================================================== */
.st-key-sol_panel {{
    background-color: var(--bg-panel) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 20px !important;
    padding: 1.1rem 1.05rem !important;
    box-shadow: var(--shadow-cozy) !important;
}}

.bolum-basligi {{
    font-size: 1.04rem;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0.1rem 0 0.3rem 0;
}}

.bolum-alt-not {{
    font-size: 0.77rem;
    color: var(--text-secondary);
    margin: 0 0 0.55rem 0;
    line-height: 1.4;
}}

[data-testid="stExpander"] details {{
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 12px !important;
    overflow: hidden;
    margin-bottom: 0.35rem !important;
}}

[data-testid="stExpander"] details > summary,
[data-testid="stExpander"] details > summary p,
[data-testid="stExpander"] details > summary span {{
    background-color: var(--expander-closed) !important;
    color: var(--text-primary) !important;
    font-weight: 600 !important;
    font-size: 0.87rem !important;
}}

[data-testid="stExpander"] details > summary {{
    padding: 0.5rem 0.78rem !important;
}}

[data-testid="stExpander"] details > summary svg {{
    fill: var(--text-primary) !important;
}}

[data-testid="stExpander"] details[open] > summary,
[data-testid="stExpander"] details[open] > summary p,
[data-testid="stExpander"] details[open] > summary span {{
    background-color: var(--expander-open) !important;
    color: var(--text-primary) !important;
}}

.harita-alt-baslik-satir {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin: 0.85rem 0 0.65rem 0;
    padding-top: 0.7rem;
    border-top: 1px solid var(--border-color);
}}

.harita-alt-kart {{
    background-color: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 18px;
    padding: 0.85rem;
    display: flex;
    gap: 0.85rem;
    align-items: center;
    margin-bottom: 0.35rem;
    box-shadow: var(--shadow-cozy);
    transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.32s ease, background-color 0.32s ease, filter 0.32s ease;
}}

.harita-alt-kart:hover {{
    transform: translateY(-3px);
    box-shadow: var(--shadow-hover);
}}

.harita-alt-kart-secili {{
    background-color: var(--surface-lit);
    border: 1px solid transparent;
    box-shadow: var(--surface-lit-glow);
    filter: brightness(1.02);
}}

.kompakt-resim {{
    width: 78px;
    height: 78px;
    object-fit: cover;
    border-radius: 14px;
    flex-shrink: 0;
}}

.kompakt-icerik {{
    flex: 1;
    min-width: 0;
}}

.kompakt-ust {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.4rem;
}}

.kompakt-ad {{
    font-family: 'Playfair Display', Georgia, serif !important;
    font-weight: 600;
    font-size: 0.96rem;
    color: var(--text-primary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}

.kompakt-mesafe {{
    font-size: 0.74rem;
    color: var(--text-secondary);
    font-weight: 600;
    white-space: nowrap;
}}

.kompakt-yildiz {{
    color: var(--terracotta);
    font-size: 0.76rem;
    font-weight: 600;
    line-height: 1.3;
    margin-top: 0.1rem;
}}

.kompakt-ozet {{
    font-size: 0.76rem;
    color: var(--text-secondary);
    margin: 0.12rem 0 0.38rem 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}

.etiket-yerinden {{
    display: inline-block;
    background-color: var(--expander-closed);
    color: var(--text-primary);
    border-radius: 999px;
    padding: 0.14rem 0.56rem;
    font-size: 0.7rem;
    font-weight: 600;
    margin-right: 0.3rem;
}}

.etiket-dist {{
    display: inline-block;
    background-color: var(--terracotta-bg);
    color: var(--terracotta-text);
    border-radius: 999px;
    padding: 0.14rem 0.56rem;
    font-size: 0.7rem;
    font-weight: 600;
}}

.akilli-uyari {{
    background-color: var(--alert-bg);
    border-left: 4px solid var(--terracotta);
    border-top: 1px solid var(--border-color);
    border-right: 1px solid var(--border-color);
    border-bottom: 1px solid var(--border-color);
    color: var(--alert-text);
    padding: 0.65rem 0.95rem;
    border-radius: 10px;
    margin-bottom: 0.6rem;
    font-size: 0.85rem;
}}

.harita-alt-aciklama {{
    font-size: 0.78rem;
    color: var(--text-secondary);
    padding: 0.35rem 0.2rem;
    display: flex;
    flex-wrap: wrap;
    gap: 1rem;
}}

.harita-nokta {{
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    margin-right: 4px;
    vertical-align: middle;
}}

.st-key-detay_karti_kutusu {{
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 20px !important;
    padding: 1.15rem 1.2rem !important;
    box-shadow: var(--shadow-cozy) !important;
}}

.detay-foto {{
    width: 100%;
    height: 170px;
    object-fit: cover;
    border-radius: 12px;
    display: block;
    margin-bottom: 0.7rem;
}}

.detay-baslik {{
    margin: 0;
    font-size: 1.08rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1.3;
}}

.detay-aciklama {{
    font-size: 0.83rem;
    color: var(--text-secondary);
    line-height: 1.5;
    margin: 0.35rem 0 0.5rem 0;
}}

.detay-konum-link {{
    display: inline-block;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--link-green) !important;
    text-decoration: underline;
    margin-bottom: 0.25rem;
}}

.detay-iletisim-mini {{
    font-size: 0.77rem;
    color: var(--text-muted);
    margin-bottom: 0.45rem;
}}

.detay-bolum-cizgi {{
    border: none;
    border-top: 1px solid var(--border-color);
    margin: 0.55rem 0;
}}

.urun-baslik-satir {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.25rem 0 0.15rem 0;
}}

.urun-ad-metin {{
    font-size: 0.84rem;
    font-weight: 600;
    color: var(--text-primary);
}}

.urun-ad-vurgulu {{
    color: var(--link-green);
    font-weight: 700;
}}

.urun-fiyat-rozet {{
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--pill-text);
    background-color: var(--pill-bg);
    border-radius: 6px;
    padding: 0.12rem 0.45rem;
}}

.adet-kutu {{
    text-align: center;
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--text-primary);
    background-color: var(--bg-card-alt);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 0.24rem 0.15rem;
}}

.teslimat-bilgi {{
    background-color: var(--bg-card-alt);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 0.8rem 0.9rem;
    font-size: 0.82rem;
    color: var(--text-primary);
    line-height: 1.55;
    margin-top: 0.35rem;
}}

.yol-tarifi-link {{
    display: inline-block;
    background-color: var(--accent-solid);
    color: #FFFFFF !important;
    text-decoration: none;
    padding: 0.42rem 0.88rem;
    border-radius: 8px;
    font-size: 0.79rem;
    font-weight: 600;
    margin-top: 0.45rem;
}}

.soguk-rozet {{
    display: inline-block;
    background-color: var(--cold-bg);
    color: var(--cold-text);
    border-radius: 999px;
    padding: 0.14rem 0.56rem;
    font-size: 0.73rem;
    font-weight: 600;
}}

.standart-rozet {{
    display: inline-block;
    background-color: var(--expander-closed);
    color: var(--text-primary);
    border: 1px solid var(--border-color);
    border-radius: 999px;
    padding: 0.14rem 0.56rem;
    font-size: 0.73rem;
    font-weight: 600;
}}

.ucret-etiket {{
    background-color: var(--terracotta-bg);
    color: var(--terracotta-text);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 0.14rem 0.5rem;
    font-size: 0.75rem;
    font-weight: 700;
}}

/* Seçili Çiftlik Müşteri Yorumları (Cozy & Smooth) */
.detay-puan-satir {{
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin: 0.28rem 0 0.32rem 0;
    font-size: 0.8rem;
    color: var(--text-secondary);
}}

.detay-puan-hap {{
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
    background-color: var(--terracotta-bg);
    color: var(--terracotta-text);
    border-radius: 999px;
    padding: 0.14rem 0.58rem;
    font-weight: 700;
    font-size: 0.76rem;
}}

.yorum-bolum-baslik {{
    font-family: 'Playfair Display', Georgia, serif !important;
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0.15rem 0 0.5rem 0;
}}

.yorum-ozet-kutusu {{
    background-color: var(--bg-card-alt);
    border: 1px solid var(--border-color);
    border-radius: 14px;
    padding: 0.75rem 0.9rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.65rem;
    margin-bottom: 0.65rem;
}}

.yorum-puan-buyuk {{
    font-family: 'Playfair Display', Georgia, serif !important;
    font-size: 1.55rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1;
}}

.yorum-yildiz-satir {{
    color: var(--terracotta);
    font-size: 0.86rem;
    letter-spacing: 0.06em;
    font-weight: 700;
}}

.yorum-karti {{
    background-color: var(--bg-card-alt);
    border: 1px solid var(--border-color);
    border-radius: 14px;
    padding: 0.82rem 0.92rem;
    margin-bottom: 0.55rem;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.28s ease;
}}

.yorum-karti:hover {{
    transform: translateY(-2px);
    background-color: var(--surface-lit);
}}

.yorum-kart-ust {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.38rem;
}}

.yorum-kisi-grup {{
    display: flex;
    align-items: center;
    gap: 0.52rem;
    min-width: 0;
}}

.yorum-avatar {{
    width: 30px;
    height: 30px;
    border-radius: 50%;
    background-color: var(--pill-bg);
    color: var(--pill-text);
    font-size: 0.78rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}

.yorum-kullanici {{
    font-size: 0.83rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.2;
}}

.yorum-tarih {{
    font-size: 0.72rem;
    color: var(--text-muted);
    line-height: 1.25;
}}

.yorum-puan-rozet {{
    background-color: var(--terracotta-bg);
    color: var(--terracotta-text);
    border-radius: 999px;
    padding: 0.14rem 0.52rem;
    font-size: 0.72rem;
    font-weight: 700;
    white-space: nowrap;
}}

.yorum-metin {{
    font-size: 0.81rem;
    color: var(--text-secondary);
    line-height: 1.54;
    margin: 0;
}}

.yorum-bos-durum {{
    background-color: var(--bg-card-alt);
    border: 1px dashed var(--border-color);
    border-radius: 16px;
    padding: 1.25rem 1rem;
    text-align: center;
}}

.yorum-bos-baslik {{
    font-family: 'Playfair Display', Georgia, serif !important;
    font-size: 0.98rem;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0.4rem 0 0.25rem 0;
}}

.yorum-bos-alt {{
    font-size: 0.79rem;
    color: var(--text-secondary);
    line-height: 1.48;
    margin: 0;
}}

/* =====================================================================
   Cozy & Smooth Editoryal Üreticiler Vitrini
   ===================================================================== */
.vitrin-ust-banner {{
    background-color: var(--bg-panel);
    border: 1px solid var(--border-color);
    border-radius: 22px;
    padding: 1.45rem 1.75rem;
    margin-bottom: 1.15rem;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    flex-wrap: wrap;
    gap: 1rem;
    box-shadow: var(--shadow-cozy);
}}

.vitrin-ust-kicker {{
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--terracotta);
    margin-bottom: 0.35rem;
}}

.vitrin-ust-baslik {{
    font-family: 'Playfair Display', Georgia, serif !important;
    font-size: 1.85rem;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0 0 0.32rem 0;
    line-height: 1.2;
}}

.vitrin-ust-alt {{
    font-size: 0.9rem;
    color: var(--text-secondary);
    max-width: 640px;
    margin: 0;
    line-height: 1.55;
}}

.vitrin-sayac-hap {{
    background-color: var(--bg-card);
    color: var(--text-primary);
    border: 1px solid var(--border-color);
    border-radius: 999px;
    padding: 0.42rem 0.95rem;
    font-size: 0.8rem;
    font-weight: 600;
    white-space: nowrap;
}}

.vitrin-karti {{
    background-color: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 22px;
    overflow: hidden;
    box-shadow: var(--shadow-cozy);
    margin-bottom: 0.55rem;
    transition: transform 0.38s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.38s ease, background-color 0.32s ease;
}}

.vitrin-karti:hover {{
    transform: translateY(-5px);
    box-shadow: var(--shadow-hover);
}}

.vitrin-foto-cerceve {{
    padding: 0.7rem 0.7rem 0 0.7rem;
}}

.vitrin-foto-kapsayici {{
    position: relative;
    width: 100%;
    height: 194px;
    border-radius: 16px;
    overflow: hidden;
}}

.vitrin-foto {{
    width: 100%;
    height: 194px;
    object-fit: cover;
    display: block;
    transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1);
}}

.vitrin-karti:hover .vitrin-foto {{
    transform: scale(1.04);
}}

.vitrin-rozet-sol {{
    position: absolute;
    bottom: 10px;
    left: 10px;
    background-color: rgba(24, 31, 25, 0.76);
    backdrop-filter: blur(8px);
    color: #FCFBF8;
    padding: 0.28rem 0.7rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
}}

.vitrin-rozet-sag {{
    position: absolute;
    top: 10px;
    right: 10px;
    background-color: rgba(47, 69, 50, 0.84);
    backdrop-filter: blur(8px);
    color: #FCFBF8;
    padding: 0.28rem 0.7rem;
    border-radius: 999px;
    font-size: 0.71rem;
    font-weight: 600;
}}

.vitrin-rozet-soguk {{
    background-color: rgba(21, 86, 122, 0.86);
}}

.vitrin-govde {{
    padding: 1.05rem 1.2rem 1.15rem 1.2rem;
}}

.vitrin-meta-ust {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.38rem;
}}

.vitrin-yontem {{
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    color: var(--terracotta);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}

.vitrin-ad {{
    font-weight: 600;
    font-size: 1.12rem;
    color: var(--text-primary);
    line-height: 1.32;
    margin-bottom: 0.42rem;
}}

.vitrin-puan {{
    background-color: var(--terracotta-bg);
    color: var(--terracotta-text);
    border-radius: 999px;
    padding: 0.16rem 0.55rem;
    font-size: 0.74rem;
    font-weight: 700;
    white-space: nowrap;
}}

.vitrin-hikaye {{
    font-size: 0.84rem;
    color: var(--text-secondary);
    line-height: 1.56;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    min-height: 2.65rem;
    margin-bottom: 0.75rem;
}}

.vitrin-hap-satir {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.38rem;
}}

.vitrin-hap {{
    background-color: var(--pill-bg);
    color: var(--pill-text);
    border-radius: 999px;
    padding: 0.2rem 0.65rem;
    font-size: 0.72rem;
    font-weight: 600;
}}

.dagitici-vitrin-karti {{
    background-color: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 20px;
    padding: 1.25rem 1.35rem;
    margin-bottom: 0.85rem;
    box-shadow: var(--shadow-cozy);
    color: var(--text-primary);
    line-height: 1.62;
    font-size: 0.85rem;
    transition: transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.34s ease;
}}

.dagitici-vitrin-karti:hover {{
    transform: translateY(-3px);
    box-shadow: var(--shadow-hover);
}}

.nasil-adim-karti {{
    background-color: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 20px;
    padding: 1.55rem 1.45rem;
    box-shadow: var(--shadow-cozy);
    min-height: 195px;
    transition: transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.34s ease;
}}

.nasil-adim-karti:hover {{
    transform: translateY(-3px);
    box-shadow: var(--shadow-hover);
}}

.nasil-adim-no {{
    display: inline-block;
    background-color: var(--pill-bg);
    color: var(--pill-text);
    border-radius: 999px;
    padding: 0.22rem 0.72rem;
    font-size: 0.75rem;
    font-weight: 700;
    margin-bottom: 0.65rem;
}}

.vitrin-chip-kutusu {{
    margin: 0.4rem 0 0.6rem 0;
}}

[class*="st-key-vitrin_kat_"] div.stButton > button {{
    background-color: var(--chip-idle-bg) !important;
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    border-radius: 999px !important;
    padding: 0.46rem 0.8rem !important;
    transition: background-color 0.3s ease, box-shadow 0.3s ease, filter 0.3s ease !important;
}}

[class*="st-key-vitrin_kat_"] div.stButton > button p {{
    color: var(--chip-idle-text) !important;
    font-weight: 600 !important;
}}

{aktif_chip_secici} div.stButton > button {{
    background-color: var(--chip-lit-bg) !important;
    box-shadow: var(--surface-lit-glow) !important;
    filter: brightness(1.04);
    border: none !important;
    outline: none !important;
}}

{aktif_chip_secici} div.stButton > button p {{
    color: var(--chip-lit-text) !important;
    font-weight: 700 !important;
}}

/* =====================================================================
   Cozy Boş Sepet Kartı & Aktif Sepet
   ===================================================================== */
.st-key-bos_sepet_karti {{
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 22px !important;
    padding: 2.4rem 2.2rem !important;
    box-shadow: var(--shadow-card) !important;
    margin-top: 1.2rem !important;
}}

.bos-sepet-madalyon {{
    width: 112px;
    height: 112px;
    margin: 0 auto 1.15rem auto;
    border-radius: 50%;
    background-color: var(--bg-card-alt);
    border: 1px solid var(--border-color);
    display: flex;
    align-items: center;
    justify-content: center;
}}

.bos-sepet-baslik {{
    text-align: center;
    font-size: 1.6rem;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0 0 0.55rem 0;
}}

.bos-sepet-alt {{
    text-align: center;
    font-size: 0.94rem;
    color: var(--text-secondary);
    max-width: 500px;
    margin: 0 auto 1.4rem auto;
    line-height: 1.6;
}}

.st-key-kesif_sut button,
.st-key-kesif_meyve button,
.st-key-kesif_et button {{
    background-color: var(--bg-card-alt) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 999px !important;
    padding: 0.36rem 0.75rem !important;
}}

.st-key-kesif_sut button p,
.st-key-kesif_meyve button p,
.st-key-kesif_et button p {{
    color: var(--text-primary) !important;
    font-size: 0.81rem !important;
    font-weight: 600 !important;
}}

.st-key-kesif_sut button:hover,
.st-key-kesif_meyve button:hover,
.st-key-kesif_et button:hover {{
    background-color: var(--pill-bg) !important;
    border-color: var(--accent-green) !important;
}}

.st-key-bos_sepet_kesfet_btn button,
.st-key-bos_sepet_kesfet_btn button p {{
    background-color: var(--accent-solid) !important;
    color: #FFFFFF !important;
    border-color: var(--accent-solid) !important;
    border-radius: 10px !important;
    padding: 0.52rem 1.2rem !important;
    font-size: 0.9rem !important;
    font-weight: 700 !important;
}}

.sepet-grup-karti {{
    background-color: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 14px;
    padding: 0.9rem 1.05rem;
    margin-bottom: 0.75rem;
    box-shadow: var(--shadow-card);
}}

.sepet-grup-baslik {{
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--link-green);
    border-bottom: 1px solid var(--border-color);
    padding-bottom: 0.42rem;
    margin-bottom: 0.55rem;
}}

.siparis-ozet-kutusu {{
    background-color: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 14px;
    padding: 1rem 1.05rem;
    box-shadow: var(--shadow-card);
    margin-bottom: 0.75rem;
    color: var(--text-primary);
}}

.takip-kart {{
    background-color: var(--bg-card);
    border: 1.5px solid var(--accent-green);
    border-radius: 18px;
    padding: 1.5rem 1.6rem;
    box-shadow: var(--shadow-card);
    margin-bottom: 1rem;
    color: var(--text-primary);
}}

.takip-kod-kutu {{
    display: inline-block;
    background-color: var(--pill-bg);
    color: var(--pill-text);
    border: 1px dashed var(--accent-green);
    border-radius: 10px;
    padding: 0.45rem 0.95rem;
    font-size: 1.02rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    margin: 0.5rem 0 0.85rem 0;
}}

.durum-cubugu {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
    margin: 0.65rem 0 0.9rem 0;
}}

.durum-adim {{
    background-color: var(--pill-bg);
    color: var(--pill-text);
    border-radius: 999px;
    padding: 0.25rem 0.78rem;
    font-size: 0.78rem;
    font-weight: 600;
}}

.st-key-yerinden_teslim_karti {{
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-top: 4px solid var(--accent-green) !important;
    border-radius: 16px !important;
    padding: 1.1rem 1.15rem !important;
    box-shadow: var(--shadow-card) !important;
}}

.st-key-distributor_teslim_karti {{
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-top: 4px solid var(--terracotta) !important;
    border-radius: 16px !important;
    padding: 1.1rem 1.15rem !important;
    box-shadow: var(--shadow-card) !important;
}}

.kart-secenek-baslik {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-bottom: 0.55rem;
}}

.kart-secenek-ad {{
    font-size: 1.06rem;
    font-weight: 600;
    color: var(--text-primary);
}}

.ucretsiz-rozet {{
    background-color: var(--pill-bg);
    color: var(--pill-text);
    border: 1px solid var(--border-color);
    border-radius: 999px;
    padding: 0.18rem 0.62rem;
    font-size: 0.77rem;
    font-weight: 700;
}}

.dist-secim-karti {{
    background-color: var(--bg-card-alt);
    border: 1px solid var(--border-color);
    border-radius: 11px;
    padding: 0.68rem 0.82rem;
    margin-bottom: 0.3rem;
    font-size: 0.81rem;
    color: var(--text-primary);
}}

.dist-secim-karti-aktif {{
    border: 1.5px solid var(--terracotta);
    background-color: var(--terracotta-bg);
    color: var(--terracotta-text);
}}

.bildirim-karti {{
    background-color: var(--bg-card);
    border: 1px solid var(--border-color);
    border-left: 4px solid var(--accent-green);
    border-radius: 14px;
    padding: 0.95rem 1.1rem;
    margin-bottom: 0.5rem;
    box-shadow: var(--shadow-card);
    color: var(--text-primary);
}}

.bildirim-karti-yeni {{
    border-left: 4px solid var(--terracotta);
}}

.rozet-yeni {{
    background-color: var(--terracotta);
    color: #FFFFFF;
    border-radius: 999px;
    padding: 0.14rem 0.58rem;
    font-size: 0.72rem;
    font-weight: 700;
}}

.rozet-okundu {{
    background-color: var(--pill-bg);
    color: var(--pill-text);
    border-radius: 999px;
    padding: 0.14rem 0.58rem;
    font-size: 0.72rem;
    font-weight: 600;
}}

/* =====================================================================
   Modern Split-Screen Giriş Yap / Kayıt Ol Kartı
   ===================================================================== */
.st-key-giris_split_karti {{
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 22px !important;
    padding: 1.35rem !important;
    box-shadow: var(--shadow-card) !important;
    margin-top: 0.6rem !important;
}}

.giris-sol-panel {{
    min-height: 510px;
    border-radius: 16px;
    background-image: linear-gradient(180deg, rgba(25, 34, 26, 0.18) 0%, rgba(22, 30, 23, 0.88) 100%),
        url('https://images.unsplash.com/photo-1500595046743-cd271d694d30?auto=format&fit=crop&w=900&q=80');
    background-size: cover;
    background-position: center;
    padding: 2rem 1.85rem;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    color: #FCFBF8;
}}

.giris-sol-ust-etiket {{
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #E7DEC8;
    margin-bottom: 0.55rem;
}}

.giris-sol-baslik {{
    font-size: 1.75rem;
    font-weight: 600;
    line-height: 1.25;
    color: #FFFFFF !important;
    margin: 0 0 0.7rem 0;
}}

.giris-sol-metin {{
    font-size: 0.89rem;
    line-height: 1.55;
    color: #EAE4D7;
    margin: 0 0 1rem 0;
}}

.giris-sol-alt-cizgi {{
    border-top: 1px solid rgba(255, 255, 255, 0.25);
    padding-top: 0.75rem;
    font-size: 0.78rem;
    color: #E2D9C5;
    letter-spacing: 0.02em;
}}

.st-key-auth_tab_giris div.stButton > button,
.st-key-auth_tab_kayit div.stButton > button {{
    background-color: var(--surface-idle) !important;
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    border-radius: 12px !important;
    padding: 0.54rem 0.9rem !important;
    transition: background-color 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease, filter 0.35s ease !important;
}}

.st-key-auth_tab_giris div.stButton > button p,
.st-key-auth_tab_kayit div.stButton > button p {{
    color: var(--text-secondary) !important;
    font-weight: 600 !important;
}}

.st-key-auth_tab_giris div.stButton > button:hover,
.st-key-auth_tab_kayit div.stButton > button:hover {{
    background-color: var(--surface-lit) !important;
    filter: brightness(1.03);
    border: none !important;
    outline: none !important;
}}

{aktif_auth_secici} div.stButton > button {{
    background-color: var(--surface-lit) !important;
    box-shadow: var(--surface-lit-glow) !important;
    filter: brightness(1.04);
    border: none !important;
    outline: none !important;
}}

{aktif_auth_secici} div.stButton > button p {{
    color: var(--surface-lit-text) !important;
    font-weight: 700 !important;
}}

.rol-secim-kart {{
    background-color: var(--surface-idle);
    border: none;
    outline: none;
    border-radius: 16px;
    padding: 0.95rem 1rem;
    min-height: 114px;
    margin-bottom: 0.38rem;
    transition: background-color 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease, filter 0.35s ease;
}}

.rol-secim-kart-aktif {{
    background-color: var(--surface-lit);
    border: none;
    outline: none;
    box-shadow: var(--surface-lit-glow);
    filter: brightness(1.03);
}}

.rol-kart-baslik {{
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-weight: 700;
    font-size: 0.94rem;
    color: var(--text-primary);
    margin-bottom: 0.28rem;
}}

.rol-kart-aciklama {{
    font-size: 0.77rem;
    color: var(--text-secondary);
    line-height: 1.44;
}}

.st-key-rol_sec_uretici div.stButton > button,
.st-key-rol_sec_dagitici div.stButton > button {{
    background-color: var(--surface-idle) !important;
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    border-radius: 12px !important;
    padding: 0.46rem 0.75rem !important;
    transition: background-color 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease, filter 0.35s ease !important;
}}

.st-key-rol_sec_uretici div.stButton > button p,
.st-key-rol_sec_dagitici div.stButton > button p {{
    color: var(--text-secondary) !important;
    font-weight: 600 !important;
}}

.st-key-rol_sec_uretici div.stButton > button:hover,
.st-key-rol_sec_dagitici div.stButton > button:hover {{
    background-color: var(--surface-lit-btn) !important;
    filter: brightness(1.03);
    border: none !important;
    outline: none !important;
}}

{aktif_rol_secici} div.stButton > button {{
    background-color: var(--surface-lit-btn) !important;
    box-shadow: var(--surface-lit-glow) !important;
    filter: brightness(1.04);
    border: none !important;
    outline: none !important;
}}

{aktif_rol_secici} div.stButton > button p {{
    color: var(--surface-lit-text) !important;
    font-weight: 700 !important;
}}

/* Genel Buton Kontrastları ve Streamlit Focus Ring Temizliği */
div[data-testid="stButton"] button[data-testid^="stBaseButton"] {{
    border-radius: 12px !important;
    border: 1px solid var(--border-color) !important;
    outline: none !important;
    box-shadow: none !important;
    background-color: var(--bg-card) !important;
    padding: 0.4rem 0.78rem !important;
    transition: background-color 0.28s cubic-bezier(0.22, 1, 0.36, 1), filter 0.28s ease, box-shadow 0.28s ease !important;
}}

div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus,
div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active),
div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus-visible,
div[data-testid="stButton"] button[data-testid^="stBaseButton"]:active {{
    outline: none !important;
    box-shadow: none !important;
    border-color: var(--border-color) !important;
}}

div[data-testid="stButton"] button[data-testid^="stBaseButton"],
div[data-testid="stButton"] button[data-testid^="stBaseButton"] p,
div[data-testid="stButton"] button[data-testid^="stBaseButton"] span {{
    color: var(--btn-outline-text) !important;
    font-weight: 600 !important;
    font-size: 0.81rem !important;
}}

div[data-testid="stButton"] button[data-testid^="stBaseButton"]:hover {{
    background-color: var(--bg-card-alt) !important;
    filter: brightness(1.03);
    border-color: var(--border-color) !important;
    box-shadow: none !important;
}}

div[data-testid="stButton"] button[data-testid^="stBaseButton"]:hover,
div[data-testid="stButton"] button[data-testid^="stBaseButton"]:hover p,
div[data-testid="stButton"] button[data-testid^="stBaseButton"]:hover span {{
    color: var(--text-primary) !important;
}}

/* Çerçevesiz yüzey aydınlanması gereken buton grupları (Üst Menü, Giriş/Kayıt, Rol, Kategori Çipleri) */
.st-key-auth_tab_giris div[data-testid="stButton"] button[data-testid^="stBaseButton"],
.st-key-auth_tab_kayit div[data-testid="stButton"] button[data-testid^="stBaseButton"],
.st-key-rol_sec_uretici div[data-testid="stButton"] button[data-testid^="stBaseButton"],
.st-key-rol_sec_dagitici div[data-testid="stButton"] button[data-testid^="stBaseButton"],
[class*="st-key-vitrin_kat_"] div[data-testid="stButton"] button[data-testid^="stBaseButton"],
.st-key-ust_menu_bar div[data-testid="stButton"] button[data-testid^="stBaseButton"] {{
    border: none !important;
    outline: none !important;
}}

.st-key-auth_tab_giris div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active),
.st-key-auth_tab_kayit div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active),
.st-key-rol_sec_uretici div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active),
.st-key-rol_sec_dagitici div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active),
[class*="st-key-vitrin_kat_"] div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active),
.st-key-ust_menu_bar div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active) {{
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
}}

{aktif_auth_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"],
{aktif_auth_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active),
{aktif_rol_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"],
{aktif_rol_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active) {{
    background-color: var(--surface-lit-btn) !important;
    box-shadow: var(--surface-lit-glow) !important;
    filter: brightness(1.04);
    border: none !important;
    outline: none !important;
}}

{aktif_auth_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"] p,
{aktif_rol_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"] p {{
    color: var(--surface-lit-text) !important;
    font-weight: 700 !important;
}}

{aktif_chip_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"],
{aktif_chip_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"]:focus:not(:active) {{
    background-color: var(--chip-lit-bg) !important;
    box-shadow: var(--surface-lit-glow) !important;
    filter: brightness(1.04);
    border: none !important;
    outline: none !important;
}}

{aktif_chip_secici} div[data-testid="stButton"] button[data-testid^="stBaseButton"] p {{
    color: var(--chip-lit-text) !important;
    font-weight: 700 !important;
}}

[class*="st-key-vitrin_incele_"] div.stButton > button,
[class*="st-key-harita_alt_sec_"] div.stButton > button {{
    background-color: var(--bg-card-alt) !important;
    border: none !important;
    outline: none !important;
    border-radius: 13px !important;
    padding: 0.48rem 0.85rem !important;
    margin-bottom: 0.95rem !important;
    transition: background-color 0.3s ease, box-shadow 0.3s ease, filter 0.3s ease !important;
}}

[class*="st-key-vitrin_incele_"] div.stButton > button:hover,
[class*="st-key-harita_alt_sec_"] div.stButton > button:hover {{
    background-color: var(--surface-lit-btn) !important;
    box-shadow: var(--surface-lit-glow) !important;
    filter: brightness(1.03);
}}

div[data-testid="stFormSubmitButton"] > button,
div[data-testid="stFormSubmitButton"] > button p,
div[data-testid="stFormSubmitButton"] > button span,
[class*="st-key-sepet_ekle_"] div.stButton > button,
[class*="st-key-sepet_ekle_"] div.stButton > button p,
[class*="st-key-sepet_ekle_"] div.stButton > button span {{
    background-color: var(--accent-solid) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 11px !important;
    font-weight: 700 !important;
}}

div[data-testid="stFormSubmitButton"] > button:hover,
[class*="st-key-sepet_ekle_"] div.stButton > button:hover {{
    background-color: var(--accent-hover) !important;
    filter: brightness(1.04);
}}

/* Üst menü aktif ve hover kuralları son söz olarak korunur */
.st-key-ust_menu_bar .st-key-nav_harita div.stButton > button,
.st-key-ust_menu_bar .st-key-nav_ureticiler div.stButton > button,
.st-key-ust_menu_bar .st-key-nav_nasil div.stButton > button,
.st-key-ust_menu_bar .st-key-nav_sepet div.stButton > button,
.st-key-ust_menu_bar .st-key-nav_panel div.stButton > button {{
    background: transparent !important;
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
}}

.st-key-ust_menu_bar .st-key-nav_harita div.stButton > button p,
.st-key-ust_menu_bar .st-key-nav_ureticiler div.stButton > button p,
.st-key-ust_menu_bar .st-key-nav_nasil div.stButton > button p,
.st-key-ust_menu_bar .st-key-nav_sepet div.stButton > button p,
.st-key-ust_menu_bar .st-key-nav_panel div.stButton > button p {{
    color: #E7EDE4 !important;
}}

.st-key-ust_menu_bar .st-key-nav_harita div.stButton > button:hover,
.st-key-ust_menu_bar .st-key-nav_ureticiler div.stButton > button:hover,
.st-key-ust_menu_bar .st-key-nav_nasil div.stButton > button:hover,
.st-key-ust_menu_bar .st-key-nav_sepet div.stButton > button:hover,
.st-key-ust_menu_bar .st-key-nav_panel div.stButton > button:hover {{
    background-color: rgba(255, 255, 255, 0.1) !important;
    filter: brightness(1.04);
}}

{aktif_nav_css}

@media (max-width: 992px) {{
    .block-container {{
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }}
    .vitrin-ust-banner {{
        padding: 1.15rem 1.2rem;
    }}
    .vitrin-ust-baslik {{
        font-size: 1.48rem;
    }}
    .giris-sol-panel {{
        min-height: 280px;
    }}
}}
</style>
"""
    st.markdown(css_kodlari, unsafe_allow_html=True)


def ust_menuyu_goster():
    """
    Editoryal üst menü:
    - Müşteri: Harita | Üreticiler | Nasıl Çalışır? | Sepetim (X) | Tema | Giriş / Kayıt
    - Üretici: Harita | Üreticiler | Üretici Panelim | Tema | Çıkış Yap
    - Dağıtıcı: Harita | Üreticiler | Dağıtıcı Panelim | Tema | Çıkış Yap
    """
    rol = st.session_state["user_role"]
    sepet_adet = toplam_sepet_adedi_al()
    mevcut_tema = st.session_state["tema"]
    tema_ipucu = "Karanlık Temaya Geç" if mevcut_tema == "light" else "Aydınlık Temaya Geç"

    with st.container(key="ust_menu_bar"):
        if rol == "musteri":
            col_logo, col_h, col_u, col_n, col_s, col_t, col_cta = st.columns(
                [2.85, 0.68, 0.88, 1.05, 1.15, 0.82, 1.48],
                vertical_alignment="center",
            )
        else:
            col_logo, col_h, col_u, col_p, col_t, col_cta = st.columns(
                [3.15, 0.7, 0.92, 1.55, 0.82, 1.65],
                vertical_alignment="center",
            )

        with col_logo:
            if rol == "uretici":
                rol_etiket = f"Üretici Hesabı • {st.session_state['aktif_kullanici_adi']}"
            elif rol == "dagitici":
                rol_etiket = f"Dağıtıcı Hesabı • {st.session_state['aktif_kullanici_adi']}"
            else:
                rol_etiket = "Doğal ve Güvenilir Üretici Ağı"

            logo_html = (
                '<div class="marka-kapsayici">'
                '<svg width="34" height="34" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">'
                '<circle cx="32" cy="32" r="29" fill="#DFCA96" fill-opacity="0.16" stroke="#DFCA96" stroke-width="1.8"/>'
                '<path d="M17 44C25 40 39 40 47 44" stroke="#DFCA96" stroke-width="2" stroke-linecap="round"/>'
                '<path d="M32 42V23" stroke="#FCFBF8" stroke-width="2.2" stroke-linecap="round"/>'
                '<path d="M32 30C32 22 39 17 46 18C46 25 40 31 32 30Z" fill="#DFCA96"/>'
                '<path d="M32 26C32 19 25 14 18 15C18 22 24 27 32 26Z" fill="#A8D294"/>'
                '</svg>'
                '<div>'
                '<div class="marka-baslik">Şeffaf Toprak</div>'
                f'<div class="marka-alt">{html.escape(rol_etiket)}</div>'
                '</div>'
                '</div>'
            )
            st.markdown(logo_html, unsafe_allow_html=True)

        with col_h:
            if st.button("Harita", key="nav_harita", use_container_width=True):
                st.session_state["aktif_sayfa"] = "Harita"
                st.rerun()

        with col_u:
            if st.button("Üreticiler", key="nav_ureticiler", use_container_width=True):
                st.session_state["aktif_sayfa"] = "Üreticiler"
                st.rerun()

        if rol == "musteri":
            with col_n:
                if st.button("Nasıl Çalışır?", key="nav_nasil", use_container_width=True):
                    st.session_state["aktif_sayfa"] = "Nasıl Çalışır?"
                    st.rerun()

            with col_s:
                if st.button(f"Sepetim ({sepet_adet})", key="nav_sepet", use_container_width=True):
                    st.session_state["aktif_sayfa"] = "Sepet"
                    st.rerun()
        else:
            panel_baslik = "Üretici Panelim" if rol == "uretici" else "Dağıtıcı Panelim"
            with col_p:
                if st.button(panel_baslik, key="nav_panel", use_container_width=True):
                    st.session_state["aktif_sayfa"] = "Üretici Panelim" if rol == "uretici" else "Dağıtıcı Panelim"
                    st.rerun()

        with col_t:
            if st.button(" ", key="nav_tema_toggle", help=tema_ipucu):
                st.session_state["tema"] = "dark" if mevcut_tema == "light" else "light"
                st.rerun()

        with col_cta:
            if rol == "musteri":
                if st.button("Giriş Yap / Kayıt Ol", key="nav_giris_kayit", use_container_width=True):
                    st.session_state["aktif_sayfa"] = "Giriş Yap / Kayıt Ol"
                    st.rerun()
            else:
                if st.button("Çıkış Yap (Müşteri)", key="nav_cikis", use_container_width=True):
                    st.session_state["user_role"] = "musteri"
                    st.session_state["aktif_kullanici_adi"] = ""
                    st.session_state["aktif_sayfa"] = "Harita"
                    st.session_state["bekleyen_bildirim"] = "Müşteri moduna geçildi."
                    st.rerun()


def filtreleri_temizle():
    """
    Sol paneldeki tüm ürün seçim kutucuklarını sıfırlar.
    """
    for kategori, urunler in KATEGORI_URUNLERI.items():
        for urun in urunler:
            anahtar = f"urun_{kategori}_{urun}"
            if anahtar in st.session_state:
                st.session_state[anahtar] = False
    st.session_state["vitrinden_geldi"] = False


def konum_etiketini_bicimle(sehir):
    return f"Konumun: {sehir}"


def sol_filtre_panelini_ciz():
    """
    Sol panelde yalnızca Konumun ve Kategoriler bölümlerini çizer.
    """
    st.markdown('<div class="bolum-basligi">Konumun</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="bolum-alt-not">Yakınındaki köy çiftliklerini ve dağıtıcı ağını görmek için şehrini seç.</div>',
        unsafe_allow_html=True,
    )
    kullanici_sehri = st.selectbox(
        "Şehir Seçimi",
        SEHIRLER,
        index=0,
        format_func=konum_etiketini_bicimle,
        label_visibility="collapsed",
        key="kullanici_sehri_secim",
        on_change=vitrin_bayragini_sifirla,
    )

    st.markdown('<div class="bolum-basligi" style="margin-top:0.95rem;">Kategoriler</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="bolum-alt-not">Aradığın doğal ürünleri seçerek harita ve listeyi daralt.</div>',
        unsafe_allow_html=True,
    )

    secilen_urunler = []
    for kategori, urun_listesi in KATEGORI_URUNLERI.items():
        varsayilan_acik = kategori == "Et"
        with st.expander(kategori, expanded=varsayilan_acik):
            sutun1, sutun2 = st.columns(2)
            for sira, urun in enumerate(urun_listesi):
                anahtar = f"urun_{kategori}_{urun}"
                hedef_sutun = sutun1 if sira % 2 == 0 else sutun2
                with hedef_sutun:
                    if st.checkbox(urun, key=anahtar, on_change=vitrin_bayragini_sifirla):
                        secilen_urunler.append(urun)

    if len(secilen_urunler) > 0:
        st.markdown('<div style="height:0.35rem;"></div>', unsafe_allow_html=True)
        st.button(
            "Filtreleri Sıfırla",
            on_click=filtreleri_temizle,
            use_container_width=True,
            key="temizle_butonu",
        )

    return kullanici_sehri, secilen_urunler


def harita_alti_ciftlik_listesini_ciz(filtrelenmis_ciftlikler, kullanici_sehri, secili_ciftlik_id):
    """
    Filtrelenen çiftlik kartlarını harita bileşeninin hemen altında 2 sütunlu
    cozy bir düzenle listeler.
    """
    st.markdown(
        '<div class="harita-alt-baslik-satir">'
        f'<div class="bolum-basligi" style="margin:0;">Filtrelenen Çiftlikler ({len(filtrelenmis_ciftlikler)})</div>'
        '<span style="font-size:0.78rem; color:var(--text-secondary);">Detayları incelemek ve sepete eklemek için bir çiftlik seçin</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    if len(filtrelenmis_ciftlikler) == 0:
        st.info("Seçilen kriterlere uygun çiftlik bulunamadı.")
        return

    for baslangic in range(0, len(filtrelenmis_ciftlikler), 2):
        satir_ciftlikleri = filtrelenmis_ciftlikler[baslangic : baslangic + 2]
        kart_sutunlari = st.columns(2, gap="medium")
        for sutun_indeks, ciftlik in enumerate(satir_ciftlikleri):
            mesafe_km = "?"
            if kullanici_sehri in SEHIR_KOORDINATLARI:
                kul_lat, kul_lon = SEHIR_KOORDINATLARI[kullanici_sehri]
                mesafe_km = kus_ucusu_mesafe_hesapla(
                    kul_lat, kul_lon, ciftlik["enlem"], ciftlik["boylam"]
                )

            yorum_ozeti = ciftlik_yorum_ozeti_hesapla(ciftlik)
            yorum_sayisi = yorum_ozeti["yorum_sayisi"]
            gosterim_puani = yorum_ozeti["ortalama_puan"] if yorum_sayisi > 0 else ciftlik.get("puan", 4.9)
            yorum_etiket = f"{yorum_sayisi} yorum" if yorum_sayisi > 0 else "Yeni üretici"

            secili_mi = ciftlik["id"] == secili_ciftlik_id
            kart_sinifi = "harita-alt-kart harita-alt-kart-secili" if secili_mi else "harita-alt-kart"
            gorsel_url = html.escape(ciftlik.get("gorsel", ""))
            konum_bilgi = f"{ciftlik['ilce']}, {ciftlik['sehir']}"
            kategori_ozeti = html.escape(ciftlik.get("kategori_ozeti", konum_bilgi))

            with kart_sutunlari[sutun_indeks]:
                kart_html = (
                    f'<div class="{kart_sinifi}">'
                    f'<img class="kompakt-resim" src="{gorsel_url}" alt="{html.escape(ciftlik["ad"])}"/>'
                    '<div class="kompakt-icerik">'
                    '<div class="kompakt-ust">'
                    f'<span class="kompakt-ad" title="{html.escape(ciftlik["ad"])}">{html.escape(ciftlik["ad"])}</span>'
                    f'<span class="kompakt-mesafe">{mesafe_km} km</span>'
                    '</div>'
                    f'<div class="kompakt-yildiz">★ {gosterim_puani} ({yorum_etiket}) &nbsp;•&nbsp; {html.escape(konum_bilgi)}</div>'
                    f'<div class="kompakt-ozet">{kategori_ozeti}</div>'
                    '<div>'
                    '<span class="etiket-yerinden">Yerinden Al</span>'
                    '<span class="etiket-dist">Dağıtıcı</span>'
                    '</div>'
                    '</div>'
                    '</div>'
                )
                st.markdown(kart_html, unsafe_allow_html=True)

                buton_metni = "Seçili Çiftlik" if secili_mi else "Çiftliği İncele"
                if st.button(buton_metni, key=f"harita_alt_sec_{ciftlik['id']}", use_container_width=True):
                    if not secili_mi:
                        st.session_state["secili_ciftlik_id"] = ciftlik["id"]
                        st.rerun()


def harita_olustur(filtrelenmis_ciftlikler, kullanici_sehri, secili_ciftlik_id):
    """
    Folium ve OpenStreetMap kullanarak temiz Türkiye haritası oluşturur.
    """
    if len(filtrelenmis_ciftlikler) == 0:
        merkez = SEHIR_KOORDINATLARI.get(kullanici_sehri, [39.0, 35.0])
        yakinlastirma = 6
    else:
        sehirler_kumesi = []
        for ciftlik in filtrelenmis_ciftlikler:
            if ciftlik["sehir"] not in sehirler_kumesi:
                sehirler_kumesi.append(ciftlik["sehir"])

        if len(sehirler_kumesi) == 1:
            merkez = [filtrelenmis_ciftlikler[0]["enlem"], filtrelenmis_ciftlikler[0]["boylam"]]
            yakinlastirma = 9
        else:
            merkez = [38.9, 32.2]
            yakinlastirma = 6

    harita = folium.Map(
        location=merkez,
        zoom_start=yakinlastirma,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    if kullanici_sehri in SEHIR_KOORDINATLARI:
        kul_lat, kul_lon = SEHIR_KOORDINATLARI[kullanici_sehri]
        folium.Marker(
            location=[kul_lat, kul_lon],
            tooltip=f"Konumunuz: {kullanici_sehri}",
            popup=f"<b>Konumunuz:</b> {kullanici_sehri}",
            icon=folium.Icon(color="blue", icon="home", prefix="fa"),
        ).add_to(harita)

    for ciftlik in filtrelenmis_ciftlikler:
        if ciftlik["id"] == secili_ciftlik_id:
            pin_rengi = "red"
            ikon_adi = "star"
        elif ciftlik["sehir"] == kullanici_sehri:
            pin_rengi = "darkgreen"
            ikon_adi = "leaf"
        else:
            pin_rengi = "orange"
            ikon_adi = "shopping-basket"

        urun_ozeti = ", ".join(ciftlik["urunler"][:4])
        if len(ciftlik["urunler"]) > 4:
            urun_ozeti = urun_ozeti + "..."

        popup_icerik = (
            f"<div style='font-family:sans-serif; min-width:190px;'>"
            f"<b style='color:#2D4F1E;'>{html.escape(ciftlik['ad'])}</b><br>"
            f"<span style='color:#57534E; font-size:12px;'>{html.escape(ciftlik['ilce'])}, {html.escape(ciftlik['sehir'])}</span><br>"
            f"<span style='font-size:12px;'><b>Ürünler:</b> {html.escape(urun_ozeti)}</span>"
            f"</div>"
        )

        folium.Marker(
            location=[ciftlik["enlem"], ciftlik["boylam"]],
            tooltip=f"{ciftlik['ad']} ({ciftlik['ilce']}, {ciftlik['sehir']})",
            popup=folium.Popup(popup_icerik, max_width=260),
            icon=folium.Icon(color=pin_rengi, icon=ikon_adi, prefix="fa"),
        ).add_to(harita)

    return harita


def haritadan_tiklanan_ciftligi_bul(tiklama_bilgisi, ciftlikler):
    """
    Kullanıcı haritada bir pine tıkladığında dönen enlem/boylam bilgisini
    en yakın çiftlik ID'si ile eşleştirir.
    """
    if not tiklama_bilgisi:
        return None

    lat = tiklama_bilgisi.get("lat")
    lng = tiklama_bilgisi.get("lng")
    if lat is None or lng is None:
        return None

    for ciftlik in ciftlikler:
        enlem_farki = abs(ciftlik["enlem"] - lat)
        boylam_farki = abs(ciftlik["boylam"] - lng)
        if enlem_farki < 0.002 and boylam_farki < 0.002:
            return ciftlik["id"]

    return None


def sepete_urun_ekle(ciftlik, urun_adi, adet):
    """
    Seçilen çiftlikten ürünü ve miktarı müşteri sepetine ekler.
    """
    fiyat_bilgi = urun_fiyati_getir(urun_adi)

    for kalem in st.session_state["sepet"]:
        if kalem["ciftlik_id"] == ciftlik["id"] and kalem["urun"] == urun_adi:
            kalem["adet"] = kalem["adet"] + int(adet)
            return

    st.session_state["sepet"].append({
        "ciftlik_id": ciftlik["id"],
        "ciftlik_ad": ciftlik["ad"],
        "ciftlik_sehir": ciftlik["sehir"],
        "ciftlik_ilce": ciftlik["ilce"],
        "ciftlik_adres": ciftlik["acik_adres"],
        "ciftlik_ziyaret": ciftlik.get("ziyaret_saatleri", "09:00 - 18:00"),
        "ciftlik_telefon": ciftlik.get("telefon", ""),
        "ciftlik_enlem": ciftlik.get("enlem", 40.75),
        "ciftlik_boylam": ciftlik.get("boylam", 30.37),
        "urun": urun_adi,
        "birim": fiyat_bilgi["birim"],
        "birim_fiyat": fiyat_bilgi["fiyat"],
        "adet": int(adet),
    })


def ciftlik_yorumlarini_ciz(ciftlik):
    """
    Seçili çiftlik detay kartının içinde müşteri değerlendirmelerini, ortalama puanı,
    toplam yorum sayısını ve yorumu olmayan çiftlikler için sıcak boş durumu çizer.
    """
    yorum_ozeti = ciftlik_yorum_ozeti_hesapla(ciftlik)
    yorumlar = yorum_ozeti["yorumlar"]
    yorum_sayisi = yorum_ozeti["yorum_sayisi"]
    ortalama_puan = yorum_ozeti["ortalama_puan"]

    st.markdown('<div class="yorum-bolum-baslik">Müşteri Yorumları</div>', unsafe_allow_html=True)

    if yorum_sayisi == 0:
        bos_yorum_html = (
            '<div class="yorum-bos-durum">'
            '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="var(--terracotta)" '
            'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>'
            '<path d="M8 10h8"/><path d="M8 14h5"/>'
            '</svg>'
            '<div class="yorum-bos-baslik">Henüz değerlendirme paylaşılmamış</div>'
            '<p class="yorum-bos-alt">Bu çiftlikten ürün deneyimleyen ilk ziyaretçilerden biri siz olabilirsiniz.</p>'
            '</div>'
        )
        st.markdown(bos_yorum_html, unsafe_allow_html=True)
        return

    yuvarlanmis = int(round(ortalama_puan))
    yildizlar_metin = ("★" * yuvarlanmis) + ("☆" * (5 - yuvarlanmis))

    ozet_html = (
        '<div class="yorum-ozet-kutusu">'
        '<div style="display:flex; align-items:center; gap:0.65rem;">'
        f'<span class="yorum-puan-buyuk">{ortalama_puan}</span>'
        '<div>'
        f'<div class="yorum-yildiz-satir">{yildizlar_metin}</div>'
        f'<div style="font-size:0.76rem; color:var(--text-secondary);"><b>{yorum_sayisi}</b> müşteri değerlendirmesi</div>'
        '</div>'
        '</div>'
        '<span class="ucretsiz-rozet">Doğrulanmış Yorumlar</span>'
        '</div>'
    )
    st.markdown(ozet_html, unsafe_allow_html=True)

    yorum_listesi_html = []
    for y in yorumlar:
        kullanici = str(y.get("kullanici", "Ziyaretçi")).strip()
        bas_harf = kullanici[0].upper() if len(kullanici) > 0 else "Z"
        puan_deger = int(round(float(y.get("puan", 5))))
        puan_deger = max(1, min(5, puan_deger))
        tarih = str(y.get("tarih", ""))
        yorum_metin = str(y.get("yorum", ""))

        yorum_listesi_html.append(
            '<div class="yorum-karti">'
            '<div class="yorum-kart-ust">'
            '<div class="yorum-kisi-grup">'
            f'<div class="yorum-avatar">{html.escape(bas_harf)}</div>'
            '<div>'
            f'<div class="yorum-kullanici">{html.escape(kullanici)}</div>'
            f'<div class="yorum-tarih">{html.escape(tarih)}</div>'
            '</div>'
            '</div>'
            f'<span class="yorum-puan-rozet">★ {puan_deger} / 5</span>'
            '</div>'
            f'<p class="yorum-metin">{html.escape(yorum_metin)}</p>'
            '</div>'
        )

    kapsayici_yukseklik = 230 if yorum_sayisi > 2 else None
    if kapsayici_yukseklik is not None:
        with st.container(height=kapsayici_yukseklik, border=False, key=f"yorum_listesi_{ciftlik['id']}"):
            st.markdown("".join(yorum_listesi_html), unsafe_allow_html=True)
    else:
        st.markdown("".join(yorum_listesi_html), unsafe_allow_html=True)


def ciftlik_detay_kartini_ciz(ciftlik, kullanici_sehri, secilen_urunler, tum_distributorler):
    """
    Sağ sütundaki editoryal Çiftlik Detay Kartını ve müşteri yorumlarını çizer.
    """
    rol = st.session_state["user_role"]
    konum_ikon = ikon_konum_svg()
    soguk_ikon = ikon_soguk_svg()
    yaprak_ikon = ikon_yaprak_svg()
    yorum_ozeti = ciftlik_yorum_ozeti_hesapla(ciftlik)
    yorum_sayisi = yorum_ozeti["yorum_sayisi"]
    gosterim_puani = yorum_ozeti["ortalama_puan"] if yorum_sayisi > 0 else ciftlik.get("puan", 4.9)
    puan_ozet_metni = (
        f'<span class="detay-puan-hap">★ {gosterim_puani}</span><span><b>{yorum_sayisi}</b> müşteri değerlendirmesi</span>'
        if yorum_sayisi > 0
        else '<span class="detay-puan-hap">Yeni Üretici</span><span>Henüz değerlendirme yok</span>'
    )

    with st.container(key="detay_karti_kutusu"):
        gorsel_url = html.escape(ciftlik.get("gorsel", ""))
        harita_linki = google_harita_linki_olustur(ciftlik["enlem"], ciftlik["boylam"])

        ust_html = (
            f'<img class="detay-foto" src="{gorsel_url}" alt="{html.escape(ciftlik["ad"])}"/>'
            f'<h3 class="detay-baslik">{html.escape(ciftlik["ad"])} — {html.escape(ciftlik["ilce"])}, {html.escape(ciftlik["sehir"])}</h3>'
            f'<div class="detay-puan-satir">{puan_ozet_metni}</div>'
            f'<p class="detay-aciklama"><b>{html.escape(ciftlik["uretim_yontemi"])}.</b> {html.escape(ciftlik["hikaye"])}</p>'
            f'<a class="detay-konum-link" href="{harita_linki}" target="_blank">{konum_ikon}Adres ve Yol Tarifi ({html.escape(ciftlik["ilce"])})</a>'
            f'<div class="detay-iletisim-mini">Ziyaret: {html.escape(ciftlik["ziyaret_saatleri"])} &nbsp;•&nbsp; Tel: {html.escape(ciftlik["telefon"])}</div>'
            '<hr class="detay-bolum-cizgi"/>'
            '<div style="font-size:0.86rem; font-weight:700; margin-bottom:0.28rem;">Çiftlik Ürünleri</div>'
        )
        st.markdown(ust_html, unsafe_allow_html=True)

        with st.container(height=245, border=False, key="detay_urun_listesi"):
            for indeks, urun in enumerate(ciftlik["urunler"]):
                fiyat_bilgi = urun_fiyati_getir(urun)
                birim_etiket = "L" if fiyat_bilgi["birim"] == "lt" else fiyat_bilgi["birim"]
                adet_key = f"detay_adet_{ciftlik['id']}_{indeks}"
                st.session_state.setdefault(adet_key, 1)
                secili_adet = st.session_state[adet_key]

                vurgulu_sinif = "urun-ad-metin urun-ad-vurgulu" if urun in secilen_urunler else "urun-ad-metin"
                satir_html = (
                    '<div class="urun-baslik-satir">'
                    f'<span class="{vurgulu_sinif}">{html.escape(urun)}</span>'
                    f'<span class="urun-fiyat-rozet">{fiyat_bilgi["fiyat"]} ₺ / {html.escape(birim_etiket)}</span>'
                    '</div>'
                )
                st.markdown(satir_html, unsafe_allow_html=True)

                if rol == "musteri":
                    c_eksi, c_miktar, c_arti, c_ekle = st.columns(
                        [0.58, 0.78, 0.58, 1.75],
                        vertical_alignment="center",
                    )
                    with c_eksi:
                        if st.button("−", key=f"urun_eksi_{ciftlik['id']}_{indeks}", use_container_width=True):
                            if st.session_state[adet_key] > 1:
                                st.session_state[adet_key] = st.session_state[adet_key] - 1
                                st.rerun()
                    with c_miktar:
                        st.markdown(
                            f'<div class="adet-kutu">{secili_adet} {html.escape(birim_etiket)}</div>',
                            unsafe_allow_html=True,
                        )
                    with c_arti:
                        if st.button("+", key=f"urun_arti_{ciftlik['id']}_{indeks}", use_container_width=True):
                            if st.session_state[adet_key] < 20:
                                st.session_state[adet_key] = st.session_state[adet_key] + 1
                                st.rerun()
                    with c_ekle:
                        if st.button("Sepete Ekle", key=f"sepet_ekle_{ciftlik['id']}_{indeks}", use_container_width=True):
                            sepete_urun_ekle(ciftlik, urun, secili_adet)
                            st.session_state["bekleyen_bildirim"] = f"{secili_adet} {birim_etiket} {urun} sepete eklendi."
                            st.rerun()

        if rol == "musteri":
            sepet_adet = toplam_sepet_adedi_al()
            if sepet_adet > 0:
                if st.button(f"Sepetime Git ({sepet_adet} Ürün) →", key="detay_sepete_git", use_container_width=True):
                    st.session_state["aktif_sayfa"] = "Sepet"
                    st.rerun()

        st.markdown('<hr class="detay-bolum-cizgi"/>', unsafe_allow_html=True)

        yerinden_etiket = f"Yerinden Al (Adres: {ciftlik['ilce']})"
        distributor_etiket = "Dağıtıcıdan Satın Al (Adrese Teslim)"

        teslimat_secimi = st.radio(
            "Teslimat Yöntemi",
            [yerinden_etiket, distributor_etiket],
            key="detay_teslimat_radio",
            label_visibility="collapsed",
        )

        if teslimat_secimi == yerinden_etiket:
            yerinden_html = (
                '<div class="teslimat-bilgi">'
                f'<b>Açık Adres:</b> {html.escape(ciftlik["acik_adres"])}<br>'
                f'<b>Ziyaret Saatleri:</b> {html.escape(ciftlik["ziyaret_saatleri"])}<br>'
                f'<b>Telefon:</b> {html.escape(ciftlik["telefon"])}<br>'
                f'<a class="yol-tarifi-link" href="{harita_linki}" target="_blank">Haritada Yol Tarifi Al</a>'
                '</div>'
            )
            st.markdown(yerinden_html, unsafe_allow_html=True)
        else:
            soguk_sart = soguk_zincir_gerekli_mi(secilen_urunler, ciftlik["urunler"])
            uygun_distler, elenen_sayisi = uygun_distributorleri_bul(
                tum_distributorler,
                ciftlik["sehir"],
                kullanici_sehri,
                soguk_sart,
            )

            if len(uygun_distler) == 0:
                st.warning(
                    f"{ciftlik['sehir']} köyünden {kullanici_sehri} iline ürün tedarik edip satan aktif dağıtıcı bulunamadı."
                )
            else:
                dist_isimleri = []
                dist_sozluk = {}
                for dist in uygun_distler:
                    zincir_metin = "Soğuk Muhafaza" if dist["soguk_zincir"] else "Doğal Tedarik"
                    etiket = f"{dist['ad']} — {dist['teslimat_gunleri']} ({zincir_metin})"
                    dist_isimleri.append(etiket)
                    dist_sozluk[etiket] = dist

                secilen_etiket = st.selectbox(
                    "Bu Köye Ulaşan Dağıtıcılar",
                    options=dist_isimleri,
                    key=f"dist_secim_{ciftlik['id']}_{kullanici_sehri}",
                    label_visibility="collapsed",
                )
                secili_dist = dist_sozluk[secilen_etiket]

                if secili_dist["soguk_zincir"]:
                    rozet_html = f'<span class="soguk-rozet">{soguk_ikon}Soğuk Muhafaza Destekli</span>'
                else:
                    rozet_html = f'<span class="standart-rozet">{yaprak_ikon}Doğal Tedarik</span>'

                koyler_metni = ", ".join(secili_dist.get("tedarik_koyleri", secili_dist.get("ulasabildigi_koyler", [ciftlik["ilce"]])))
                not_metni = ""
                if soguk_sart and elenen_sayisi > 0:
                    not_metni = f'<div style="font-size:0.74rem; margin-top:0.25rem;">Et ve süt ürünleri için {elenen_sayisi} soğuk muhafazasız tedarikçi elendi.</div>'

                dist_bilgi_html = (
                    '<div class="teslimat-bilgi">'
                    '<div style="display:flex; justify-content:space-between; align-items:center; gap:0.4rem; flex-wrap:wrap; margin-bottom:0.25rem;">'
                    f'<b>{html.escape(secili_dist["ad"])}</b>'
                    f'<span class="ucret-etiket">Dağıtıcı Farkı: +{html.escape(secili_dist["tahmini_ucret"])}</span>'
                    '</div>'
                    f'<div style="margin-bottom:0.25rem;">{rozet_html}</div>'
                    f'<b>Satış / Teslimat Günleri:</b> {html.escape(secili_dist["teslimat_gunleri"])}<br>'
                    f'<b>Tedarik Yaptığı Köyler:</b> {html.escape(koyler_metni)}'
                    f'{not_metni}'
                    '</div>'
                )
                st.markdown(dist_bilgi_html, unsafe_allow_html=True)

        st.markdown('<hr class="detay-bolum-cizgi"/>', unsafe_allow_html=True)
        ciftlik_yorumlarini_ciz(ciftlik)


def sepet_sayfasini_ciz(tum_distributorler, kullanici_sehri):
    """
    Müşteri sepeti:
    - Boşken sıcak, el yapımı hasır sepet illüstrasyonlu ve hızlı keşif etiketli Cozy Boş Sepet Kartı
    - Doluyken çiftliklere göre gruplanmış ürünler ve yan yana ayrılmış Yerinden Al / Dağıtıcıdan Satın Al kartları
    """
    sepet = st.session_state["sepet"]
    son_siparis = st.session_state.get("son_onaylanan_siparis")

    if len(sepet) == 0 and son_siparis is not None:
        st.markdown("### Siparişiniz Alındı")
        kalemler_metni = ", ".join(son_siparis["kalem_ozetleri"])
        bilgi_metni = (
            "Yerinden alım randevunuz doğrudan ilgili <b>çiftliğe</b> iletildi."
            if son_siparis.get("teslimat_tipi") == "yerinden"
            else f"Siparişiniz yerel dağıtıcınız (<b>{html.escape(son_siparis['teslimat'])}</b>) tarafından köyden tedarik edilip adresinize ulaştırılacaktır."
        )
        takip_html = (
            '<div class="takip-kart">'
            '<h3 style="margin:0 0 0.25rem 0;">İşleminiz Başarıyla Alındı</h3>'
            f'<p style="margin:0; font-size:0.88rem;">{bilgi_metni}</p>'
            f'<div class="takip-kod-kutu">Takip Kodu: #{html.escape(son_siparis["siparis_no"])}</div>'
            '<div class="durum-cubugu">'
            '<span class="durum-adim">1. Sipariş Alındı</span>'
            '<span class="durum-adim">2. Köyden Hazırlanıyor</span>'
            '<span class="durum-adim">3. Teslimat Planlandı</span>'
            '</div>'
            '<div class="teslimat-bilgi">'
            f'<div><b>Alıcı:</b> {html.escape(son_siparis["alici"])} ({html.escape(son_siparis["telefon"])})</div>'
            f'<div><b>Teslimat Yöntemi:</b> {html.escape(son_siparis["teslimat"])}</div>'
            f'<div><b>Tarih / Plan:</b> {html.escape(son_siparis["teslimat_gunu"])}</div>'
            f'<div><b>Ürünler:</b> {html.escape(kalemler_metni)}</div>'
            f'<div><b>Adres / Detay:</b> {html.escape(son_siparis["adres_not"])}</div>'
            f'<div style="font-size:1.05rem; margin-top:0.45rem;"><b>Toplam Tutar: {son_siparis["toplam_tl"]} ₺</b></div>'
            '</div>'
            '</div>'
        )
        st.markdown(takip_html, unsafe_allow_html=True)

        if st.button("← Yeni Alışverişe Başla", key="yeni_alisveris_btn"):
            st.session_state["son_onaylanan_siparis"] = None
            st.session_state["aktif_sayfa"] = "Harita"
            st.rerun()

    elif len(sepet) == 0:
        # Cozy, sıcak ve ferah Boş Sepet Kartı
        _, col_merkez, _ = st.columns([0.85, 2.3, 0.85])
        with col_merkez:
            with st.container(key="bos_sepet_karti"):
                hasir_svg = ikon_sepet_hasir_svg()
                bos_html = (
                    f'{hasir_svg}'
                    '<h2 class="bos-sepet-baslik">Sepetiniz henüz taze ürünlerle dolmadı</h2>'
                    '<p class="bos-sepet-alt">'
                    'Köy mandıralarından günlük süt, bahçeden yeni toplanmış meyveler veya yerel dağıtıcıların seçkileri sizi bekliyor.'
                    '</p>'
                )
                st.markdown(bos_html, unsafe_allow_html=True)

                c_tag1, c_tag2, c_tag3 = st.columns(3, gap="small")
                with c_tag1:
                    if st.button("Taze Süt & Kaymak", key="kesif_sut", use_container_width=True):
                        st.session_state["vitrin_kategori"] = "Süt Ürünleri"
                        st.session_state["aktif_sayfa"] = "Üreticiler"
                        st.rerun()
                with c_tag2:
                    if st.button("Mevsim Meyveleri", key="kesif_meyve", use_container_width=True):
                        st.session_state["vitrin_kategori"] = "Meyve"
                        st.session_state["aktif_sayfa"] = "Üreticiler"
                        st.rerun()
                with c_tag3:
                    if st.button("Doğal Et", key="kesif_et", use_container_width=True):
                        st.session_state["vitrin_kategori"] = "Et"
                        st.session_state["aktif_sayfa"] = "Üreticiler"
                        st.rerun()

                st.markdown('<div style="height:0.85rem;"></div>', unsafe_allow_html=True)
                _, c_cta, _ = st.columns([0.9, 1.4, 0.9])
                with c_cta:
                    if st.button("Üreticileri Keşfet", key="bos_sepet_kesfet_btn", use_container_width=True):
                        st.session_state["vitrin_kategori"] = "Tümü"
                        st.session_state["aktif_sayfa"] = "Üreticiler"
                        st.rerun()
    else:
        st.markdown("### Sepetim ve Teslimat Seçimi")

        gruplanmis_sepet = {}
        ciftlik_bilgileri = {}
        for kalem_idx, kalem in enumerate(sepet):
            grup_anahtar = f"{kalem['ciftlik_ad']} — {kalem['ciftlik_ilce']}, {kalem['ciftlik_sehir']}"
            if grup_anahtar not in gruplanmis_sepet:
                gruplanmis_sepet[grup_anahtar] = []
                ciftlik_bilgileri[kalem["ciftlik_ad"]] = kalem
            gruplanmis_sepet[grup_anahtar].append((kalem_idx, kalem))

        ara_toplam = 0
        for k in sepet:
            ara_toplam = ara_toplam + (k["birim_fiyat"] * k["adet"])

        col_ust_sol, col_ust_sag = st.columns([2.5, 1.0], vertical_alignment="center")
        with col_ust_sol:
            st.markdown(f"#### Sepetteki Ürünler &nbsp;•&nbsp; Ara Toplam: **{ara_toplam} ₺**")
        with col_ust_sag:
            if st.button("← Alışverişe Devam Et", key="sepet_haritaya_don", use_container_width=True):
                st.session_state["aktif_sayfa"] = "Harita"
                st.rerun()

        for grup_baslik, grup_kalemleri in gruplanmis_sepet.items():
            st.markdown(
                f'<div class="sepet-grup-karti"><div class="sepet-grup-baslik">{html.escape(grup_baslik)}</div>',
                unsafe_allow_html=True,
            )

            for kalem_idx, kalem in grup_kalemleri:
                birim_etiket = "L" if kalem["birim"] == "lt" else kalem["birim"]
                satir_toplam = kalem["birim_fiyat"] * kalem["adet"]

                c_ad, c_eksi, c_adet, c_arti, c_fiyat, c_sil = st.columns(
                    [2.4, 0.45, 0.7, 0.45, 0.9, 0.55],
                    vertical_alignment="center",
                )
                with c_ad:
                    st.markdown(
                        f'<div style="font-weight:700; font-size:0.88rem;">{html.escape(kalem["urun"])}</div>'
                        f'<div style="font-size:0.75rem; color:var(--text-secondary);">{kalem["birim_fiyat"]} ₺ / {html.escape(birim_etiket)}</div>',
                        unsafe_allow_html=True,
                    )
                with c_eksi:
                    if st.button("−", key=f"sepet_eksi_{kalem_idx}", use_container_width=True):
                        if kalem["adet"] > 1:
                            kalem["adet"] = kalem["adet"] - 1
                        else:
                            st.session_state["sepet"].pop(kalem_idx)
                            st.session_state["bekleyen_bildirim"] = "Ürün sepetten çıkarıldı."
                        st.rerun()
                with c_adet:
                    st.markdown(
                        f'<div class="adet-kutu">{kalem["adet"]} {html.escape(birim_etiket)}</div>',
                        unsafe_allow_html=True,
                    )
                with c_arti:
                    if st.button("+", key=f"sepet_arti_{kalem_idx}", use_container_width=True):
                        kalem["adet"] = kalem["adet"] + 1
                        st.rerun()
                with c_fiyat:
                    st.markdown(
                        f'<div style="text-align:right; font-weight:700; font-size:0.9rem;">{satir_toplam} ₺</div>',
                        unsafe_allow_html=True,
                    )
                with c_sil:
                    if st.button("Sil", key=f"sepet_sil_{kalem_idx}", use_container_width=True):
                        st.session_state["sepet"].pop(kalem_idx)
                        st.session_state["bekleyen_bildirim"] = "Ürün sepetten çıkarıldı."
                        st.rerun()

            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("#### Teslimat Yönteminizi Seçin")
        col_yerinden_kart, col_dist_kart = st.columns(2, gap="large")

        # 1. KART — Yerinden Al (Çiftlikten Teslim)
        with col_yerinden_kart:
            with st.container(key="yerinden_teslim_karti"):
                st.markdown(
                    '<div class="kart-secenek-baslik">'
                    '<span class="kart-secenek-ad">Yerinden Al (Çiftlikten Teslim)</span>'
                    '<span class="ucretsiz-rozet">Teslimat: 0 ₺</span>'
                    '</div>',
                    unsafe_allow_html=True,
                )

                for c_ad, c_bilgi in ciftlik_bilgileri.items():
                    harita_linki = google_harita_linki_olustur(
                        c_bilgi.get("ciftlik_enlem", 40.75),
                        c_bilgi.get("ciftlik_boylam", 30.37),
                    )
                    ziyaret_html = (
                        '<div class="teslimat-bilgi" style="margin-bottom:0.55rem;">'
                        f'<div style="font-weight:700; color:var(--link-green); margin-bottom:0.2rem;">{html.escape(c_ad)}</div>'
                        f'<div><b>Açık Adres:</b> {html.escape(c_bilgi["ciftlik_adres"])}</div>'
                        f'<div><b>Ziyaret Saatleri:</b> {html.escape(c_bilgi.get("ciftlik_ziyaret", "09:00 - 18:00"))}</div>'
                        f'<div><b>Telefon:</b> {html.escape(c_bilgi.get("ciftlik_telefon", "-"))}</div>'
                        f'<a class="yol-tarifi-link" href="{harita_linki}" target="_blank">Haritada Yol Tarifi Al</a>'
                        '</div>'
                    )
                    st.markdown(ziyaret_html, unsafe_allow_html=True)

                yerinden_tutar = siparis_tutari_hesapla(sepet, "yerinden")
                st.markdown(
                    '<div class="siparis-ozet-kutusu" style="margin-bottom:0.7rem;">'
                    f'<div style="display:flex; justify-content:space-between; font-size:0.86rem;"><span>Ara Toplam</span><b>{yerinden_tutar["urun_toplami"]} ₺</b></div>'
                    '<div style="display:flex; justify-content:space-between; font-size:0.84rem; color:var(--text-secondary);"><span>Teslimat Ücreti</span><b>0 ₺</b></div>'
                    '<hr class="detay-bolum-cizgi"/>'
                    f'<div style="display:flex; justify-content:space-between; font-size:1.05rem; font-weight:800; color:var(--link-green);"><span>Genel Toplam</span><span>{yerinden_tutar["genel_toplam"]} ₺</span></div>'
                    '</div>',
                    unsafe_allow_html=True,
                )

                with st.form("yerinden_randevu_formu"):
                    y_ad = st.text_input("Ad Soyad", placeholder="Örn: Ahmet Yılmaz", key="yerinden_ad")
                    y_tel = st.text_input("Telefon", placeholder="0 (5XX) XXX XX XX", key="yerinden_tel")
                    col_t1, col_t2 = st.columns(2)
                    with col_t1:
                        gelme_tarihi = st.date_input("Gelme Tarihi", value=date.today(), key="yerinden_tarih")
                    with col_t2:
                        gelme_saati = st.selectbox(
                            "Gelme Saati",
                            ["09:00 - 11:00", "11:00 - 13:00", "13:00 - 15:00", "15:00 - 17:30"],
                            key="yerinden_saat",
                        )

                    randevu_btn = st.form_submit_button("Yerinden Alım Randevusu Oluştur", use_container_width=True)
                    if randevu_btn:
                        if y_ad.strip() == "" or y_tel.strip() == "":
                            st.warning("Lütfen Ad Soyad ve Telefon alanlarını doldurun.")
                        else:
                            siparis_no = f"ST-2026-{1001 + len(st.session_state['bildirimler'])}"
                            gelme_metni = f"{gelme_tarihi.strftime('%d.%m.%Y')} • {gelme_saati}"
                            kalem_ozetleri = []
                            for k in sepet:
                                b_etiket = "L" if k["birim"] == "lt" else k["birim"]
                                kalem_ozetleri.append(f"{k['adet']} {b_etiket} {k['urun']}")

                            _, guncel_bildirimler = akilli_bildirim_yonlendir(
                                sepet_kalemleri=sepet,
                                teslimat_tipi="yerinden",
                                siparis_no=siparis_no,
                                musteri_adi=y_ad,
                                musteri_telefon=y_tel,
                                toplam_tutar=yerinden_tutar["genel_toplam"],
                                gelme_tarihi_saati=gelme_metni,
                            )
                            st.session_state["bildirimler"] = guncel_bildirimler

                            yeni_siparis = {
                                "siparis_no": siparis_no,
                                "teslimat_tipi": "yerinden",
                                "alici": y_ad.strip(),
                                "telefon": y_tel.strip(),
                                "teslimat": "Yerinden Alım (Çiftlikten Teslim)",
                                "teslimat_gunu": gelme_metni,
                                "adres_not": "Çiftlikten bizzat teslim alınacak",
                                "kalem_ozetleri": kalem_ozetleri,
                                "toplam_tl": yerinden_tutar["genel_toplam"],
                            }
                            st.session_state["siparisler"].append(yeni_siparis)
                            st.session_state["son_onaylanan_siparis"] = yeni_siparis
                            st.session_state["sepet"] = []
                            st.session_state["bekleyen_bildirim"] = f"Randevunuz oluşturuldu (#{siparis_no})."
                            st.rerun()

        # 2. KART — Dağıtıcıdan Satın Al (Adrese Teslim)
        with col_dist_kart:
            with st.container(key="distributor_teslim_karti"):
                uygun_distler, soguk_sart = sepet_icin_uygun_distributorleri_bul(
                    tum_distributorler, sepet, kullanici_sehri
                )
                soguk_ikon = ikon_soguk_svg()
                yaprak_ikon = ikon_yaprak_svg()
                soguk_bilgi_rozet = (
                    f'<span class="soguk-rozet">{soguk_ikon}Soğuk Muhafaza Zorunlu</span>'
                    if soguk_sart
                    else f'<span class="standart-rozet">{yaprak_ikon}Doğal Tedarik</span>'
                )

                st.markdown(
                    '<div class="kart-secenek-baslik">'
                    '<span class="kart-secenek-ad">Dağıtıcıdan Satın Al (Adrese Teslim)</span>'
                    f'{soguk_bilgi_rozet}'
                    '</div>',
                    unsafe_allow_html=True,
                )
                st.caption("Seçeceğiniz yerel dağıtıcı ürünleri köydeki üreticiden bizzat satın alıp adresinize ulaştırır.")

                if len(uygun_distler) == 0:
                    st.warning(
                        f"Sepetinizdeki köylerden {kullanici_sehri} iline ürün tedarik edip satan aktif dağıtıcı bulunamadı. "
                        "Soldaki 'Yerinden Al' seçeneğini kullanabilirsiniz."
                    )
                else:
                    uygun_dist_idler = []
                    for d in uygun_distler:
                        uygun_dist_idler.append(d["id"])

                    if (
                        "secili_sepet_dist_id" not in st.session_state
                        or st.session_state["secili_sepet_dist_id"] not in uygun_dist_idler
                    ):
                        st.session_state["secili_sepet_dist_id"] = uygun_dist_idler[0]

                    secili_dist = uygun_distler[0]
                    for d in uygun_distler:
                        if d["id"] == st.session_state["secili_sepet_dist_id"]:
                            secili_dist = d
                            break

                    for d in uygun_distler:
                        secili_dist_mi = d["id"] == secili_dist["id"]
                        kart_sinif = "dist-secim-karti dist-secim-karti-aktif" if secili_dist_mi else "dist-secim-karti"
                        z_etiket = "Soğuk Muhafaza" if d["soguk_zincir"] else "Doğal Tedarik"
                        koy_ozeti = ", ".join(d.get("tedarik_koyleri", d.get("ulasabildigi_koyler", []))[:4])
                        d_html = (
                            f'<div class="{kart_sinif}">'
                            '<div style="display:flex; justify-content:space-between; align-items:center; gap:0.4rem; flex-wrap:wrap;">'
                            f'<b>{html.escape(d["ad"])}</b>'
                            f'<span class="ucret-etiket">+{html.escape(d["tahmini_ucret"])}</span>'
                            '</div>'
                            f'<div style="font-size:0.75rem; margin-top:0.18rem;">'
                            f'{z_etiket} • {html.escape(d["teslimat_gunleri"])} • Köyler: {html.escape(koy_ozeti)}</div>'
                            '</div>'
                        )
                        st.markdown(d_html, unsafe_allow_html=True)

                        if st.button(
                            "Seçili Dağıtıcı" if secili_dist_mi else "Bu Dağıtıcıdan Satın Al",
                            key=f"sepet_dist_kart_sec_{d['id']}",
                            use_container_width=True,
                        ):
                            if not secili_dist_mi:
                                st.session_state["secili_sepet_dist_id"] = d["id"]
                                st.rerun()

                    dist_tutar = siparis_tutari_hesapla(sepet, "distributor", secili_dist)
                    st.markdown(
                        '<div class="siparis-ozet-kutusu" style="margin-top:0.45rem; margin-bottom:0.7rem;">'
                        f'<div style="display:flex; justify-content:space-between; font-size:0.86rem;"><span>Köy Ürün Bedeli</span><b>{dist_tutar["urun_toplami"]} ₺</b></div>'
                        f'<div style="display:flex; justify-content:space-between; font-size:0.84rem; color:var(--text-secondary);"><span>Dağıtıcı Tedarik &amp; Teslimat ({html.escape(secili_dist["ad"])})</span><b>+{dist_tutar["teslimat_ucreti"]} ₺</b></div>'
                        '<hr class="detay-bolum-cizgi"/>'
                        f'<div style="display:flex; justify-content:space-between; font-size:1.05rem; font-weight:800; color:var(--terracotta);"><span>Genel Toplam</span><span>{dist_tutar["genel_toplam"]} ₺</span></div>'
                        '</div>',
                        unsafe_allow_html=True,
                    )

                    with st.form("distributor_siparis_onay_formu"):
                        d_ad = st.text_input("Ad Soyad", placeholder="Örn: Ayşe Yılmaz", key="dist_siparis_ad")
                        d_tel = st.text_input("Telefon", placeholder="0 (5XX) XXX XX XX", key="dist_siparis_tel")
                        d_adres = st.text_area(
                            "Teslimat Adresi",
                            placeholder=f"{kullanici_sehri} açık teslimat adresiniz...",
                            height=74,
                            key="dist_siparis_adres",
                        )

                        dist_onayla_btn = st.form_submit_button("Distribütör ile Siparişi Onayla", use_container_width=True)
                        if dist_onayla_btn:
                            if d_ad.strip() == "" or d_tel.strip() == "" or d_adres.strip() == "":
                                st.warning("Lütfen Ad Soyad, Telefon ve Teslimat Adresi alanlarını doldurun.")
                            else:
                                siparis_no = f"ST-2026-{1001 + len(st.session_state['bildirimler'])}"
                                kalem_ozetleri = []
                                for k in sepet:
                                    b_etiket = "L" if k["birim"] == "lt" else k["birim"]
                                    kalem_ozetleri.append(f"{k['adet']} {b_etiket} {k['urun']}")

                                _, guncel_bildirimler = akilli_bildirim_yonlendir(
                                    sepet_kalemleri=sepet,
                                    teslimat_tipi="distributor",
                                    siparis_no=siparis_no,
                                    musteri_adi=d_ad,
                                    musteri_telefon=d_tel,
                                    toplam_tutar=dist_tutar["genel_toplam"],
                                    teslimat_adresi=d_adres,
                                    secili_distributor=secili_dist,
                                )
                                st.session_state["bildirimler"] = guncel_bildirimler

                                yeni_siparis = {
                                    "siparis_no": siparis_no,
                                    "teslimat_tipi": "distributor",
                                    "alici": d_ad.strip(),
                                    "telefon": d_tel.strip(),
                                    "teslimat": secili_dist["ad"],
                                    "teslimat_gunu": secili_dist["teslimat_gunleri"],
                                    "adres_not": d_adres.strip(),
                                    "kalem_ozetleri": kalem_ozetleri,
                                    "toplam_tl": dist_tutar["genel_toplam"],
                                }
                                st.session_state["siparisler"].append(yeni_siparis)
                                st.session_state["son_onaylanan_siparis"] = yeni_siparis
                                st.session_state["sepet"] = []
                                st.session_state["bekleyen_bildirim"] = f"Siparişiniz dağıtıcıya iletildi (#{siparis_no})."
                                st.rerun()

    if len(st.session_state["siparisler"]) > 0:
        st.markdown("---")
        st.markdown("#### Bu Oturumdaki Siparişleriniz")
        for gecmis in reversed(st.session_state["siparisler"]):
            gecmis_html = (
                '<div class="teslimat-bilgi" style="margin-bottom:0.5rem;">'
                '<div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:0.4rem;">'
                f'<b>#{html.escape(gecmis["siparis_no"])} — {html.escape(gecmis["alici"])}</b>'
                f'<span class="ucret-etiket">{gecmis["toplam_tl"]} ₺</span>'
                '</div>'
                f'<div style="font-size:0.8rem; color:var(--text-secondary);">'
                f'{html.escape(", ".join(gecmis["kalem_ozetleri"]))} • {html.escape(gecmis["teslimat"])} ({html.escape(gecmis["teslimat_gunu"])})'
                '</div>'
                '</div>'
            )
            st.markdown(gecmis_html, unsafe_allow_html=True)


def uretici_panelini_ciz(tum_ciftlikler):
    """
    Sadece 'uretici' rolüyle giriş yapmış kullanıcıya görünür.
    """
    ciftlik_adi = st.session_state["aktif_kullanici_adi"]
    ciftlik_bilgi = None
    for c in tum_ciftlikler:
        if c["ad"] == ciftlik_adi:
            ciftlik_bilgi = c
            break

    st.markdown(f"### Üretici Yönetim Panelim — {html.escape(ciftlik_adi)}")

    if ciftlik_bilgi is not None:
        st.markdown(
            '<div class="teslimat-bilgi" style="margin-bottom:1rem;">'
            f'<b>Konum:</b> {html.escape(ciftlik_bilgi["ilce"])}, {html.escape(ciftlik_bilgi["sehir"])} &nbsp;•&nbsp; '
            f'<b>Ziyaret Saatleri:</b> {html.escape(ciftlik_bilgi["ziyaret_saatleri"])}<br>'
            f'<b>Üretim Yöntemi:</b> {html.escape(ciftlik_bilgi["uretim_yontemi"])}<br>'
            f'<b>Aktif Ürünler:</b> {html.escape(", ".join(ciftlik_bilgi["urunler"]))}'
            '</div>',
            unsafe_allow_html=True,
        )

    tum_bildirimler = bildirimleri_getir()
    st.session_state["bildirimler"] = tum_bildirimler
    ozel_bildirimler = kullaniciya_ozel_bildirimleri_getir(
        tum_bildirimler, "uretici", ciftlik_adi
    )

    col_randevu, col_yonetim = st.columns([1.45, 1.0], gap="large")

    with col_randevu:
        okunmamis = okunmamis_bildirim_sayisi(ozel_bildirimler)
        st.markdown(f"#### Çiftliğinize Gelen Yerinden Alım Randevuları ({okunmamis} Yeni)")
        if len(ozel_bildirimler) == 0:
            st.info("Çiftliğiniz için henüz yerinden alım randevusu bulunmuyor.")
        else:
            for b in reversed(ozel_bildirimler):
                okundu_mu = b.get("okundu", False)
                kart_sinif = "bildirim-karti" if okundu_mu else "bildirim-karti bildirim-karti-yeni"
                durum_rozeti = '<span class="rozet-okundu">Onaylandı</span>' if okundu_mu else '<span class="rozet-yeni">Yeni</span>'
                urun_metni = ", ".join(b.get("urunler", []))

                b_html = (
                    f'<div class="{kart_sinif}">'
                    '<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.35rem;">'
                    f'<b>Randevu #{html.escape(b.get("siparis_no", ""))}</b>'
                    f'<span>{durum_rozeti} &nbsp;<span class="ucret-etiket">{b.get("toplam_tutar", 0)} ₺</span></span>'
                    '</div>'
                    f'<div style="font-size:0.83rem; line-height:1.55;">'
                    f'<b>Müşteri:</b> {html.escape(b.get("musteri_adi", ""))} ({html.escape(b.get("musteri_telefon", ""))})<br>'
                    f'<b>İstenen Ürünler:</b> {html.escape(urun_metni)}<br>'
                    f'<b>Geleceği Tarih / Saat:</b> {html.escape(b.get("gelme_tarihi_saati", "-"))}<br>'
                    f'<span style="font-size:0.75rem; color:var(--text-muted);">Kayıt Zamanı: {html.escape(b.get("tarih_damgasi", ""))}</span>'
                    '</div>'
                    '</div>'
                )
                st.markdown(b_html, unsafe_allow_html=True)

                if not okundu_mu:
                    if st.button("Randevuyu Onayla / Okundu İşaretle", key=f"uretici_oku_{b['id']}"):
                        st.session_state["bildirimler"] = bildirimi_okundu_isaretle(b["id"])
                        st.session_state["bekleyen_bildirim"] = f"#{b['siparis_no']} randevusu onaylandı."
                        st.rerun()

    with col_yonetim:
        st.markdown("#### Çiftlik Bilgilerini Güncelle")
        if ciftlik_bilgi is not None:
            with st.form("uretici_profil_guncelle"):
                yeni_saat = st.text_input("Ziyaret Saatleri", value=ciftlik_bilgi["ziyaret_saatleri"])
                yeni_urunler = st.multiselect(
                    "Satışta Olan Ürünleriniz",
                    options=tum_urun_listesini_al(),
                    default=ciftlik_bilgi["urunler"],
                )
                guncelle_btn = st.form_submit_button("Değişiklikleri Kaydet", use_container_width=True)
                if guncelle_btn:
                    if len(yeni_urunler) == 0:
                        st.warning("En az bir ürün seçili olmalıdır.")
                    else:
                        st.session_state["ciftlik_guncellemeleri"][ciftlik_adi] = {
                            "ziyaret_saatleri": yeni_saat.strip() or ciftlik_bilgi["ziyaret_saatleri"],
                            "urunler": list(yeni_urunler),
                        }
                        st.session_state["bekleyen_bildirim"] = "Çiftlik ürün ve ziyaret saatleri güncellendi."
                        st.rerun()


def dagitici_panelini_ciz(tum_distributorler):
    """
    Sadece 'dagitici' rolüyle giriş yapmış kullanıcıya görünür.
    """
    dist_adi = st.session_state["aktif_kullanici_adi"]
    dist_bilgi = None
    for d in tum_distributorler:
        if d["ad"] == dist_adi:
            dist_bilgi = d
            break

    st.markdown(f"### Dağıtıcı Yönetim Panelim — {html.escape(dist_adi)}")

    if dist_bilgi is not None:
        koyler = ", ".join(dist_bilgi.get("tedarik_koyleri", dist_bilgi.get("ulasabildigi_koyler", [])))
        sehirler = ", ".join(dist_bilgi.get("satis_sehirleri", dist_bilgi["aktif_sehirler"]))
        soguk_metin = "+4°C Soğuk Muhafaza Destekli" if dist_bilgi["soguk_zincir"] else "Doğal Havalandırmalı Araç"
        st.markdown(
            '<div class="teslimat-bilgi" style="margin-bottom:1rem;">'
            f'<b>Tedarik Yaptığınız Köyler/İlçeler:</b> {html.escape(koyler)}<br>'
            f'<b>Satış Yaptığınız Şehirler:</b> {html.escape(sehirler)}<br>'
            f'<b>Araç ve Teslimat:</b> {soguk_metin} • {html.escape(dist_bilgi["teslimat_gunleri"])} • Dağıtıcı Farkı: {html.escape(dist_bilgi["tahmini_ucret"])}'
            '</div>',
            unsafe_allow_html=True,
        )

    tum_bildirimler = bildirimleri_getir()
    st.session_state["bildirimler"] = tum_bildirimler
    ozel_bildirimler = kullaniciya_ozel_bildirimleri_getir(
        tum_bildirimler, "dagitici", dist_adi
    )

    col_siparisler, col_yonetim = st.columns([1.5, 1.0], gap="large")

    with col_siparisler:
        okunmamis = okunmamis_bildirim_sayisi(ozel_bildirimler)
        st.markdown(f"#### Müşteri Siparişleri ve Köy Tedarik Planı ({okunmamis} Yeni)")
        if len(ozel_bildirimler) == 0:
            st.info("Bölgeniz için henüz yeni müşteri siparişi bulunmuyor.")
        else:
            for b in reversed(ozel_bildirimler):
                okundu_mu = b.get("okundu", False)
                kart_sinif = "bildirim-karti" if okundu_mu else "bildirim-karti bildirim-karti-yeni"
                durum_rozeti = '<span class="rozet-okundu">Tedarik Planlandı</span>' if okundu_mu else '<span class="rozet-yeni">Yeni Sipariş</span>'

                tedarik_listesi = b.get("tedarik_listesi", b.get("kaynak_ciftlikler", []))
                tedarik_html_satirlari = ""
                for madde in tedarik_listesi:
                    tedarik_html_satirlari = tedarik_html_satirlari + f"<li>{html.escape(madde)}</li>"

                uretici_tutari = b.get("uretici_tutari", 0)
                dagitici_farki = b.get("dagitici_farki", 0)
                toplam_tutar = b.get("toplam_tutar", 0)

                b_html = (
                    f'<div class="{kart_sinif}">'
                    '<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.4rem;">'
                    f'<b>Sipariş #{html.escape(b.get("siparis_no", ""))}</b>'
                    f'<span>{durum_rozeti} &nbsp;<span class="ucret-etiket">Satış Toplamı: {toplam_tutar} ₺</span></span>'
                    '</div>'
                    '<div style="font-size:0.83rem; line-height:1.55;">'
                    '<b>1. Köyden / Çiftlikten Tedarik Edilecekler:</b>'
                    f'<ul style="margin:0.2rem 0 0.45rem 1.2rem; padding:0;">{tedarik_html_satirlari}</ul>'
                    f'<b>2. Teslim Edilecek Müşteri:</b> {html.escape(b.get("musteri_adi", ""))} ({html.escape(b.get("musteri_telefon", ""))})<br>'
                    f'<b>Teslimat Adresi:</b> {html.escape(b.get("teslimat_adresi", "-"))}<br>'
                    f'<b>3. Tutar Dağılımı:</b> Üretici Alış: {uretici_tutari} ₺ + Sizin Payınız: {dagitici_farki} ₺ = <b>{toplam_tutar} ₺</b><br>'
                    f'<span style="font-size:0.75rem; color:var(--text-muted);">Sipariş Zamanı: {html.escape(b.get("tarih_damgasi", ""))}</span>'
                    '</div>'
                    '</div>'
                )
                st.markdown(b_html, unsafe_allow_html=True)

                if not okundu_mu:
                    if st.button("Tedariki Onayla / Okundu İşaretle", key=f"dagitici_oku_{b['id']}"):
                        st.session_state["bildirimler"] = bildirimi_okundu_isaretle(b["id"])
                        st.session_state["bekleyen_bildirim"] = f"#{b['siparis_no']} tedarik ve satış siparişi onaylandı."
                        st.rerun()

    with col_yonetim:
        st.markdown("#### Tedarik ve Satış Bölgelerini Yönet")
        if dist_bilgi is not None:
            with st.form("dagitici_profil_guncelle"):
                mevcut_koyler = ", ".join(dist_bilgi.get("tedarik_koyleri", dist_bilgi.get("ulasabildigi_koyler", [])))
                yeni_koy_metni = st.text_input("Tedarik Yaptığınız Köyler (virgülle)", value=mevcut_koyler)
                yeni_sehirler = st.multiselect(
                    "Satış Yaptığınız Şehirler",
                    options=SEHIRLER,
                    default=dist_bilgi.get("satis_sehirleri", dist_bilgi["aktif_sehirler"]),
                )
                yeni_gunler = st.text_input("Teslimat Günleri", value=dist_bilgi["teslimat_gunleri"])
                kaydet_btn = st.form_submit_button("Bölgeleri Güncelle", use_container_width=True)
                if kaydet_btn:
                    if len(yeni_sehirler) == 0:
                        st.warning("En az bir satış şehri seçmelisiniz.")
                    else:
                        yeni_koyler = []
                        for parca in yeni_koy_metni.split(","):
                            temiz = parca.strip()
                            if temiz != "":
                                yeni_koyler.append(temiz)
                        st.session_state["distributor_guncellemeleri"][dist_adi] = {
                            "aktif_sehirler": list(yeni_sehirler),
                            "satis_sehirleri": list(yeni_sehirler),
                            "ulasabildigi_koyler": yeni_koyler,
                            "tedarik_koyleri": yeni_koyler,
                            "teslimat_gunleri": yeni_gunler.strip() or dist_bilgi["teslimat_gunleri"],
                        }
                        st.session_state["bekleyen_bildirim"] = "Dağıtıcı tedarik ve satış bölgeleri güncellendi."
                        st.rerun()


def giris_kayit_sayfasini_ciz(tum_ciftlikler, tum_distributorler):
    """
    Modern iki sütunlu (split-screen) Giriş Yap / Kayıt Ol kartı:
    - Sol Sütun: Doğal çiftlik fotoğrafı ve editoryal marka cümlesi
    - Sağ Sütun: Yumuşak geçişli Giriş Yap / Kayıt Ol sekmeleri ve
      açıklamalı Üreticiyim / Dağıtıcıyım seçilebilir kartları
    """
    _, col_kapsayici, _ = st.columns([0.12, 2.76, 0.12])
    with col_kapsayici:
        with st.container(key="giris_split_karti"):
            col_sol_gorsel, col_sag_form = st.columns([1.05, 1.35], gap="large")

            with col_sol_gorsel:
                sol_html = (
                    '<div class="giris-sol-panel">'
                    '<div class="giris-sol-ust-etiket">Şeffaf Toprak Ağı</div>'
                    '<h2 class="giris-sol-baslik">Topraktan sofraya, aracısız ve şeffaf.</h2>'
                    '<p class="giris-sol-metin">'
                    'Küçük köy çiftliklerindeki doğal üretimi ve köylerden bizzat ürün tedarik eden yerel dağıtıcıları aynı güven sofrasında buluşturuyoruz.'
                    '</p>'
                    '<div class="giris-sol-alt-cizgi">Doğal Üretim &nbsp;•&nbsp; Yerel Tedarik &nbsp;•&nbsp; Şeffaf Kaynak</div>'
                    '</div>'
                )
                st.markdown(sol_html, unsafe_allow_html=True)

            with col_sag_form:
                # Üstte yumuşak geçişli Giriş Yap / Kayıt Ol modu sekmeleri
                c_tab1, c_tab2 = st.columns(2, gap="small")
                with c_tab1:
                    if st.button("Giriş Yap", key="auth_tab_giris", use_container_width=True):
                        st.session_state["auth_modu"] = "giris"
                        st.rerun()
                with c_tab2:
                    if st.button("Kayıt Ol", key="auth_tab_kayit", use_container_width=True):
                        st.session_state["auth_modu"] = "kayit"
                        st.rerun()

                st.markdown('<div style="height:0.55rem;"></div>', unsafe_allow_html=True)
                st.caption("Devam etmek istediğiniz hesap türünü seçin:")

                # İki şık seçilebilir rol kartı (Üreticiyim / Dağıtıcıyım)
                secili_rol = st.session_state["secili_rol_karti"]
                u_ikon = ikon_uretici_svg()
                d_ikon = ikon_dagitici_svg()

                c_rol1, c_rol2 = st.columns(2, gap="small")
                with c_rol1:
                    u_sinif = "rol-secim-kart rol-secim-kart-aktif" if secili_rol == "uretici" else "rol-secim-kart"
                    st.markdown(
                        f'<div class="{u_sinif}">'
                        f'<div class="rol-kart-baslik">{u_ikon}<span>Üreticiyim</span></div>'
                        '<div class="rol-kart-aciklama">Kendi çiftliğimdeki ürünleri listelemek istiyorum.</div>'
                        '</div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        "Seçili: Üretici" if secili_rol == "uretici" else "Üretici Olarak Seç",
                        key="rol_sec_uretici",
                        use_container_width=True,
                    ):
                        st.session_state["secili_rol_karti"] = "uretici"
                        st.rerun()

                with c_rol2:
                    d_sinif = "rol-secim-kart rol-secim-kart-aktif" if secili_rol == "dagitici" else "rol-secim-kart"
                    st.markdown(
                        f'<div class="{d_sinif}">'
                        f'<div class="rol-kart-baslik">{d_ikon}<span>Dağıtıcıyım</span></div>'
                        '<div class="rol-kart-aciklama">Köylerden doğal ürün tedarik edip müşterilere ulaştırıyorum.</div>'
                        '</div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        "Seçili: Dağıtıcı" if secili_rol == "dagitici" else "Dağıtıcı Olarak Seç",
                        key="rol_sec_dagitici",
                        use_container_width=True,
                    ):
                        st.session_state["secili_rol_karti"] = "dagitici"
                        st.rerun()

                st.markdown('<div style="height:0.55rem;"></div>', unsafe_allow_html=True)
                auth_modu = st.session_state["auth_modu"]

                # Durum 1: Giriş Yap + Üretici
                if auth_modu == "giris" and secili_rol == "uretici":
                    with st.form("uretici_giris_formu"):
                        ciftlik_adlari = []
                        for c in tum_ciftlikler:
                            ciftlik_adlari.append(c["ad"])
                        secilen_ciftlik = st.selectbox("Çiftliğiniz", options=ciftlik_adlari, key="giris_ciftlik_sec")
                        u_sifre = st.text_input("Şifre", value="1234", type="password", key="giris_ciftlik_sifre")
                        u_giris_btn = st.form_submit_button("Üretici Hesabıma Giriş Yap", use_container_width=True)
                        if u_giris_btn:
                            if u_sifre.strip() == "":
                                st.warning("Lütfen şifre alanını doldurun.")
                            else:
                                st.session_state["user_role"] = "uretici"
                                st.session_state["aktif_kullanici_adi"] = secilen_ciftlik
                                st.session_state["aktif_sayfa"] = "Üretici Panelim"
                                st.session_state["bekleyen_bildirim"] = f"Hoş geldiniz, {secilen_ciftlik}."
                                st.rerun()

                # Durum 2: Giriş Yap + Dağıtıcı
                elif auth_modu == "giris" and secili_rol == "dagitici":
                    with st.form("dagitici_giris_formu"):
                        dist_adlari = []
                        for d in tum_distributorler:
                            dist_adlari.append(d["ad"])
                        secilen_dist = st.selectbox("Dağıtıcı Hesabınız", options=dist_adlari, key="giris_dist_sec")
                        d_sifre = st.text_input("Şifre", value="1234", type="password", key="giris_dist_sifre")
                        d_giris_btn = st.form_submit_button("Dağıtıcı Hesabıma Giriş Yap", use_container_width=True)
                        if d_giris_btn:
                            if d_sifre.strip() == "":
                                st.warning("Lütfen şifre alanını doldurun.")
                            else:
                                st.session_state["user_role"] = "dagitici"
                                st.session_state["aktif_kullanici_adi"] = secilen_dist
                                st.session_state["aktif_sayfa"] = "Dağıtıcı Panelim"
                                st.session_state["bekleyen_bildirim"] = f"Hoş geldiniz, {secilen_dist}."
                                st.rerun()

                # Durum 3: Kayıt Ol + Üretici
                elif auth_modu == "kayit" and secili_rol == "uretici":
                    with st.form("uretici_kayit_formu"):
                        ciftlik_adi = st.text_input("Çiftlik veya Üretici Adı", placeholder="Örn: Yeşilvadi Doğal Süt Çiftliği")
                        col_s, col_i = st.columns(2)
                        with col_s:
                            sehir = st.selectbox("Şehir", SEHIRLER, key="kayit_ciftlik_sehir")
                        with col_i:
                            ilce = st.text_input("İlçe / Köy", placeholder="Örn: Sapanca")

                        uretim_yontemi = st.text_input("Üretim Yöntemi", placeholder="Örn: GDO'suz yem, serbest gezen")
                        secilen_urunler = st.multiselect(
                            "Ürettiğiniz Ürünler",
                            options=tum_urun_listesini_al(),
                            default=["İnek Sütü", "Köy Peyniri"],
                        )
                        col_a, col_t = st.columns(2)
                        with col_a:
                            acik_adres = st.text_input("Açık Adres", placeholder="Yanık Köyü No: 5")
                        with col_t:
                            telefon = st.text_input("Telefon", placeholder="0 (5XX) XXX XX XX", key="kayit_ciftlik_tel")
                        hikaye = st.text_area("Kısa Çiftlik Hikâyesi", placeholder="Üretim ilkeleriniz hakkında birkaç cümle...", height=66)

                        kayit_gonder = st.form_submit_button("Üretici Kaydımı Tamamla", use_container_width=True)
                        if kayit_gonder:
                            if ciftlik_adi.strip() == "" or ilce.strip() == "" or len(secilen_urunler) == 0:
                                st.warning("Lütfen çiftlik adı, ilçe/köy ve en az bir ürün seçin.")
                            else:
                                yeni_ciftlik = yeni_ciftlik_sozlugu_olustur(
                                    tum_ciftlikler,
                                    ciftlik_adi,
                                    sehir,
                                    ilce,
                                    uretim_yontemi or "Doğal Köy Üretimi",
                                    secilen_urunler,
                                    acik_adres or f"{ilce}, {sehir}",
                                    telefon or "0 (264) 555 00 00",
                                    hikaye or f"{ilce} bölgesinde doğal ve katkısız köy üretimi yapıyoruz.",
                                )
                                st.session_state["eklenen_ciftlikler"].append(yeni_ciftlik)
                                st.session_state["secili_ciftlik_id"] = yeni_ciftlik["id"]
                                st.session_state["user_role"] = "uretici"
                                st.session_state["aktif_kullanici_adi"] = yeni_ciftlik["ad"]
                                st.session_state["aktif_sayfa"] = "Üretici Panelim"
                                st.session_state["bekleyen_bildirim"] = f"'{yeni_ciftlik['ad']}' kaydedildi."
                                st.rerun()

                # Durum 4: Kayıt Ol + Dağıtıcı
                else:
                    with st.form("dagitici_kayit_formu"):
                        dist_adi = st.text_input("Dağıtıcı / Yerel Tedarikçi Adı", placeholder="Örn: Marmara Köy Tedarikçisi")
                        aktif_sehirler = st.multiselect(
                            "Satış Yapacağınız Şehirler",
                            options=SEHIRLER,
                            default=["Sakarya", "İstanbul", "Kocaeli"],
                        )
                        koyler_metni = st.text_input(
                            "Tedarik Ettiğiniz Köyler / İlçeler (virgülle)",
                            placeholder="Örn: Sapanca, Akyazı, Geyve, Kandıra",
                        )
                        col_g1, col_g2 = st.columns(2)
                        with col_g1:
                            teslimat_gunleri = st.text_input("Teslimat Günleri", value="Salı ve Cuma")
                        with col_g2:
                            arac_tipi = st.text_input("Araç Tipi", value="+4°C Soğuk Muhafazalı Araç")

                        col_u1, col_u2 = st.columns(2)
                        with col_u1:
                            tahmini_ucret_tl = st.number_input("Dağıtıcı Farkı (₺)", min_value=25, max_value=400, value=85, step=5)
                        with col_u2:
                            dist_tel = st.text_input("Telefon", placeholder="0 (5XX) XXX XX XX", key="kayit_dist_tel")

                        soguk_zincir = st.checkbox("Soğuk Zincir Muhafazası Var (+4°C / -18°C)", value=True)

                        dist_kayit_btn = st.form_submit_button("Dağıtıcı Kaydımı Tamamla", use_container_width=True)
                        if dist_kayit_btn:
                            if dist_adi.strip() == "" or len(aktif_sehirler) == 0:
                                st.warning("Lütfen dağıtıcı adı ve en az bir satış şehri seçin.")
                            else:
                                koyler_listesi = []
                                for parca in koyler_metni.split(","):
                                    temiz = parca.strip()
                                    if temiz != "":
                                        koyler_listesi.append(temiz)
                                if len(koyler_listesi) == 0:
                                    koyler_listesi = list(aktif_sehirler)

                                yeni_dist = yeni_distributor_sozlugu_olustur(
                                    tum_distributorler,
                                    dist_adi,
                                    aktif_sehirler,
                                    koyler_listesi,
                                    soguk_zincir,
                                    teslimat_gunleri,
                                    tahmini_ucret_tl,
                                    12,
                                    arac_tipi,
                                    dist_tel or "0 (850) 444 00 00",
                                )
                                st.session_state["eklenen_distributorler"].append(yeni_dist)
                                st.session_state["user_role"] = "dagitici"
                                st.session_state["aktif_kullanici_adi"] = yeni_dist["ad"]
                                st.session_state["aktif_sayfa"] = "Dağıtıcı Panelim"
                                st.session_state["bekleyen_bildirim"] = f"'{yeni_dist['ad']}' kaydedildi."
                                st.rerun()


def ureticiler_sayfasini_ciz(tum_ciftlikler, tum_distributorler):
    """
    Cozy & Smooth editoryal 'Üreticiler' vitrini + Yerel Dağıtıcılar (Köy Tedarikçileri) ağı.
    """
    col_ara, col_sehir = st.columns([2.4, 1.0], gap="medium")
    with col_ara:
        arama_metni = st.text_input(
            "Üretici veya Ürün Ara",
            placeholder="Çiftlik adı, şehir, ilçe veya ürün ara (ör. Sapanca, Portakal, Keçi Sütü)...",
            key="vitrin_arama",
            label_visibility="collapsed",
        )
    with col_sehir:
        secilen_sehir = st.selectbox(
            "Şehir Filtresi",
            options=["Tüm Şehirler"] + SEHIRLER,
            key="vitrin_sehir",
            label_visibility="collapsed",
        )

    kategoriler_chip = [
        ("Tümü", "Tümü", "vitrin_kat_Tumu"),
        ("Et", "Et", "vitrin_kat_Et"),
        ("Süt", "Süt", "vitrin_kat_Sut"),
        ("Süt Ürünleri", "Süt Ürünleri", "vitrin_kat_SutUrunleri"),
        ("Sebze", "Sebze", "vitrin_kat_Sebze"),
        ("Meyve", "Meyve", "vitrin_kat_Meyve"),
    ]
    st.markdown('<div class="vitrin-chip-kutusu">', unsafe_allow_html=True)
    chip_sutunlari = st.columns(len(kategoriler_chip), gap="small")
    for indeks, (kat_deger, kat_etiket, kat_key) in enumerate(kategoriler_chip):
        with chip_sutunlari[indeks]:
            if st.button(kat_etiket, key=kat_key, use_container_width=True):
                st.session_state["vitrin_kategori"] = kat_deger
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    aktif_kat = st.session_state["vitrin_kategori"]
    arama_kucuk = arama_metni.strip().lower()
    filtrelenen_ciftlikler = []

    for ciftlik in tum_ciftlikler:
        if secilen_sehir != "Tüm Şehirler" and ciftlik["sehir"] != secilen_sehir:
            continue

        if aktif_kat != "Tümü":
            kat_urunleri = KATEGORI_URUNLERI.get(aktif_kat, [])
            kat_eslesti = False
            for u in ciftlik["urunler"]:
                if u in kat_urunleri:
                    kat_eslesti = True
                    break
            if not kat_eslesti:
                continue

        if arama_kucuk != "":
            aranacak_alanlar = (
                ciftlik["ad"]
                + " "
                + ciftlik["sehir"]
                + " "
                + ciftlik["ilce"]
                + " "
                + ciftlik["uretim_yontemi"]
                + " "
                + " ".join(ciftlik["urunler"])
            ).lower()
            if arama_kucuk not in aranacak_alanlar:
                continue

        filtrelenen_ciftlikler.append(ciftlik)

    banner_html = (
        '<div class="vitrin-ust-banner">'
        '<div>'
        '<div class="vitrin-ust-kicker">Doğal Üretici Ağı</div>'
        '<h2 class="vitrin-ust-baslik">Üreticiler ve Köy Çiftlikleri</h2>'
        '<p class="vitrin-ust-alt">'
        'Doğal üretim yöntemleriyle çalışan aile çiftliklerini inceleyin, hikâyelerini okuyun ve doğrudan yerinden ya da yerel dağıtıcılar aracılığıyla sipariş verin.'
        '</p>'
        '</div>'
        f'<span class="vitrin-sayac-hap">{len(filtrelenen_ciftlikler)} Doğal Üretici</span>'
        '</div>'
    )
    st.markdown(banner_html, unsafe_allow_html=True)

    konum_ikon = ikon_konum_svg()
    soguk_ikon = ikon_soguk_svg()
    yaprak_ikon = ikon_yaprak_svg()

    if len(filtrelenen_ciftlikler) == 0:
        st.info("Arama kriterlerinize uygun üretici bulunamadı.")
    else:
        for baslangic in range(0, len(filtrelenen_ciftlikler), 3):
            satir_ciftlikleri = filtrelenen_ciftlikler[baslangic : baslangic + 3]
            sutunlar = st.columns(3, gap="large")
            for sutun_indeks, ciftlik in enumerate(satir_ciftlikleri):
                hedef = sutunlar[sutun_indeks]
                with hedef:
                    gorsel_url = html.escape(ciftlik.get("gorsel", ""))
                    soguk_gereksinimi = soguk_zincir_gerekli_mi([], ciftlik["urunler"])
                    if soguk_gereksinimi:
                        sag_rozet_html = f'<span class="vitrin-rozet-sag vitrin-rozet-soguk">{soguk_ikon}Soğuk Zincir</span>'
                    else:
                        sag_rozet_html = f'<span class="vitrin-rozet-sag">{yaprak_ikon}Doğal Tarım</span>'

                    yorum_ozeti = ciftlik_yorum_ozeti_hesapla(ciftlik)
                    yorum_sayisi = yorum_ozeti["yorum_sayisi"]
                    gosterim_puani = yorum_ozeti["ortalama_puan"] if yorum_sayisi > 0 else ciftlik.get("puan", 4.9)
                    puan_rozet_metni = f"★ {gosterim_puani} ({yorum_sayisi})" if yorum_sayisi > 0 else "Yeni"

                    hap_etiketler = []
                    for urun in ciftlik["urunler"][:3]:
                        hap_etiketler.append(f'<span class="vitrin-hap">{html.escape(urun)}</span>')
                    if len(ciftlik["urunler"]) > 3:
                        hap_etiketler.append(f'<span class="vitrin-hap">+{len(ciftlik["urunler"]) - 3}</span>')
                    haplar_html = "".join(hap_etiketler)

                    kart_html = (
                        '<div class="vitrin-karti">'
                        '<div class="vitrin-foto-cerceve">'
                        '<div class="vitrin-foto-kapsayici">'
                        f'<img class="vitrin-foto" src="{gorsel_url}" alt="{html.escape(ciftlik["ad"])}"/>'
                        f'<span class="vitrin-rozet-sol">{konum_ikon}{html.escape(ciftlik["ilce"])}, {html.escape(ciftlik["sehir"])}</span>'
                        f'{sag_rozet_html}'
                        '</div>'
                        '</div>'
                        '<div class="vitrin-govde">'
                        '<div class="vitrin-meta-ust">'
                        f'<span class="vitrin-yontem" title="{html.escape(ciftlik["uretim_yontemi"])}">{html.escape(ciftlik["uretim_yontemi"])}</span>'
                        f'<span class="vitrin-puan">{puan_rozet_metni}</span>'
                        '</div>'
                        f'<div class="vitrin-ad">{html.escape(ciftlik["ad"])}</div>'
                        f'<div class="vitrin-hikaye">{html.escape(ciftlik["hikaye"])}</div>'
                        f'<div class="vitrin-hap-satir">{haplar_html}</div>'
                        '</div>'
                        '</div>'
                    )
                    st.markdown(kart_html, unsafe_allow_html=True)

                    if st.button(
                        "Çiftliği İncele ve Ürünlere Bak",
                        key=f"vitrin_incele_{ciftlik['id']}",
                        use_container_width=True,
                    ):
                        st.session_state["secili_ciftlik_id"] = ciftlik["id"]
                        st.session_state["vitrinden_geldi"] = True
                        st.session_state["aktif_sayfa"] = "Harita"
                        st.rerun()

    st.markdown('<div style="height:1rem;"></div>', unsafe_allow_html=True)
    st.markdown("### Yerel Dağıtıcılar (Köy Tedarikçileri)")
    st.caption("Köylerden doğal ürünleri bizzat satın alıp bulunduğunuz şehre ulaştıran yerel tedarikçilerimiz.")
    for baslangic in range(0, len(tum_distributorler), 2):
        satir_distler = tum_distributorler[baslangic : baslangic + 2]
        dist_sutunlar = st.columns(2, gap="large")
        for sutun_indeks, d in enumerate(satir_distler):
            with dist_sutunlar[sutun_indeks]:
                if d["soguk_zincir"]:
                    rozet = f'<span class="soguk-rozet">{soguk_ikon}Soğuk Muhafaza Destekli</span>'
                else:
                    rozet = f'<span class="standart-rozet">{yaprak_ikon}Doğal Tedarik</span>'

                koyler = ", ".join(d.get("tedarik_koyleri", d.get("ulasabildigi_koyler", []))[:6])
                satis_listesi = d.get("satis_sehirleri", d["aktif_sehirler"])
                sehirler_ozet = ", ".join(satis_listesi[:6])
                if len(satis_listesi) > 6:
                    sehirler_ozet = sehirler_ozet + f" (+{len(satis_listesi) - 6})"

                dist_kart_html = (
                    '<div class="dagitici-vitrin-karti">'
                    '<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.45rem;">'
                    f'<b style="font-size:0.98rem;">{html.escape(d["ad"])}</b>'
                    f'<span class="ucret-etiket">+{html.escape(d["tahmini_ucret"])}</span>'
                    '</div>'
                    f'<div style="margin-bottom:0.55rem;">{rozet}</div>'
                    f'<div style="color:var(--text-secondary);"><b>Tedarik Yaptığı Köyler:</b> {html.escape(koyler)}</div>'
                    f'<div style="color:var(--text-secondary);"><b>Satış Yaptığı Şehirler:</b> {html.escape(sehirler_ozet)}</div>'
                    f'<div style="color:var(--text-secondary);"><b>Teslimat Günleri:</b> {html.escape(d["teslimat_gunleri"])}</div>'
                    '</div>'
                )
                st.markdown(dist_kart_html, unsafe_allow_html=True)


def nasil_calisir_sayfasini_ciz():
    """
    Üst menüdeki 'Nasıl Çalışır?' sekmesini cozy editoryal kartlarla çizer.
    """
    st.markdown("### Şeffaf Toprak Nasıl Çalışır?")
    st.caption("Köydeki doğal üretici ile şehirdeki tüketici arasındaki güven köprüsü.")
    adim1, adim2, adim3 = st.columns(3, gap="large")

    with adim1:
        st.markdown(
            '<div class="nasil-adim-karti">'
            '<span class="nasil-adim-no">1. Adım</span>'
            '<h4 style="margin:0 0 0.45rem 0;">Üreticini Bul</h4>'
            '<p style="font-size:0.89rem; color:var(--text-secondary); line-height:1.58; margin:0;">Konumunu ve aradığın doğal ürünleri seç. '
            'Şehrinde yoksa sistem otomatik olarak ürünün yetiştiği köy çiftliklerini haritada ve listede gösterir.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
    with adim2:
        st.markdown(
            '<div class="nasil-adim-karti">'
            '<span class="nasil-adim-no">2. Adım</span>'
            '<h4 style="margin:0 0 0.45rem 0;">Sepetine Ekle</h4>'
            '<p style="font-size:0.89rem; color:var(--text-secondary); line-height:1.58; margin:0;">Beğendiğin çiftlikten ihtiyacın olan miktarı seçip doğrudan sepete ekleyerek sipariş veya randevu hazırlayabilirsin.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
    with adim3:
        st.markdown(
            '<div class="nasil-adim-karti">'
            '<span class="nasil-adim-no">3. Adım</span>'
            '<h4 style="margin:0 0 0.45rem 0;">Yerinden Al veya Dağıtıcıdan Satın Al</h4>'
            '<p style="font-size:0.89rem; color:var(--text-secondary); line-height:1.58; margin:0;">Dilersen çiftlikten yerinden al, dilersen o köylere ulaşan yerel dağıtıcının ürünü üreticiden alıp kapına ulaştırmasını seç.</p>'
            '</div>',
            unsafe_allow_html=True,
        )


def main():
    """
    Uygulamanın ana akışını yöneten başlangıç fonksiyonu.
    """
    oturum_durumunu_baslat()
    tum_ciftlikler, tum_distributorler = guncel_verileri_birlestir()

    tum_bildirimler = bildirimleri_getir()
    st.session_state["bildirimler"] = tum_bildirimler
    rol = st.session_state["user_role"]
    ozel_bildirimler = kullaniciya_ozel_bildirimleri_getir(
        tum_bildirimler, rol, st.session_state["aktif_kullanici_adi"]
    )
    panel_okunmamis = okunmamis_bildirim_sayisi(ozel_bildirimler)

    ozel_css_yukle(st.session_state["aktif_sayfa"], st.session_state["tema"], panel_okunmamis)

    if st.session_state["bekleyen_bildirim"] != "":
        st.toast(st.session_state["bekleyen_bildirim"])
        st.session_state["bekleyen_bildirim"] = ""

    ust_menuyu_goster()

    aktif_sayfa = st.session_state["aktif_sayfa"]

    if aktif_sayfa == "Üreticiler":
        ureticiler_sayfasini_ciz(tum_ciftlikler, tum_distributorler)
        return

    if aktif_sayfa == "Nasıl Çalışır?":
        nasil_calisir_sayfasini_ciz()
        return

    if aktif_sayfa == "Üretici Panelim" and rol == "uretici":
        uretici_panelini_ciz(tum_ciftlikler)
        return

    if aktif_sayfa == "Dağıtıcı Panelim" and rol == "dagitici":
        dagitici_panelini_ciz(tum_distributorler)
        return

    if aktif_sayfa == "Sepet" and rol == "musteri":
        varsayilan_sehir = st.session_state.get("kullanici_sehri_secim", SEHIRLER[0])
        sepet_sayfasini_ciz(tum_distributorler, varsayilan_sehir)
        return

    if aktif_sayfa == "Giriş Yap / Kayıt Ol":
        giris_kayit_sayfasini_ciz(tum_ciftlikler, tum_distributorler)
        return

    # Ana 3 sütunlu Harita görünümü
    col_sol, col_harita, col_detay = st.columns([0.92, 1.96, 1.14], gap="medium")

    with col_sol:
        with st.container(key="sol_panel"):
            kullanici_sehri, secilen_urunler = sol_filtre_panelini_ciz()

            filtre_sonucu = akilli_ciftlik_filtrele(tum_ciftlikler, kullanici_sehri, secilen_urunler)
            filtrelenmis_ciftlikler = list(filtre_sonucu["ciftlikler"])

            gecerli_idler = []
            for c in filtrelenmis_ciftlikler:
                gecerli_idler.append(c["id"])

            if st.session_state.get("vitrinden_geldi") and st.session_state.get("secili_ciftlik_id") is not None:
                hedef_id = st.session_state["secili_ciftlik_id"]
                if hedef_id not in gecerli_idler:
                    for c in tum_ciftlikler:
                        if c["id"] == hedef_id:
                            filtrelenmis_ciftlikler.append(c)
                            gecerli_idler.append(c["id"])
                            break

            if "secili_ciftlik_id" not in st.session_state or st.session_state["secili_ciftlik_id"] not in gecerli_idler:
                if len(gecerli_idler) > 0:
                    st.session_state["secili_ciftlik_id"] = gecerli_idler[0]
                else:
                    st.session_state["secili_ciftlik_id"] = None

    with col_harita:
        if filtre_sonucu["bolge_disi_var_mi"]:
            eksik_urunler = filtre_sonucu["sehirde_olmayan_urunler"]
            eksik_metni = ""
            if len(eksik_urunler) > 0:
                eksik_metni = f" <b>({html.escape(', '.join(eksik_urunler))})</b>"
            st.markdown(
                f'<div class="akilli-uyari">{html.escape(filtre_sonucu["bilgi_mesaji"])}{eksik_metni}</div>',
                unsafe_allow_html=True,
            )

        fol_harita = harita_olustur(
            filtrelenmis_ciftlikler,
            kullanici_sehri,
            st.session_state["secili_ciftlik_id"],
        )

        harita_cikti = st_folium(
            fol_harita,
            height=470,
            use_container_width=True,
            returned_objects=["last_object_clicked"],
            key="ana_harita",
        )

        st.markdown(
            '<div class="harita-alt-aciklama">'
            '<span><span class="harita-nokta" style="background:#2F6B35;"></span>Şehrinizdeki Çiftlik</span>'
            '<span><span class="harita-nokta" style="background:#D97706;"></span>Üretici Bölge</span>'
            '<span><span class="harita-nokta" style="background:#C93B2B;"></span>Seçili Çiftlik</span>'
            '<span><span class="harita-nokta" style="background:#2B7BBB;"></span>Konumunuz</span>'
            '</div>',
            unsafe_allow_html=True,
        )

        tiklanan = harita_cikti.get("last_object_clicked") if harita_cikti else None
        onceki_tiklama = st.session_state.get("son_harita_tiklama")
        if tiklanan is not None and tiklanan != onceki_tiklama:
            st.session_state["son_harita_tiklama"] = tiklanan
            bulunan_id = haritadan_tiklanan_ciftligi_bul(tiklanan, filtrelenmis_ciftlikler)
            if bulunan_id is not None and bulunan_id != st.session_state["secili_ciftlik_id"]:
                st.session_state["secili_ciftlik_id"] = bulunan_id
                st.rerun()

        harita_alti_ciftlik_listesini_ciz(
            filtrelenmis_ciftlikler,
            kullanici_sehri,
            st.session_state["secili_ciftlik_id"],
        )

    with col_detay:
        if len(filtrelenmis_ciftlikler) == 0:
            st.warning("Görüntülenecek çiftlik bulunamadı.")
        else:
            secili_ciftlik = filtrelenmis_ciftlikler[0]
            for c in filtrelenmis_ciftlikler:
                if c["id"] == st.session_state["secili_ciftlik_id"]:
                    secili_ciftlik = c
                    break

            ciftlik_detay_kartini_ciz(
                secili_ciftlik,
                kullanici_sehri,
                secilen_urunler,
                tum_distributorler,
            )


if __name__ == "__main__":
    main()
