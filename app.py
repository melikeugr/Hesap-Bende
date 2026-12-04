import streamlit as st

st.set_page_config(
    page_title="Çal MYO Gıda Teknolojisi Not Ortalama Hesaplayıcı",
    page_icon="🌾",
    layout="wide",
)

# PAÜ Başarı Notu Tablosu (100'lük puan -> Harf, Katsayı, Durum)
PAU_HARF_TABLOSU = [
    ("A1", 95, 100, 4.00, "Geçer Not"),
    ("A2", 90, 94, 3.75, "Geçer Not"),
    ("A3", 85, 89, 3.50, "Geçer Not"),
    ("B1", 80, 84, 3.25, "Geçer Not"),
    ("B2", 75, 79, 3.00, "Geçer Not"),
    ("B3", 70, 74, 2.75, "Geçer Not"),
    ("C1", 65, 69, 2.50, "Geçer Not"),
    ("C2", 60, 64, 2.25, "Geçer Not"),
    ("D1", 55, 59, 2.00, "Koşullu Geçer"),
    ("D2", 50, 54, 1.75, "Koşullu Geçer"),
    ("F1", 0, 49, 0.00, "Başarısız"),
]


def puan_to_harf(puan: float):
    puan_yuvarlak = round(puan)
    for harf, alt, ust, katsayi, durum in PAU_HARF_TABLOSU:
        if alt <= puan_yuvarlak <= ust:
            return harf, katsayi, durum
    if puan_yuvarlak > 100:
        return "A1", 4.00, "Geçer Not"
    return "F1", 0.00, "Başarısız"


def gerekli_final_hesapla(vize: float, vize_oran: float, final_oran: float, hedef_puan: float):
    if final_oran <= 0:
        return None
    vize_katki = vize * (vize_oran / 100.0)
    gereken = (hedef_puan - vize_katki) / (final_oran / 100.0)
    return gereken


st.title("🌾 Çal MYO Gıda Teknolojisi Not Ortalama Hesaplayıcı")
st.caption("Pamukkale Üniversitesi Çal Meslek Yüksekokulu • Gıda Teknolojisi Programı için Vize/Final ve Harf Notu Hesaplayıcı")

tab1, tab2, tab3 = st.tabs([
    "📊 Ders Notu & Gerekli Final",
    "🎯 Harf Hedefleri Tablosu",
    "📚 Dönem Ortalaması (GANO)",
])

# --- SEKME 1: DERS NOTU VE GEREKLİ FİNAL ---
with tab1:
    col_ayar, col_not = st.columns([1, 1.2], gap="large")

    with col_ayar:
        st.subheader("1. Ağırlık ve Geçme Barajı")
        vize_oran = st.slider("Vize Ağırlığı (%)", min_value=10, max_value=80, value=40, step=5)
        final_oran = 100 - vize_oran
        st.info(f"Final Ağırlığı: **%{final_oran}**")

        hedef_gecme = st.number_input(
            "Hedef Geçme Puanı (100 üzerinden)",
            min_value=0.0,
            max_value=100.0,
            value=50.0,
            step=1.0,
            help="D2/Koşullu geçer başlangıcı için 50, C2/Geçer not başlangıcı için 60 girebilirsiniz.",
        )

    with col_not:
        st.subheader("2. Sınav Notların")
        vize_not = st.number_input("Vize Notu", min_value=0.0, max_value=100.0, value=65.0, step=0.5)
        final_girildi_mi = st.checkbox("Final notum açıklandı", value=True)

        if final_girildi_mi:
            final_not = st.number_input("Final Notu", min_value=0.0, max_value=100.0, value=70.0, step=0.5)
            ortalama = vize_not * (vize_oran / 100.0) + final_not * (final_oran / 100.0)
            harf, katsayi, durum = puan_to_harf(ortalama)

            st.divider()
            m1, m2, m3 = st.columns(3)
            m1.metric("Ham Ortalama", f"{ortalama:.2f}")
            m2.metric("Harf Notu", harf)
            m3.metric("Katsayı", f"{katsayi:.2f}")

            if durum == "Geçer Not":
                st.success(f"Sonuç: **{durum}** ({harf}) — Tebrikler, dersi geçtin!")
            elif durum == "Koşullu Geçer":
                st.warning(f"Sonuç: **{durum}** ({harf}) — Genel ortalaman (GANO) şartına dikkat et.")
            else:
                st.error(f"Sonuç: **{durum}** ({harf}) — Bütünleme / tekrar gerekebilir.")
        else:
            st.divider()
            gereken_final = gerekli_final_hesapla(vize_not, vize_oran, final_oran, hedef_gecme)
            st.metric("Hedef İçin Gereken Final", f"{gereken_final:.2f}" if gereken_final is not None else "-")

            if gereken_final is not None:
                if gereken_final <= 0:
                    st.success(f"Vize puanın zaten **{hedef_gecme:.1f}** barajını karşılıyor! Finalden **0** alsan bile hedef puanı geçiyorsun.")
                elif gereken_final <= 100:
                    st.info(f"**{hedef_gecme:.1f}** ortalama için finalden en az **{gereken_final:.2f}** puan almalısın.")
                else:
                    max_mumkun = vize_not * (vize_oran / 100.0) + 100.0 * (final_oran / 100.0)
                    st.error(
                        f"Finalden 100 alsan bile ulaşabileceğin en yüksek ortalama **{max_mumkun:.2f}** "
                        f"(hedef **{hedef_gecme:.1f}** için **{gereken_final:.2f}** final gerekiyor)."
                    )

