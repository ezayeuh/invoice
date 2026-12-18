import streamlit as st
import pandas as pd
from datetime import datetime
import base64
import html

st.set_page_config(page_title="Auto Invoice & Bukti Transaksi KCW", layout="wide")


def terbilang(n):
    angka = [
        "",
        "Satu",
        "Dua",
        "Tiga",
        "Empat",
        "Lima",
        "Enam",
        "Tujuh",
        "Delapan",
        "Sembilan",
        "Sepuluh",
        "Sebelas",
    ]
    n = int(round(float(n)))
    if n < 0:
        return "Minus " + terbilang(-n)
    if n == 0:
        return ""
    if n < 12:
        return angka[n]
    elif n < 20:
        return terbilang(n - 10) + " Belas"
    elif n < 100:
        sisa = terbilang(n % 10)
        return f"{angka[n // 10]} Puluh {sisa}".strip()
    elif n < 200:
        sisa = terbilang(n - 100)
        return f"Seratus {sisa}".strip()
    elif n < 1000:
        sisa = terbilang(n % 100)
        return f"{angka[n // 100]} Ratus {sisa}".strip()
    elif n < 2000:
        sisa = terbilang(n - 1000)
        return f"Seribu {sisa}".strip()
    elif n < 1000000:
        ribuan = terbilang(n // 1000)
        sisa = terbilang(n % 1000)
        return f"{ribuan} Ribu {sisa}".strip()
    elif n < 1000000000:
        jutaan = terbilang(n // 1000000)
        sisa = terbilang(n % 1000000)
        return f"{jutaan} Juta {sisa}".strip()
    elif n < 1000000000000:
        milyaran = terbilang(n // 1000000000)
        sisa = terbilang(n % 1000000000)
        return f"{milyaran} Milyar {sisa}".strip()
    else:
        return str(n)


def format_rupiah(angka):
    return f"Rp {float(angka):,.0f}".replace(",", ".")


def clean_filename(text):
    return "".join(c for c in str(text) if c.isalnum() or c in (" ", "_", "-")).strip().replace(" ", "_")


qris_direct_url = "https://lh3.googleusercontent.com/d/1ieFAk4P8UMt_I0Ue30ztC7JPX9RTi1Rz"

# --- CSS GLOBAL ---
st.markdown(
    """
    <style>
    .preview-box * { box-sizing: border-box; }
    .preview-box { 
        width: 100%; 
        max-width: 680px; 
        aspect-ratio: 1 / 1.414;
        margin: auto; 
        padding: 25px 35px; 
        border: 1px solid #e0e0e0; 
        border-top: 10px solid #008CBA;
        border-radius: 8px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1); 
        font-size: 13.5px; 
        line-height: 20px; 
        font-family: 'Segoe UI', Arial, sans-serif; 
        color: #333; 
        background-color: #fff; 
        overflow-x: hidden;
    }
    .header-title { text-align: center; font-weight: 900; font-size: 24px; color: #005f8c; margin-bottom: 4px; letter-spacing: 0.5px; }
    .sub-title { text-align: center; font-weight: bold; font-size: 13.5px; background-color: #008CBA; color: #fff; margin-bottom: 15px; padding: 6px; border-radius: 4px; }
    table.main-table { width: 100%; border-collapse: collapse; margin-bottom: 12px; font-size: 13.5px; table-layout: fixed; word-wrap: break-word; }
    table.main-table td, table.main-table th { padding: 7px 8px; vertical-align: top; border: 1px solid #ddd; }
    table.main-table th { background-color: #008CBA; color: #ffffff; border: 1px solid #007a99; }
    .no-border td { border: none; padding: 3px 6px; }
    .signature-box { margin-top: 25px; display: flex; justify-content: space-between; text-align: center; font-size: 13.5px; }
    .footer-note { margin-top: 15px; font-size: 10px; text-align: center; font-style: italic; color: #666; border-top: 1px dashed #ccc; padding-top: 8px; }
    .label-header { color: #005f8c; font-weight: bold; font-size: 14px; text-transform: uppercase; margin-bottom: 4px; display: inline-block;}

    /* --- STYLE BUKTI TRANSAKSI (21cm x 8cm SEIMBANG + URAIAN MULTI-BARIS) --- */
    .kwitansi-box * { box-sizing: border-box; }
    .kwitansi-box {
        width: 21cm;
        max-width: 100%;
        height: 8cm;
        margin: auto;
        padding: 8px 14px;
        background: linear-gradient(180deg, #eef6fc 0%, #f7fbff 100%);
        border: 1.5px solid #2b6cb0;
        border-radius: 6px;
        box-shadow: 0 3px 10px rgba(0, 50, 100, 0.1);
        font-family: 'Segoe UI', Arial, sans-serif;
        color: #1a365d;
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }
    .kwitansi-kop {
        text-align: center;
        border-bottom: 1.5px double #2b6cb0;
        padding-bottom: 3px;
        margin-bottom: 7px;
        flex-shrink: 0;
    }
    .kwitansi-kop-nama {
        font-size: 14px;
        font-weight: 900;
        color: #1e4e8c;
        letter-spacing: 0.5px;
        line-height: 1.15;
    }
    .kwitansi-kop-alamat {
        font-size: 8.5px;
        color: #2c5282;
        margin-top: 1px;
        line-height: 1.15;
    }
    .kwitansi-grid {
        display: grid;
        grid-template-columns: 128px 1fr;
        column-gap: 12px;
        flex: 1;
        min-height: 0;
    }
    .kwitansi-left {
        border-right: 1.5px dashed #6390c4;
        padding-right: 10px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 100%;
    }
    .kwitansi-title-vert {
        text-align: center;
        font-weight: 900;
        font-size: 10.5px;
        letter-spacing: 0.8px;
        color: #1e4e8c;
        border: 1.5px solid #2b6cb0;
        background-color: #dcebfa;
        padding: 3px 4px;
        border-radius: 3px;
        margin-bottom: 7px;
        line-height: 1.15;
    }
    .kwitansi-metode-list {
        font-size: 10.5px;
        line-height: 1.6;
    }
    .kwitansi-nominal-wrap {
        padding-bottom: 2px;
    }
    .kwitansi-nominal-box {
        background-color: #dcebfa;
        border: 1.5px solid #2b6cb0;
        border-radius: 4px;
        padding: 5px 7px;
        font-size: 12px;
        font-weight: 900;
        color: #102a43;
        text-align: left;
        margin-top: 2px;
    }
    .kwitansi-right {
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        gap: 8px;
        height: 100%;
        min-width: 0;
    }
    .kwitansi-fields {
        padding-top: 1px;
    }
    .kwitansi-row {
        display: flex;
        align-items: baseline;
        margin-bottom: 7px;
        font-size: 10.5px;
        line-height: 1.25;
    }
    .kwitansi-row.row-multiline {
        align-items: flex-start;
        margin-bottom: 4px;
    }
    .kwitansi-row:last-child {
        margin-bottom: 0;
    }
    .kwitansi-label {
        width: 110px;
        flex-shrink: 0;
        font-weight: 600;
        color: #1a365d;
    }
    .kwitansi-colon {
        width: 8px;
        flex-shrink: 0;
        font-weight: bold;
    }
    .kwitansi-val {
        flex: 1;
        border-bottom: 1px solid #2b6cb0;
        padding: 1px 5px 2px 5px;
        min-height: 16px;
        font-weight: 600;
        color: #0f294a;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .kwitansi-val-multiline {
        flex: 1;
        border-bottom: 1px solid #2b6cb0;
        padding: 1px 5px 2px 5px;
        min-height: 30px;
        max-height: 54px;
        font-weight: 600;
        color: #0f294a;
        white-space: normal;
        word-break: break-word;
        line-height: 1.28;
        overflow: hidden;
    }
    .kwitansi-terbilang-box {
        background-color: #e3f0fc;
        border: 1px solid #90cdf4;
        border-left: 3px solid #1e4e8c;
        padding: 2px 7px;
        font-style: italic;
        font-weight: 600;
        border-radius: 3px;
        font-size: 10px;
    }
    .kwitansi-ttd-grid {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        font-size: 9.8px;
        line-height: 1.2;
        text-align: center;
        margin-top: auto;
    }
    .kwitansi-ttd-col-kiri {
        width: 46%;
    }
    .kwitansi-ttd-col-kanan {
        width: 50%;
    }
    .kwitansi-ttd-space {
        height: 38px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .stempel-lunas {
        display: inline-block;
        color: #1d4ed8;
        border: 1.8px solid #1d4ed8;
        border-radius: 4px;
        padding: 1.5px 9px;
        font-weight: 900;
        font-size: 10px;
        letter-spacing: 1.4px;
        transform: rotate(-10deg);
        background-color: rgba(219, 234, 254, 0.88);
    }
    .kwitansi-rek-bar {
        font-size: 7.8px;
        line-height: 1.15;
        color: #1e4e8c;
        background-color: #e3f0fc;
        border-radius: 3px;
        padding: 2px 6px;
        margin-top: 2px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    @media print {
        @page {
            size: A4 portrait;
            margin: 0;
        }
        * {
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_print_button(html_content, filename, styles_extra="", page_padding="10mm"):
    js_content = html_content.replace("\n", " ").replace("\r", "").replace('"', '\\"')
    js_print_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
    body {{ margin: 0; padding: 0; font-family: Arial, sans-serif; }}
    .btn-print {{
        background-color: #008CBA; border: none; color: white; padding: 12px 24px;
        text-align: center; text-decoration: none; display: block; font-size: 16px;
        font-weight: bold; margin: 0; cursor: pointer; border-radius: 6px;
        width: 100%; box-shadow: 0 4px 6px rgba(0,0,0,0.1); transition: 0.3s;
    }}
    .btn-print:hover {{ background-color: #007399; }}
    </style>
    </head>
    <body>
    <button class="btn-print" onclick="printDoc()">🖨️ CETAK DOKUMEN SEKARANG (PRINT)</button>
    <script>
    function printDoc() {{
        var printWindow = window.open('', '_blank');
        printWindow.document.write('<html><head><meta charset="utf-8"><title>{filename}</title>');
        printWindow.document.write('<style>');
        printWindow.document.write('* {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}');
        printWindow.document.write('@page {{ size: A4 portrait; margin: 0; }} ');
        printWindow.document.write('body {{ font-family: "Segoe UI", Arial, sans-serif; color: #333; padding: {page_padding}; margin: 0; font-size: 13.5px; line-height: 20px; }} ');
        printWindow.document.write('.preview-box {{ width: 100% !important; max-width: 100% !important; border: none !important; border-top: 10px solid #008CBA !important; box-shadow: none !important; padding: 10px !important; margin: 0 !important; border-radius: 0 !important; }} ');
        printWindow.document.write('.header-title {{ text-align: center; font-weight: 900; font-size: 24px; color: #005f8c; margin-bottom: 4px; letter-spacing: 0.5px; }} ');
        printWindow.document.write('.sub-title {{ text-align: center; font-weight: bold; font-size: 13.5px; background-color: #008CBA !important; color: #fff !important; margin-bottom: 15px; padding: 6px; border-radius: 4px; }} ');
        printWindow.document.write('table.main-table {{ width: 100%; border-collapse: collapse; margin-bottom: 12px; font-size: 13.5px; table-layout: fixed; word-wrap: break-word; }} ');
        printWindow.document.write('table.main-table td, table.main-table th {{ padding: 7px 8px; vertical-align: top; border: 1px solid #ddd; }} ');
        printWindow.document.write('table.main-table th {{ background-color: #008CBA !important; color: #ffffff !important; border: 1px solid #007a99; }} ');
        printWindow.document.write('.no-border td {{ border: none; padding: 3px 6px; }} ');
        printWindow.document.write('.signature-box {{ margin-top: 25px; display: flex; justify-content: space-between; text-align: center; font-size: 13.5px; }} ');
        printWindow.document.write('.footer-note {{ margin-top: 15px; font-size: 10px; text-align: center; font-style: italic; color: #666; border-top: 1px dashed #ccc; padding-top: 8px; }}');
        printWindow.document.write('.label-header {{ color: #005f8c; font-weight: bold; font-size: 14px; text-transform: uppercase; margin-bottom: 4px; display: inline-block; }}');
        printWindow.document.write(`{styles_extra}`);
        printWindow.document.write('</style></head><body onload="document.title=&quot;{filename}&quot;; window.print(); window.close();">');
        printWindow.document.write("{js_content}");
        printWindow.document.write('</body></html>');
        printWindow.document.close();
    }}
    </script>
    </body>
    </html>
    """
    b64_iframe = base64.b64encode(js_print_code.encode("utf-8")).decode("utf-8")
    st.markdown(
        f'<iframe src="data:text/html;base64,{b64_iframe}" width="100%" height="70" style="border:none; overflow:hidden;" scrolling="no"></iframe>',
        unsafe_allow_html=True,
    )


tab_invoice, tab_bukti = st.tabs(
    ["📄 Invoice Club Renang (Excel)", "🧾 Bukti Transaksi"]
)

# =====================================================================
# TAB 1: INVOICE CLUB RENANG (FORMAT EXCEL: NO, HARI, TANGGAL, NAMA SISWA, JUMLAH)
# =====================================================================
with tab_invoice:
    col_input, col_preview = st.columns([1, 2])

    jml_peserta = 0
    total_bayar = 0.0

    with col_input:
        st.header("📂 1. Upload Data")
        uploaded_file = st.file_uploader("Upload Excel (.xlsx/.xls)", type=["xlsx", "xls"])

        st.header("📝 2. Pengaturan")
        status_pembayaran = st.radio("Status Dokumen", ["LUNAS", "BELUM LUNAS"], horizontal=True)

        default_club_name = "Nama Club..."
        if uploaded_file is not None:
            try:
                df_raw = pd.read_excel(uploaded_file, header=None)
                header_row_idx = -1
                for i in range(min(20, len(df_raw))):
                    row_str = df_raw.iloc[i].astype(str).str.upper().values
                    if any("NAMA" in str(val) for val in row_str) and (
                        any("HARGA" in str(val) for val in row_str)
                        or any("JUMLAH" in str(val) for val in row_str)
                    ):
                        header_row_idx = i
                        break

                if header_row_idx != -1:
                    df_raw.columns = df_raw.iloc[header_row_idx]
                    df = df_raw.iloc[header_row_idx + 1 :].reset_index(drop=True)

                    col_nama = [col for col in df.columns if "NAMA" in str(col).upper()]
                    col_nominal = [
                        col
                        for col in df.columns
                        if "JUMLAH" in str(col).upper() or "HARGA" in str(col).upper()
                    ]

                    if col_nama and col_nominal:
                        valid_rows = df[df[col_nama[0]].notna()].copy()
                        valid_rows = valid_rows[
                            ~valid_rows[col_nama[0]]
                            .astype(str)
                            .str.contains("JUMLAH|NAMA|TOTAL", case=False, na=False)
                        ]
                        jml_peserta = len(valid_rows)

                        cleaned_nominal = (
                            valid_rows[col_nominal[0]]
                            .astype(str)
                            .str.replace(r"[^0-9]", "", regex=True)
                        )
                        cleaned_nominal = pd.to_numeric(
                            cleaned_nominal, errors="coerce"
                        ).fillna(0)
                        total_bayar = float(cleaned_nominal.sum())
                    else:
                        jml_peserta = max(0, len(df_raw) - 1)
                        total_bayar = 0.0
                else:
                    jml_peserta = max(0, len(df_raw) - 1)
                    total_bayar = 0.0

                st.success(
                    f"✅ Data Terbaca! Peserta: **{jml_peserta}** | Total Tagihan: **{format_rupiah(total_bayar)}**"
                )
                default_club_name = (
                    uploaded_file.name.replace(".xlsx", "")
                    .replace(".xls", "")
                    .replace("REKAP KEHADIRAN", "")
                    .replace("LAPORAN KEHADIRAN", "")
                    .replace("OKTOBER 2026", "")
                    .strip()
                    .upper()
                )
            except Exception as e:
                st.error(f"Gagal membaca Excel: {e}")

        no_invoice = st.text_input(
            "No. Invoice",
            f"INV-KCW-{datetime.today().year}-{datetime.today().month:02d}-XXX",
        )
        tgl_bayar = st.date_input("Tanggal Dokumen", datetime.today())
        nama_club = st.text_input("Nama Club Renang", default_club_name)
        nama_pj = st.text_input("Nama Penanggung Jawab", "Bpk/Ibu ...")
        no_kontak = st.text_input("Nomor Kontak", "-")

        keterangan_tabel = st.text_input(
            "Keterangan di Tabel", "Pembayaran bulanan club renang"
        )
        periode = st.text_input("Periode Latihan", "Oktober 2026")
        total_bayar = st.number_input("Total Pembayaran Akhir (Rp)", value=float(total_bayar))

        if status_pembayaran == "LUNAS":
            metode = st.radio(
                "Metode Pembayaran", ["Tunai", "Transfer", "QRIS"], horizontal=True
            )
            referensi = st.text_input("Keterangan / Ref. Pembayaran", "-")
        else:
            metode = "Transfer"
            referensi = "-"

        petugas = st.text_input("Penerima/Petugas", "Admin KCW")

    teks_terbilang = ((terbilang(total_bayar) or "Nol") + " Rupiah").strip().title()
    cb_tunai = "&#9745;" if metode == "Tunai" else "&#9744;"
    cb_transfer = "&#9745;" if metode == "Transfer" else "&#9744;"
    cb_qris = "&#9745;" if metode == "QRIS" else "&#9744;"

    safe_filename_inv = f"{clean_filename(nama_club)}_{clean_filename(no_invoice)}.pdf"

    if status_pembayaran == "LUNAS":
        judul_dokumen = (
            "BUKTI PEMBAYARAN BULANAN CLUB RENANG <br> INVOICE PEMBAYARAN DITERIMA"
        )
        label_status = '<span style="background-color: #28a745 !important; color: white !important; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important;">LUNAS &check;</span>'
        label_tanggal = "TANGGAL PEMBAYARAN"
        label_penerima = "DITERIMA DARI:"
        teks_penutup = "Terima kasih telah memilih Kaumpandak City Waterpark sebagai tempat latihan club renang Anda."
        teks_footer = "Dokumen ini merupakan bukti pembayaran yang sah setelah pembayaran diterima oleh pihak pengelola."

        metode_pembayaran_html = f"""<table class="no-border" style="margin-bottom: 8px;"><tr><td width="30%"><strong>METODE PEMBAYARAN</strong></td><td width="5%">:</td><td>{cb_tunai} Tunai &nbsp;&nbsp; {cb_transfer} Transfer &nbsp;&nbsp; {cb_qris} QRIS</td></tr><tr><td>Keterangan / Ref. Pembayaran</td><td>:</td><td>{referensi}</td></tr><tr><td><strong>TOTAL DIBAYAR</strong></td><td>:</td><td><strong style="color: #008CBA !important; font-size: 14.5px;">{format_rupiah(total_bayar)}</strong></td></tr><tr><td><strong>Terbilang</strong></td><td>:</td><td><em>{teks_terbilang}</em></td></tr></table>"""
        info_pembayaran_html = ""
        penutup_html = f"""<p style="margin-top:10px; margin-bottom: 10px; font-weight: bold; color: #005f8c !important;">{teks_penutup}</p>"""
    else:
        judul_dokumen = (
            "TAGIHAN PEMBAYARAN BULANAN CLUB RENANG <br> INVOICE MENUNGGU PEMBAYARAN"
        )
        label_status = '<span style="background-color: #dc3545 !important; color: white !important; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important;">BELUM LUNAS &#9203;</span>'
        label_tanggal = "TANGGAL INVOICE"
        label_penerima = "DITAGIHKAN KEPADA:"
        teks_penutup = "Terima kasih atas perhatian dan kerjasamanya."
        teks_footer = "Dokumen ini merupakan rincian tagihan resmi yang diterbitkan oleh manajemen Kaumpandak City Waterpark."

        metode_pembayaran_html = f"""<table class="no-border" style="margin-bottom: 8px;"><tr><td width="30%"><strong>TOTAL TAGIHAN</strong></td><td width="5%">:</td><td><strong style="color: #dc3545 !important; font-size: 14.5px;">{format_rupiah(total_bayar)}</strong></td></tr><tr><td><strong>Terbilang</strong></td><td>:</td><td><em>{teks_terbilang}</em></td></tr></table>"""

        info_pembayaran_html = f"""<p style="margin-top:6px; margin-bottom: 4px; font-weight: bold;">Mohon segera melakukan pelunasan tagihan melalui informasi pembayaran di bawah ini:</p><table style="width: 100%; border-collapse: collapse; background-color: #f4f9fc !important; border: 1px solid #cce4ec; border-left: 5px solid #008CBA !important; margin-bottom: 10px;"><tr><td style="width: 55%; padding: 10px 12px; vertical-align: top; border: none; border-right: 1px solid #cce4ec; font-size: 12px; line-height: 18px;"><div style="font-weight: bold; color: #005f8c !important; margin-bottom: 4px;">&#128179; TRANSFER BANK:</div>&bull; Bank BCA<br>&bull; No. Rek: <b>1234567890</b><br>&bull; a.n. Kaumpandak City Waterpark</td><td style="width: 45%; padding: 10px 12px; vertical-align: top; border: none; text-align: center; font-size: 12px;"><div style="font-weight: bold; color: #005f8c !important; margin-bottom: 4px;">&#128241; PEMBAYARAN QRIS:</div><img src="{qris_direct_url}" width="48" style="border: 1px solid #ccc; padding: 2px; background: #fff; border-radius: 4px;"><br><span style="font-size: 8.5px; color: #666;">Scan untuk Membayar</span></td></tr></table>"""
        penutup_html = f"""<p style="margin-top:8px; margin-bottom: 8px;">{teks_penutup}</p>"""

    isi_invoice = f"""<div class="preview-box"><div class="header-title">KAUMPANDAK CITY WATERPARK</div><div class="sub-title">{judul_dokumen}</div><table class="no-border" style="margin-bottom: 12px;"><tr><td width="30%"><strong>NO. INVOICE</strong></td><td width="5%">:</td><td>{no_invoice}</td></tr><tr><td><strong>STATUS PEMBAYARAN</strong></td><td>:</td><td>{label_status}</td></tr><tr><td><strong>{label_tanggal}</strong></td><td>:</td><td>{tgl_bayar.strftime("%d %b %Y")}</td></tr></table><span class="label-header">{label_penerima}</span><table class="no-border" style="margin-bottom: 12px; border-left: 3px solid #008CBA; background-color: #fcfcfc !important;"><tr><td width="30%">Nama Club Renang</td><td width="5%">:</td><td><strong>{nama_club}</strong></td></tr><tr><td>Nama Penanggung Jawab</td><td>:</td><td>{nama_pj}</td></tr><tr><td>Nomor Kontak</td><td>:</td><td>{no_kontak}</td></tr></table><span class="label-header">RINCIAN PEMBAYARAN:</span><table class="main-table"><tr><th width="8%" style="text-align: center; white-space: nowrap;">NO.</th><th width="37%">KETERANGAN</th><th width="15%" style="text-align: center;">PESERTA</th><th width="15%" style="text-align: center;">PERIODE</th><th width="25%" style="text-align: right; padding-right: 15px;">TOTAL</th></tr><tr><td style="text-align: center;">1</td><td>{keterangan_tabel}</td><td style="text-align: center;">{jml_peserta} orang</td><td style="text-align: center;">{periode}</td><td style="text-align: right; padding-right: 15px;">{format_rupiah(total_bayar)}</td></tr></table>{metode_pembayaran_html}{info_pembayaran_html}{penutup_html}<div class="signature-box"><div><p>PENERIMA / PETUGAS</p><br><br><br><p>( <strong>{petugas}</strong> )</p></div><div><p>PENGELOLA KAUMPANDAK CITY WATERPARK</p><br><br><br><p>( ........................................ )</p></div></div><div class="footer-note">{teks_footer}</div></div>"""

    with col_preview:
        st.header("📄 3. Preview & Cetak")
        render_print_button(isi_invoice, safe_filename_inv, page_padding="10mm")
        st.markdown(isi_invoice, unsafe_allow_html=True)


# =====================================================================
# TAB 2: BUKTI TRANSAKSI (21cm x 8cm SEIMBANG + URAIAN MULTI-BARIS)
# =====================================================================
with tab_bukti:
    col_k_input, col_k_preview = st.columns([1, 2])

    with col_k_input:
        st.header("🧾 1. Input Bukti Transaksi")
        no_bukti = st.text_input("No. Bukti Transaksi", "")
        telah_terima_dari = st.text_input("Telah terima dari", "")

        mode_hitung_kw = st.radio(
            "Perhitungan Jumlah Rp",
            ["Hitung Otomatis (Orang x Harga)", "Input Nominal Langsung"],
            horizontal=True,
        )

        uraian_kegiatan = st.text_area(
            "Uraian Pembayaran",
            f"Kegiatan Renang - Tgl {datetime.today().strftime('%d %B %Y')}",
            height=68,
        )

        if mode_hitung_kw == "Hitung Otomatis (Orang x Harga)":
            c_org, c_hrg = st.columns(2)
            with c_org:
                jml_orang_kw = st.number_input("Jumlah Orang", min_value=0, value=37, step=1)
            with c_hrg:
                harga_orang_kw = st.number_input("Harga / Orang (Rp)", min_value=0, value=15000, step=1000)
            nominal_kwitansi = float(jml_orang_kw * harga_orang_kw)
            st.info(f"Rincian: **{jml_orang_kw} Orang x {format_rupiah(harga_orang_kw)}** = **{format_rupiah(nominal_kwitansi)}**")
            rincian_pembayaran_teks = f"{uraian_kegiatan}\n{jml_orang_kw} Orang x {format_rupiah(harga_orang_kw)}"
        else:
            jml_orang_kw = 0
            nominal_kwitansi = float(
                st.number_input("Jumlah Rp", min_value=0.0, value=555000.0, step=5000.0)
            )
            rincian_pembayaran_teks = uraian_kegiatan

        terbilang_otomatis = ((terbilang(nominal_kwitansi) or "Nol") + " Rupiah").strip()
        banyaknya_uang = st.text_input("Banyaknya Uang", value=terbilang_otomatis)

        metode_kw = st.radio(
            "Metode Bayar", ["Transfer", "QRIS", "Tunai"], index=2, horizontal=True
        )
        kota_kw = st.text_input("Kota", "Bogor")
        tgl_kw = st.date_input("Tanggal Bukti Transaksi", datetime.today())
        nama_konsumen = st.text_input("Nama Konsumen / Customer", "")
        nama_penerima_kw = st.text_input("Hormat Kami / Penerima", "Admin KCW")
        tampilkan_stempel_lunas = st.checkbox("Tampilkan Stempel LUNAS", value=True)
        tampilkan_info_rekening_kw = st.checkbox("Sertakan Info Transfer Bank & QRIS", value=False)

    cb_kw_transfer = "&#9745;" if metode_kw == "Transfer" else "&#9744;"
    cb_kw_qris = "&#9745;" if metode_kw == "QRIS" else "&#9744;"
    cb_kw_tunai = "&#9745;" if metode_kw == "Tunai" else "&#9744;"

    stempel_html = (
        '<div class="stempel-lunas">LUNAS</div>' if tampilkan_stempel_lunas else ""
    )

    info_rek_kw_html = ""
    if tampilkan_info_rekening_kw:
        info_rek_kw_html = f"""<div class="kwitansi-rek-bar"><b>Rek BCA:</b> 1234567890 a.n. Kaumpandak City Waterpark &nbsp;|&nbsp; <a href="{qris_direct_url}" target="_blank" style="color: #1e4e8c; text-decoration: underline;">QRIS</a></div>"""

    no_kw_display = html.escape(no_bukti) if no_bukti else "&nbsp;"
    penerima_kw_display = html.escape(telah_terima_dari) if telah_terima_dari else "&nbsp;"
    rincian_kw_display = (
        html.escape(rincian_pembayaran_teks).replace("\n", "<br>")
        if rincian_pembayaran_teks
        else "&nbsp;"
    )
    konsumen_kw_display = html.escape(nama_konsumen) if nama_konsumen else "............................"
    petugas_kw_display = html.escape(nama_penerima_kw) if nama_penerima_kw else "............................"
    tgl_kw_str = tgl_kw.strftime("%d %B %Y")

    isi_kwitansi = (
        f'<div class="kwitansi-box">'
        f'<div class="kwitansi-kop">'
        f'<div class="kwitansi-kop-nama">KAUMPANDAK CITY WATERPARK</div>'
        f'<div class="kwitansi-kop-alamat">Jl. Setu Sela Rw. 01 Rt. 06 Rt. 03 Karadenan, Cibinong - Bogor.</div>'
        f'</div>'
        f'<div class="kwitansi-grid">'
        f'<div class="kwitansi-left">'
        f'<div>'
        f'<div class="kwitansi-title-vert">BUKTI<br>TRANSAKSI</div>'
        f'<div class="kwitansi-metode-list">'
        f'<div>{cb_kw_transfer} <strong>Transfer</strong></div>'
        f'<div>{cb_kw_qris} <strong>QRIS</strong></div>'
        f'<div>{cb_kw_tunai} <strong>Tunai</strong></div>'
        f'</div>'
        f'</div>'
        f'<div class="kwitansi-nominal-wrap">'
        f'<div style="font-size: 9px; font-weight: 700; color: #1e4e8c;">Jumlah Rp.</div>'
        f'<div class="kwitansi-nominal-box">{format_rupiah(nominal_kwitansi)}</div>'
        f'</div>'
        f'</div>'
        f'<div class="kwitansi-right">'
        f'<div class="kwitansi-fields">'
        f'<div class="kwitansi-row"><div class="kwitansi-label">No.</div><div class="kwitansi-colon">:</div><div class="kwitansi-val">{no_kw_display}</div></div>'
        f'<div class="kwitansi-row"><div class="kwitansi-label">Telah terima dari</div><div class="kwitansi-colon">:</div><div class="kwitansi-val">{penerima_kw_display}</div></div>'
        f'<div class="kwitansi-row"><div class="kwitansi-label">Banyaknya Uang</div><div class="kwitansi-colon">:</div><div class="kwitansi-val kwitansi-terbilang-box">{html.escape(banyaknya_uang)}</div></div>'
        f'<div class="kwitansi-row row-multiline"><div class="kwitansi-label">Untuk Pembayaran</div><div class="kwitansi-colon">:</div><div class="kwitansi-val-multiline">{rincian_kw_display}</div></div>'
        f'</div>'
        f'<div class="kwitansi-ttd-grid">'
        f'<div class="kwitansi-ttd-col-kiri">'
        f'<div>Tanda terima,<br>Konsumen / Customer</div>'
        f'<div class="kwitansi-ttd-space">&nbsp;</div>'
        f'<div>( <strong>{konsumen_kw_display}</strong> )</div>'
        f'</div>'
        f'<div class="kwitansi-ttd-col-kanan">'
        f'<div style="margin-bottom: 1px;">{html.escape(kota_kw)}, {tgl_kw_str}</div>'
        f'<div>Hormat Kami,</div>'
        f'<div class="kwitansi-ttd-space">{stempel_html}</div>'
        f'<div>( <strong>{petugas_kw_display}</strong> )</div>'
        f'</div>'
        f'</div>'
        f'{info_rek_kw_html}'
        f'</div>'
        f'</div>'
        f'</div>'
    )

    kwitansi_print_css = """
    .kwitansi-box { width: 21cm !important; max-width: 21cm !important; height: 8cm !important; padding: 8px 13px; background: #eef6fc !important; border: 1.5px solid #2b6cb0 !important; border-radius: 5px; font-family: "Segoe UI", Arial, sans-serif; color: #1a365d; display: flex; flex-direction: column; overflow: hidden; }
    .kwitansi-kop { text-align: center; border-bottom: 1.5px double #2b6cb0 !important; padding-bottom: 3px; margin-bottom: 6px; flex-shrink: 0; }
    .kwitansi-kop-nama { font-size: 14px; font-weight: 900; color: #1e4e8c !important; letter-spacing: 0.5px; line-height: 1.15; }
    .kwitansi-kop-alamat { font-size: 8.5px; color: #2c5282 !important; line-height: 1.15; }
    .kwitansi-grid { display: grid; grid-template-columns: 126px 1fr; column-gap: 11px; flex: 1; min-height: 0; }
    .kwitansi-left { border-right: 1.5px dashed #6390c4 !important; padding-right: 9px; display: flex; flex-direction: column; justify-content: space-between; height: 100%; }
    .kwitansi-title-vert { text-align: center; font-weight: 900; font-size: 10px; letter-spacing: 0.8px; color: #1e4e8c !important; border: 1.5px solid #2b6cb0 !important; background-color: #dcebfa !important; padding: 2px 4px; border-radius: 3px; margin-bottom: 6px; line-height: 1.15; }
    .kwitansi-metode-list { font-size: 10px; line-height: 1.55; }
    .kwitansi-nominal-wrap { padding-bottom: 2px; }
    .kwitansi-nominal-box { background-color: #dcebfa !important; border: 1.5px solid #2b6cb0 !important; border-radius: 4px; padding: 4px 6px; font-size: 11.5px; font-weight: 900; color: #102a43 !important; margin-top: 2px; }
    .kwitansi-right { display: flex; flex-direction: column; justify-content: flex-start; gap: 7px; height: 100%; min-width: 0; }
    .kwitansi-fields { padding-top: 1px; }
    .kwitansi-row { display: flex; align-items: baseline; margin-bottom: 6px; font-size: 10.2px; line-height: 1.22; }
    .kwitansi-row.row-multiline { align-items: flex-start; margin-bottom: 3px; }
    .kwitansi-row:last-child { margin-bottom: 0; }
    .kwitansi-label { width: 106px; flex-shrink: 0; font-weight: 600; }
    .kwitansi-colon { width: 8px; flex-shrink: 0; font-weight: bold; }
    .kwitansi-val { flex: 1; border-bottom: 1px solid #2b6cb0 !important; padding: 1px 5px 2px 5px; min-height: 15px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .kwitansi-val-multiline { flex: 1; border-bottom: 1px solid #2b6cb0 !important; padding: 1px 5px 2px 5px; min-height: 28px; max-height: 50px; font-weight: 600; white-space: normal; word-break: break-word; line-height: 1.25; overflow: hidden; }
    .kwitansi-terbilang-box { background-color: #e3f0fc !important; border: 1px solid #90cdf4 !important; border-left: 3px solid #1e4e8c !important; padding: 2px 6px; font-style: italic; font-weight: 600; border-radius: 3px; font-size: 9.8px; }
    .kwitansi-ttd-grid { display: flex; justify-content: space-between; align-items: flex-end; font-size: 9.5px; line-height: 1.18; text-align: center; margin-top: auto; }
    .kwitansi-ttd-col-kiri { width: 46%; }
    .kwitansi-ttd-col-kanan { width: 50%; }
    .kwitansi-ttd-space { height: 34px; display: flex; align-items: center; justify-content: center; }
    .stempel-lunas { display: inline-block; color: #1d4ed8 !important; border: 1.8px solid #1d4ed8 !important; border-radius: 4px; padding: 1.5px 8px; font-weight: 900; font-size: 9.8px; letter-spacing: 1.4px; transform: rotate(-10deg); background-color: #dbeafe !important; }
    .kwitansi-rek-bar { font-size: 7.5px; line-height: 1.15; color: #1e4e8c !important; background-color: #e3f0fc !important; border-radius: 3px; padding: 2px 6px; margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    """

    safe_filename_kw = f"Bukti_Transaksi_{clean_filename(telah_terima_dari)}_{clean_filename(no_bukti or tgl_kw.strftime('%Y%m%d'))}.pdf"

    with col_k_preview:
        st.header("🧾 2. Preview & Cetak Bukti Transaksi")
        render_print_button(
            isi_kwitansi, safe_filename_kw, kwitansi_print_css, page_padding="3mm 5mm"
        )
        st.markdown(isi_kwitansi, unsafe_allow_html=True)