# --- SEKME 2: HARF HEDEFLERİ TABLOSU ---
with tab2:
    st.subheader("Hangi Harf İçin Kaç Final Lazım?")
    vize_tablo = st.number_input("Referans Vize Notu", min_value=0.0, max_value=100.0, value=60.0, step=1.0, key="ref_vize")

    satirlar = []
    for harf, alt, ust, katsayi, durum in PAU_HARF_TABLOSU:
        req = gerekli_final_hesapla(vize_tablo, vize_oran, final_oran, float(alt))
        if req is None:
            final_durum = "-"
        elif req <= 0:
            final_durum = "0 (Garanti)"
        elif req > 100:
            final_durum = f"{req:.1f} (100 üstü — Zor/İmkansız)"
        else:
            final_durum = f"{req:.1f}"

        satirlar.append({
            "Harf": harf,
            "Puan Aralığı": f"{alt}-{ust}",
            "Katsayı": f"{katsayi:.2f}",
            "Durum": durum,
            f"Gerekli Final (Vize %{vize_oran} / Final %{final_oran})": final_durum,
        })

    st.dataframe(satirlar, use_container_width=True, hide_index=True)

# --- SEKME 3: DÖNEM ORTALAMASI (GANO) ---
with tab3:
    st.subheader("Kredili Dönem / Genel Ortalama Hesaplayıcı")
    ders_sayisi = st.number_input("Ders Sayısı", min_value=1, max_value=15, value=5, step=1)

    harf_katsayi_map = {h: k for h, _, _, k, _ in PAU_HARF_TABLOSU}
    harf_secenekleri = list(harf_katsayi_map.keys())

    toplam_kredi = 0.0
    toplam_agirlik = 0.0

    for i in range(int(ders_sayisi)):
        c1, c2, c3 = st.columns([2.5, 1, 1.5])
        with c1:
            st.text_input(f"Ders {i+1} Adı", value=f"Gıda Ders {i+1}", key=f"ders_adi_{i}")
        with c2:
            kredi = st.number_input("AKTS / Kredi", min_value=1.0, max_value=30.0, value=3.0, step=0.5, key=f"kredi_{i}")
        with c3:
            secilen_harf = st.selectbox("Harf Notu", options=harf_secenekleri, index=5, key=f"harf_{i}")

        katsayi = harf_katsayi_map[secilen_harf]
        toplam_kredi += kredi
        toplam_agirlik += kredi * katsayi

    gano = (toplam_agirlik / toplam_kredi) if toplam_kredi > 0 else 0.0
    st.divider()
    g1, g2 = st.columns(2)
    g1.metric("Toplam Kredi / AKTS", f"{toplam_kredi:.1f}")
    g2.metric("Ortalama (4,00 Üzerinden)", f"{gano:.2f}")