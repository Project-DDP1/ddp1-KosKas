"""KosKas - Pencatat dan analisis pengeluaran anak kos.

Jalankan dengan:  streamlit run app.py
"""

import base64
import json
import random
from calendar import monthrange
from datetime import date, timedelta
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import auth

# ---------------------------------------------------------------------------
# Konfigurasi
# ---------------------------------------------------------------------------
st.set_page_config(page_title="KosKas", page_icon="💸", layout="wide")

DATA_DIR = Path("data")
def file_expenses() -> Path:
    return auth.folder_user(st.session_state["user"]) / "expenses.csv"


def file_settings() -> Path:
    return auth.folder_user(st.session_state["user"]) / "settings.json"

KATEGORI = ["Makan", "Transport", "Jajan", "Kuliah", "Hiburan", "Kos", "Lainnya"]
WARNA = {
    "Makan": "#2B2B2B",
    "Transport": "#7E9DBB",
    "Jajan": "#B9CDDF",
    "Kuliah": "#4F6F8F",
    "Hiburan": "#CECECE",
    "Kos": "#8A8788",
    "Lainnya": "#E3DDD6",
}
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
BULAN_SINGKAT = [b[:3] for b in BULAN]

# (label tombol, catatan, nominal, kategori)
PRESET = [
    ("Warteg Rp 15rb", "Warteg", 15000, "Makan"),
    ("Kopi Rp 20rb", "Kopi", 20000, "Jajan"),
    ("Air Galon Rp 6rb", "Air galon", 6000, "Makan"),
    ("Laundry Rp 25rb", "Laundry", 25000, "Lainnya"),
]

AMBANG_PERINGATAN = 0.8  # peringatan muncul di 80% budget

# TODO: ganti dengan data anggota kelompok
TIM = [
    {"nama": "Aqiila Putri Khairunnisa", "peran": "Lead Developer & Product Designer",
     "github": "https://github.com/aqiila-putri"},
    {"nama": "Khaalishaa Fatih Lengkoano", "peran": "Data & Analisis Keuangan",
     "github": "https://github.com/khaalishaaFL-00"},
    {"nama": "Michael Bryan Prajogo", "peran": "Backend & Penyimpanan Data",
     "github": "https://github.com/Tikuskeju"},
]

SUMBU_RP = "replace(format(datum.value, ','), regexp(',', 'g'), '.')"   # 1,800,000 -> 1.800.000

def rp(angka) -> str:
    """Format angka ke Rupiah, contoh: 1850000 -> Rp 1.850.000"""
    return "Rp " + f"{int(round(angka)):,}".replace(",", ".")


# ---------------------------------------------------------------------------
# Penyimpanan data (CSV + JSON)
# ---------------------------------------------------------------------------
def load_expenses() -> pd.DataFrame:
    kolom = ["id", "tanggal", "catatan", "kategori", "nominal"]
    if file_expenses().exists():
        df = pd.read_csv(file_expenses())
    else:
        df = pd.DataFrame(columns=kolom)
    df["tanggal"] = pd.to_datetime(df["tanggal"])
    df["catatan"] = df["catatan"].fillna("").astype(str)
    df["nominal"] = df["nominal"].astype(int)
    df["id"] = df["id"].astype(int)
    return df


def save_expenses(df: pd.DataFrame) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    out = df.copy()
    out["tanggal"] = out["tanggal"].dt.strftime("%Y-%m-%d")
    out.to_csv(file_expenses(), index=False)


def tambah_pengeluaran(tanggal, nominal, kategori, catatan) -> None:
    df = load_expenses()
    id_baru = int(df["id"].max()) + 1 if len(df) else 1
    baris = pd.DataFrame([{
        "id": id_baru,
        "tanggal": pd.Timestamp(tanggal),
        "catatan": catatan.strip(),
        "kategori": kategori,
        "nominal": int(nominal),
    }])
    save_expenses(pd.concat([df, baris], ignore_index=True))

def ubah_pengeluaran(id_baris, tanggal, nominal, kategori, catatan) -> None:
        df = load_expenses()
        baris = df["id"] == id_baris
        df.loc[baris, "tanggal"] = pd.Timestamp(tanggal)
        df.loc[baris, "nominal"] = int(nominal)
        df.loc[baris, "kategori"] = kategori
        df.loc[baris, "catatan"] = catatan.strip()
        save_expenses(df)

def format_angka(angka: int) -> str:
    """1500000 -> '1.500.000' (titik pemisah ribuan)."""
    return f"{angka:,}".replace(",", ".")


def ke_angka(teks: str, boleh_negatif: bool = False) -> int:
    """'1.500.000' -> 1500000. Karakter selain angka diabaikan."""
    digit = "".join(ch for ch in str(teks) if ch.isdigit())
    nilai = int(digit) if digit else 0
    return -nilai if boleh_negatif and str(teks).strip().startswith("-") else nilai


def _rapikan_rupiah(key: str, boleh_negatif: bool) -> None:
    nilai = ke_angka(st.session_state[key], boleh_negatif)
    st.session_state[key] = format_angka(nilai) if nilai or st.session_state[key].strip() else ""


def input_rupiah(label: str, key: str, nilai: int = 0, boleh_negatif: bool = False, **kw) -> int:
    """Kolom angka yang otomatis diberi titik ribuan saat ditulis (1500000 jadi 1.500.000)."""
    if key not in st.session_state:
        st.session_state[key] = format_angka(nilai)
    st.text_input(label, key=key, placeholder="0", on_change=_rapikan_rupiah,
                  args=(key, boleh_negatif), **kw)
    return ke_angka(st.session_state[key], boleh_negatif)

def titik_otomatis() -> None:
    """Pasang skrip kecil: kolom berlabel '(Rp)' langsung diberi titik ribuan saat diketik."""
    kode = r"""
    (function () {
      const doc = window.parent.document;
      if (doc.getElementById('skrip-titik-rupiah')) return;
      const s = doc.createElement('script');
      s.id = 'skrip-titik-rupiah';
      s.textContent = String.raw`
        document.addEventListener('input', function (e) {
          const el = e.target;
          if (!el || el.tagName !== 'INPUT') return;
          const label = el.getAttribute('aria-label') || '';
          if (!/\(Rp\)\s*$/.test(label)) return;
          const raw = el.value;
          const boleh_minus = label.indexOf('Setor') === 0;
          const minus = boleh_minus && raw.trim().startsWith('-');
          const digit = raw.replace(/\D/g, '').replace(/^0+(?=\d)/, '');
          let out = digit.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
          if (minus) out = '-' + out;
          if (out === raw) return;
          const sebelum = raw.slice(0, el.selectionStart).replace(/\D/g, '').length;
          const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
          setter.call(el, out);
          el.dispatchEvent(new Event('input', { bubbles: true }));
          let i = 0, n = 0;
          while (i < out.length && n < sebelum) { if (/\d/.test(out[i])) n++; i++; }
          el.setSelectionRange(i, i);
        }, true);

        function sembunyikanTooltip() {
          const tip = document.getElementById('vg-tooltip-element');
          if (!tip || !tip.classList.contains('visible')) return;
          if (!document.querySelector('.vega-embed:hover')) {
            tip.classList.remove('visible');
          }
        }
        document.addEventListener('mousemove', sembunyikanTooltip, true);
        document.addEventListener('mousedown', sembunyikanTooltip, true);
        setInterval(sembunyikanTooltip, 250);
      `;
      doc.head.appendChild(s);
    })();
    """
    components.html(f"<script>{kode}</script>", height=0)
def load_settings() -> dict:
    default = {
        "budget": 2_500_000,
        "alarm": True,
        "tagihan": [
            {"nama": "WiFi & Listrik Kos", "hari": 28, "nominal": 120_000},
            {"nama": "Sewa Kamar Kos", "hari": 1, "nominal": 850_000},
        ],
        "celengan": {"terkumpul": 0, "target": 1_000_000},
    }
    if file_settings().exists():
        try:
            default.update(json.loads(file_settings().read_text()))
        except json.JSONDecodeError:
            pass
    return default


def save_settings(settings: dict) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    file_settings().write_text(json.dumps(settings))


def isi_data_contoh() -> None:
    """Data dummy 5 bulan terakhir, untuk demo dan video."""
    random.seed(42)
    contoh = {
        "Makan": ["Warteg Bahari", "Nasi Goreng Spesial Kos", "Ayam Geprek"],
        "Transport": ["Isi bensin Pertalite", "Ojek online ke kampus"],
        "Jajan": ["Kopi susu gula aren", "Boba brown sugar"],
        "Kuliah": ["Print & jilid tugas", "Fotokopi materi"],
        "Hiburan": ["Tiket bioskop", "Top up game"],
    }
    harga = {"Makan": (15, 30), "Transport": (10, 40), "Jajan": (12, 28),
             "Kuliah": (10, 40), "Hiburan": (25, 60)}
    baris, nomor = [], 1
    for selisih in range(150):
        hari = date.today() - timedelta(days=selisih)
        for _ in range(random.choice([1, 2, 2, 3])):
            kat = random.choices(list(contoh), weights=[40, 14, 18, 14, 14])[0]
            baris.append({
                "id": nomor,
                "tanggal": pd.Timestamp(hari),
                "catatan": random.choice(contoh[kat]),
                "kategori": kat,
                "nominal": random.randint(*harga[kat]) * 1000,
            })
            nomor += 1
    save_expenses(pd.DataFrame(baris))


# ---------------------------------------------------------------------------
# Perhitungan ringkasan
# ---------------------------------------------------------------------------
def data_bulan(df: pd.DataFrame, tahun: int, bulan: int) -> pd.DataFrame:
    return df[(df["tanggal"].dt.year == tahun) & (df["tanggal"].dt.month == bulan)]


def hitung_ringkasan(df: pd.DataFrame, budget: int, hari_ini: date) -> dict:
    bulan_ini = data_bulan(df, hari_ini.year, hari_ini.month)
    total = int(bulan_ini["nominal"].sum())
    total_hari_ini = int(df[df["tanggal"].dt.date == hari_ini]["nominal"].sum())
    jml_hari_ini = int((df["tanggal"].dt.date == hari_ini).sum())

    hari_dalam_bulan = monthrange(hari_ini.year, hari_ini.month)[1]
    sisa_hari = hari_dalam_bulan - hari_ini.day
    sisa_budget = budget - total
    rata_harian = total / hari_ini.day
    proyeksi_total = total + rata_harian * sisa_hari
    proyeksi_sisa = budget - proyeksi_total
    jatah_harian = max(sisa_budget, 0) / max(sisa_hari, 1)

    rasio = proyeksi_total / budget if budget else 0
    if rasio < 0.9:
        status = "Aman"
    elif rasio <= 1:
        status = "Waspada"
    else:
        status = "Melebihi budget"

    return {
        "bulan_ini": bulan_ini, "total": total, "persen": total / budget if budget else 0,
        "hari_ini": total_hari_ini, "jml_hari_ini": jml_hari_ini,
        "sisa_budget": sisa_budget, "sisa_hari": sisa_hari,
        "rata_harian": rata_harian, "jatah_harian": jatah_harian,
        "proyeksi_sisa": proyeksi_sisa, "status": status,
    }


def tampilkan_peringatan(total: int, budget: int, alarm: bool) -> None:
    """Peringatan otomatis saat pengeluaran mendekati / melewati budget."""
    if not alarm or budget <= 0:
        return
    persen = total / budget
    if persen >= 1:
        st.error(f"Budget bulan ini sudah terlampaui ({persen:.0%}). "
                 f"Kelebihan {rp(total - budget)}.")
    elif persen >= AMBANG_PERINGATAN:
        st.warning(f"Pengeluaran sudah {persen:.0%} dari budget. "
                   f"Sisa {rp(budget - total)}, hati-hati ya.")


# ---------------------------------------------------------------------------
# Navigasi
# ---------------------------------------------------------------------------
HALAMAN = ["Dashboard", "Tambah Pengeluaran", "Riwayat Transaksi", "Analisis", "Tim Kami"]


def ke_halaman(nama: str) -> None:
    st.session_state["halaman"] = nama


# ---------------------------------------------------------------------------
# Halaman: Dashboard
# ---------------------------------------------------------------------------
def tanggal_jatuh_tempo(hari: int, hari_ini: date) -> date:
    """Tanggal jatuh tempo berikutnya untuk tagihan yang berulang tiap bulan."""
    def atur(tahun: int, bulan: int) -> date:
        return date(tahun, bulan, min(hari, monthrange(tahun, bulan)[1]))

    tempo = atur(hari_ini.year, hari_ini.month)
    if tempo < hari_ini:
        tahun, bulan = ((hari_ini.year + 1, 1) if hari_ini.month == 12
                        else (hari_ini.year, hari_ini.month + 1))
        tempo = atur(tahun, bulan)
    return tempo

def _simpan_celengan() -> None:
    s = load_settings()
    c = s["celengan"]
    setor = ke_angka(st.session_state["c_setor"], boleh_negatif=True)
    target = max(ke_angka(st.session_state["c_target"]), 100_000)
    s["celengan"] = {"terkumpul": max(int(c["terkumpul"]) + setor, 0), "target": target}
    save_settings(s)
    st.session_state["c_setor"] = "0"
    st.session_state["c_target"] = format_angka(target)

def kartu_tagihan_celengan(s: dict, hari_ini: date) -> None:
    kiri, kanan = st.columns(2)

    # --- Pengingat tagihan rutin kos ---
    with kiri.container(border=True):
        st.subheader("Pengingat tagihan rutin kos")
        urut = sorted(s["tagihan"], key=lambda t: tanggal_jatuh_tempo(t["hari"], hari_ini))
        if not urut:
            st.caption("Belum ada tagihan. Tambahkan lewat menu di bawah.")
        for t in urut[:3]:
            tempo = tanggal_jatuh_tempo(t["hari"], hari_ini)
            sisa = (tempo - hari_ini).days
            keterangan = "hari ini" if sisa == 0 else f"{sisa} hari lagi"
            teks = f"Jatuh tempo {tempo.day} {BULAN_SINGKAT[tempo.month - 1]} ({keterangan})"
            a, b = st.columns([3, 2])
            a.write(f"**{t['nama']}**  \n" + (f":red[{teks}]" if sisa <= 3 else teks))
            b.write(rp(t["nominal"]))

        with st.expander("Kelola tagihan"):
            with st.form("form_tagihan", clear_on_submit=True):
                nama = st.text_input("Nama tagihan", placeholder="Contoh: Laundry langganan")
                c1, c2 = st.columns(2)
                hari = c1.number_input("Tanggal jatuh tempo", min_value=1, max_value=31,
                                       value=1, step=1)
                nominal = ke_angka(c2.text_input("Nominal (Rp)", placeholder="Contoh: 100.000"))
                tambah = st.form_submit_button("Tambah tagihan")
            if tambah:
                if nama.strip() and nominal > 0:
                    s["tagihan"].append({"nama": nama.strip(), "hari": int(hari),
                                         "nominal": int(nominal)})
                    save_settings(s)
                    st.rerun()
                else:
                    st.error("Isi nama dan nominal tagihan dulu.")
            if s["tagihan"]:
                hapus = st.selectbox("Hapus tagihan", [t["nama"] for t in s["tagihan"]])
                if st.button("Hapus tagihan terpilih"):
                    s["tagihan"] = [t for t in s["tagihan"] if t["nama"] != hapus]
                    save_settings(s)
                    st.rerun()

    # --- Celengan darurat ---
    with kanan.container(border=True):
        c = s["celengan"]
        persen = c["terkumpul"] / c["target"] if c["target"] else 0
        st.subheader("Celengan darurat")
        st.metric("Terkumpul", rp(c["terkumpul"]))
        st.progress(min(persen, 1.0),
                    text=f"{persen:.0%} dari target {rp(c['target'])}")
        if persen >= 1:
            st.success("Target celengan darurat tercapai.")

        with st.expander("Atur celengan"):
            input_rupiah("Setor atau tarik (Rp)", "c_setor", 0, boleh_negatif=True,
                         help="Isi angka negatif (contoh -50.000) untuk menarik uang.")
            input_rupiah("Target (Rp)", "c_target", int(c["target"]))
            st.button("Simpan celengan", on_click=_simpan_celengan)


HARI_ID = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
JENIS_UTANG = ["Aku berutang", "Teman berutang"]

def buat_tips(df: pd.DataFrame, budget: int, hari_ini: date) -> list:
    """Tips hemat dari aturan sederhana (tanpa AI), berdasarkan data pengeluaran."""
    r = hitung_ringkasan(df, budget, hari_ini)
    bulan_ini = r["bulan_ini"]
    if bulan_ini.empty:
        return ["Catat beberapa pengeluaran dulu, nanti tips hemat muncul di sini."]

    tips = []
    # 1. Proyeksi terhadap budget
    if r["status"] == "Melebihi budget":
        tips.append("Dengan laju sekarang, pengeluaran bulan ini diperkirakan melebihi budget. "
                    f"Usahakan maksimal {rp(r['jatah_harian'])} per hari untuk sisa bulan ini.")
    elif r["status"] == "Waspada":
        tips.append("Pengeluaran diperkirakan mendekati batas budget. "
                    f"Jatah aman sekitar {rp(r['jatah_harian'])} per hari untuk sisa bulan ini.")

    # 2. Kategori yang naik dibanding periode yang sama bulan lalu
    bulan_lalu = date(hari_ini.year, hari_ini.month, 1) - timedelta(days=1)
    lalu = data_bulan(df, bulan_lalu.year, bulan_lalu.month)
    lalu = lalu[lalu["tanggal"].dt.day <= hari_ini.day]
    kini = bulan_ini.groupby("kategori")["nominal"].sum()
    sebelum = lalu.groupby("kategori")["nominal"].sum()
    naik = []
    for kat, nilai in kini.items():
        awal = int(sebelum.get(kat, 0))
        if awal > 0 and nilai - awal >= 50_000 and nilai >= awal * 1.3:
            naik.append((nilai / awal - 1, kat, int(nilai)))
    if naik:
        persen, kat, nilai = max(naik)
        tips.append(f"Pengeluaran {kat} naik {persen:.0%} dibanding periode yang sama bulan lalu "
                    f"(sekarang {rp(nilai)}). Coba kurangi di kategori ini.")

    # 3. Kategori terbesar (selain Kos, karena sewa memang tetap)
    terbesar = kini.idxmax()
    porsi = kini.max() / kini.sum()
    if porsi >= 0.4 and terbesar != "Kos":
        tips.append(f"{terbesar} menyumbang {porsi:.0%} dari pengeluaranmu bulan ini. "
                    "Di sinilah penghematan paling terasa.")

    # 4. Hari dengan pengeluaran terbesar
    if len(bulan_ini) >= 7:
        per_hari = bulan_ini.groupby(bulan_ini["tanggal"].dt.weekday)["nominal"].sum()
        tips.append(f"Bulan ini pengeluaran paling besar jatuh pada hari {HARI_ID[int(per_hari.idxmax())]}. "
                    "Siapkan jatah khusus untuk hari itu.")

    if not tips:
        tips.append("Pengeluaranmu masih terkendali bulan ini. Pertahankan kebiasaan mencatatmu.")
    return tips[:3]


def kartu_tips(s: dict, hari_ini: date) -> None:
    with st.container(border=True):
        st.subheader("Tips hemat")
        st.caption("Dihitung otomatis dari catatan pengeluaranmu.")
        for tip in buat_tips(load_expenses(), s["budget"], hari_ini):
            st.markdown(f"- {tip}")

def kartu_utang(s: dict) -> None:
    """Catatan utang dan piutang teman, disimpan di pengaturan pengguna."""
    daftar = s.setdefault("utang", [])
    aktif = [u for u in daftar if not u.get("lunas")]
    harus_bayar = sum(u["nominal"] for u in aktif if u["arah"] == JENIS_UTANG[0])
    akan_terima = sum(u["nominal"] for u in aktif if u["arah"] == JENIS_UTANG[1])

    with st.container(border=True):
        st.subheader("Utang dan piutang teman")
        m1, m2 = st.columns(2)
        m1.metric("Harus kamu bayar", rp(harus_bayar))
        m2.metric("Akan kamu terima", rp(akan_terima))
        if not aktif:
            st.caption("Belum ada catatan. Tambahkan lewat menu di bawah.")
        for u in aktif[:4]:
            a, b = st.columns([3, 2])
            ket = "Kamu berutang" if u["arah"] == JENIS_UTANG[0] else "Berutang padamu"
            catatan = f" ({u['catatan']})" if u.get("catatan") else ""
            a.write(f"**{u['nama']}**  \n{ket}{catatan}")
            b.write(rp(u["nominal"]))
        if len(aktif) > 4:
            st.caption(f"Dan {len(aktif) - 4} catatan lainnya.")

        with st.expander("Kelola utang"):
            with st.form("form_utang", clear_on_submit=True):
                nama = st.text_input("Nama teman", placeholder="Contoh: Rina")
                arah = st.radio("Jenis", JENIS_UTANG, horizontal=True)
                nominal = ke_angka(st.text_input("Nominal (Rp)", placeholder="Contoh: 50.000"))
                catatan = st.text_input("Catatan (opsional)",
                                        placeholder="Contoh: patungan makan malam")
                tambah = st.form_submit_button("Tambah catatan")
            if tambah:
                if nama.strip() and nominal > 0:
                    id_baru = max([u.get("id", 0) for u in daftar], default=0) + 1
                    daftar.append({"id": id_baru, "nama": nama.strip(), "arah": arah,
                                   "nominal": int(nominal), "catatan": catatan.strip(),
                                   "tanggal": date.today().isoformat(), "lunas": False})
                    save_settings(s)
                    st.rerun()
                else:
                    st.error("Isi nama teman dan nominal dulu.")
            if aktif:
                label = {u["id"]: f"{u['nama']} - {rp(u['nominal'])}" for u in aktif}
                pilihan = st.selectbox("Pilih catatan", list(label), format_func=label.get)
                c1, c2 = st.columns(2)
                if c1.button("Tandai lunas"):
                    for u in daftar:
                        if u["id"] == pilihan:
                            u["lunas"] = True
                    save_settings(s)
                    st.rerun()
                if c2.button("Hapus catatan"):
                    s["utang"] = [u for u in daftar if u["id"] != pilihan]
                    save_settings(s)
                    st.rerun()


def halaman_dashboard() -> None:
    df = load_expenses()
    s = load_settings()
    hari_ini = date.today()
    r = hitung_ringkasan(df, s["budget"], hari_ini)

    kiri, kanan = st.columns([4, 1.4], vertical_alignment="center")
    kiri.title("Dashboard Keuangan")
    kiri.caption(f"Ringkasan pengeluaran {BULAN[hari_ini.month - 1]} {hari_ini.year}, "
                 "tren mingguan, dan batas budget kamu.")
    kanan.button("➕ Tambah Pengeluaran", type="primary", width="stretch",
                 on_click=ke_halaman, args=("Tambah Pengeluaran",))

    if df.empty:
        st.info("Belum ada catatan. Tambah pengeluaran pertamamu, atau isi data contoh "
                "lewat menu 'Alat demo' di sidebar.")

    periode = st.radio("Periode", ["Minggu Ini", "Bulan Ini"], index=1,
                       horizontal=True, label_visibility="collapsed")
    if periode == "Minggu Ini":
        awal = pd.Timestamp(hari_ini - timedelta(days=hari_ini.weekday()))
        total_periode = int(df[df["tanggal"] >= awal]["nominal"].sum())
        label_total = "Total pengeluaran minggu ini"
    else:
        total_periode = r["total"]
        label_total = f"Total pengeluaran {BULAN[hari_ini.month - 1]}"

    c1, c2, c3, c4 = st.columns(4)
    with c1.container(border=True):
        st.metric(label_total, rp(total_periode))
    with c2.container(border=True):
        st.metric("Sisa budget", rp(r["sisa_budget"]),
                  help=f"{max(1 - r['persen'], 0):.0%} tersisa bulan ini")
    with c3.container(border=True):
        st.metric("Pengeluaran hari ini", rp(r["hari_ini"]),
                  help=f"{r['jml_hari_ini']} transaksi tercatat")
    with c4.container(border=True):
        st.metric("Jatah harian aman", rp(r["jatah_harian"]),
                  help=f"Per hari ({r['sisa_hari']} hari tersisa)")

    # Tren 7 hari terakhir + prediksi
    kolom_tren, kolom_prediksi = st.columns([2, 1])
    with kolom_tren.container(border=True):
        st.subheader("Tren harian (7 hari terakhir)")
        rentang = pd.date_range(end=pd.Timestamp(hari_ini), periods=7)
        harian = (df.groupby("tanggal")["nominal"].sum()
                  .reindex(rentang, fill_value=0).rename("Pengeluaran"))
        
        data_tren = pd.DataFrame({
            "Tanggal": [f"{d.day:02d} {BULAN_SINGKAT[d.month - 1]}" for d in harian.index],
            "Pengeluaran": harian.values,
            "Rp": [rp(v) for v in harian.values],
        })
        garis = alt.Chart(data_tren).encode(
            x=alt.X("Tanggal:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Pengeluaran:Q", title=None, axis=alt.Axis(labelExpr=SUMBU_RP)),
            tooltip=["Tanggal", alt.Tooltip("Rp:N", title="Pengeluaran")],
        )
        area = garis.mark_area(
            line={"color": "#2B2B2B", "strokeWidth": 3}, interpolate="monotone",
            color=alt.Gradient(
                gradient="linear", x1=1, x2=1, y1=1, y2=0,
                stops=[alt.GradientStop(color="rgba(43,43,43,0.02)", offset=0),
                       alt.GradientStop(color="rgba(43,43,43,0.40)", offset=1)]),
        )
        st.altair_chart(area + garis.mark_point(color="#2B2B2B", filled=True, size=60),
                        height=220)
    
    with kolom_prediksi.container(border=True):
        st.subheader("Prediksi akhir bulan")
        st.metric("Status", r["status"])
        st.caption(f"Rata-rata {rp(r['rata_harian'])}/hari. Proyeksi sisa akhir bulan: "
                   f"{rp(r['proyeksi_sisa'])}")

    # Budget
    with st.container(border=True):
        st.subheader("Target & progres budget bulanan")
        st.progress(min(max(r["persen"], 0.0), 1.0),
                    text=f"Terpakai {rp(r['total'])} dari batas {rp(s['budget'])} "
                         f"({r['persen']:.0%})")
        tampilkan_peringatan(r["total"], s["budget"], s["alarm"])
        if s["alarm"]:
            st.caption(f"Peringatan otomatis muncul saat pengeluaran mencapai "
                       f"{AMBANG_PERINGATAN:.0%} budget ({rp(s['budget'] * AMBANG_PERINGATAN)}).")
        with st.expander("⚙️ Atur batas budget"):
            budget_baru = input_rupiah("Batas budget baru (Rp)", "b_budget", int(s["budget"]),
                                       help="Antara Rp 100.000 dan Rp 20.000.000.")
            alarm_baru = st.checkbox("Aktifkan peringatan otomatis di 80% budget",
                                     value=bool(s["alarm"]))
            if st.button("Simpan batas"):
                if not 100_000 <= budget_baru <= 20_000_000:
                    st.error("Batas budget harus antara Rp 100.000 dan Rp 20.000.000.")
                else:
                    save_settings({**s, "budget": int(budget_baru), "alarm": alarm_baru})
                    st.rerun()
                
    kartu_tagihan_celengan(s, hari_ini)

    kolom_tips, kolom_utang = st.columns(2)
    with kolom_tips:
        kartu_tips(s, hari_ini)
    with kolom_utang:
        kartu_utang(s)
    # Per kategori + transaksi terakhir
    k1, k2 = st.columns(2)
    with k1.container(border=True):
        st.subheader("Pengeluaran per kategori")
        kat = r["bulan_ini"].groupby("kategori")["nominal"].sum()
        if kat.empty:
            st.caption("Belum ada data bulan ini.")
        else:
            st.bar_chart(kat.rename("Pengeluaran"), horizontal=True, height=260, color="#2B2B2B")
    with k2.container(border=True):
        st.subheader("Transaksi terakhir")
        terakhir = df.sort_values(["tanggal", "id"], ascending=False).head(5)
        if terakhir.empty:
            st.caption("Belum ada transaksi.")
        for _, b in terakhir.iterrows():
            a, c = st.columns([3, 1])
            a.write(f"**{b['catatan'] or '-'}**  \n{b['kategori']} · "
                    f"{b['tanggal'].strftime('%d %b %Y')}")
            c.write(rp(b["nominal"]))
        st.button("Lihat semua riwayat", on_click=ke_halaman, args=("Riwayat Transaksi",))


# ---------------------------------------------------------------------------
# Halaman: Tambah Pengeluaran
# ---------------------------------------------------------------------------
def _pakai_preset(catatan: str, nominal: int, kategori: str) -> None:
    st.session_state["f_catatan"] = catatan
    st.session_state["f_nominal"] = format_angka(nominal)
    st.session_state["f_kategori"] = kategori


def _reset_form() -> None:
    st.session_state["f_nominal"] = "0"
    st.session_state["f_catatan"] = ""
    st.session_state["f_kategori"] = KATEGORI[0]


def _simpan_form() -> None:
    nominal = ke_angka(st.session_state["f_nominal"])
    if nominal <= 0:
        st.session_state["pesan"] = ("error", "Nominal harus lebih dari Rp 0.")
        return
    tambah_pengeluaran(st.session_state["f_tanggal"], nominal,
                       st.session_state["f_kategori"], st.session_state["f_catatan"])
    st.session_state["pesan"] = ("success", "Pengeluaran berhasil disimpan.")
    _reset_form()


def halaman_tambah() -> None:
    st.title("Tambah Pengeluaran")
    st.caption("Catat pengeluaran barumu atau gunakan tombol cepat agar pencatatan lebih praktis.")

    st.session_state.setdefault("f_nominal", "0")
    st.session_state.setdefault("f_catatan", "")
    st.session_state.setdefault("f_kategori", KATEGORI[0])

    form, samping = st.columns([2, 1])
    with form.container(border=True):
        st.subheader("Detail transaksi")
        st.caption("Pilih preset cepat atau isi nominal dan kategori secara manual.")

        st.write("**Input cepat anak kos**")
        kolom_preset = st.columns(len(PRESET))
        for i, (label, catatan, nominal, kat) in enumerate(PRESET):
            kolom_preset[i].button(label, key=f"preset_{i}", width="stretch",
                                   on_click=_pakai_preset, args=(catatan, nominal, kat))

        a, b = st.columns(2)
        a.date_input("Tanggal", value=date.today(), max_value=date.today(),
             key="f_tanggal", format="DD/MM/YYYY")
        with b:
            input_rupiah("Nominal (Rp)", "f_nominal")
        st.radio("Kategori", KATEGORI, horizontal=True, key="f_kategori")
        st.text_input("Catatan (opsional)", key="f_catatan",
                      placeholder="Contoh: Ayam geprek + es teh di kantin",
                      help="Memudahkan pencarian di Riwayat Transaksi nanti.")

        batal, simpan = st.columns([1, 1])
        batal.button("Batal", on_click=_reset_form, width="stretch")
        simpan.button("Simpan Pengeluaran", type="primary", on_click=_simpan_form,
                      width="stretch")

        pesan = st.session_state.pop("pesan", None)
        if pesan:
            (st.success if pesan[0] == "success" else st.error)(pesan[1])

    df = load_expenses()
    s = load_settings()
    hari_ini = date.today()
    r = hitung_ringkasan(df, s["budget"], hari_ini)
    with samping:
        with st.container(border=True):
            st.metric("Pengeluaran hari ini", rp(r["hari_ini"]),
                      help=f"{r['jml_hari_ini']} transaksi")
            hari_ini_df = df[df["tanggal"].dt.date == hari_ini]
            for _, b in hari_ini_df.iterrows():
                st.write(f"{b['kategori']} · {b['catatan'] or '-'} — {rp(b['nominal'])}")
        with st.container(border=True):
            st.write("**Sisa budget bulan ini**")
            st.write(f"Kamu masih punya **{rp(r['sisa_budget'])}** dari target "
                     f"{rp(s['budget'])} untuk {r['sisa_hari']} hari ke depan.")
            tampilkan_peringatan(r["total"], s["budget"], s["alarm"])


# ---------------------------------------------------------------------------
# Halaman: Riwayat Transaksi
# ---------------------------------------------------------------------------
def halaman_riwayat() -> None:
    df = load_expenses()
    kiri, kanan = st.columns([4, 1], vertical_alignment="center")
    kiri.title("Riwayat Transaksi")
    kiri.caption("Telusuri, filter, hapus baris, atau ekspor seluruh catatan pengeluaranmu.")
    kanan.download_button("⬇️ Ekspor CSV",
                          df.assign(tanggal=df["tanggal"].dt.strftime("%Y-%m-%d"))
                            .to_csv(index=False).encode("utf-8"),
                          file_name="pengeluaran_koskas.csv", mime="text/csv",
                          width="stretch", disabled=df.empty)

    if df.empty:
        st.info("Belum ada transaksi.")
        return

    with st.container(border=True):
        f1, f2, f3 = st.columns([3, 2, 2])
        kata = f1.text_input("Cari catatan", placeholder="Cari catatan transaksi...")
        periode = sorted(df["tanggal"].dt.strftime("%Y-%m").unique(), reverse=True)
        pilihan_bulan = f2.selectbox(
            "Filter bulan", ["Semua"] + periode,
            format_func=lambda x: x if x == "Semua"
            else f"{BULAN[int(x[5:]) - 1]} {x[:4]}")
        pilihan_kat = f3.selectbox("Kategori", ["Semua"] + KATEGORI)

        hasil = df.copy()
        if kata:
            hasil = hasil[hasil["catatan"].str.contains(kata, case=False, na=False)]
        if pilihan_bulan != "Semua":
            hasil = hasil[hasil["tanggal"].dt.strftime("%Y-%m") == pilihan_bulan]
        if pilihan_kat != "Semua":
            hasil = hasil[hasil["kategori"] == pilihan_kat]

        m1, m2, m3 = st.columns(3)
        m1.metric("Total terfilter", rp(hasil["nominal"].sum()))
        m2.metric("Rata-rata per transaksi", rp(hasil["nominal"].mean() if len(hasil) else 0))
        m3.metric("Jumlah data", f"{len(hasil)} dari {len(df)}")

    tampil = hasil.sort_values(["tanggal", "id"], ascending=False)[
        ["id", "tanggal", "catatan", "kategori", "nominal"]].copy()
    tampil["nominal"] = tampil["nominal"].map(rp)
    tampil["hapus"] = False
    editan = st.data_editor(
        tampil, hide_index=True, width="stretch", key="editor_riwayat",
        disabled=["tanggal", "catatan", "kategori", "nominal"],
        column_config={
            "id": None,
            "tanggal": st.column_config.DateColumn("Tanggal", format="DD MMM YYYY"),
            "catatan": "Catatan",
            "kategori": "Kategori",
            "nominal": st.column_config.TextColumn("Nominal"),
            "hapus": st.column_config.CheckboxColumn("Hapus?"),
        })
    terpilih = editan.loc[editan["hapus"], "id"].tolist()
    if st.button(f"🗑️ Hapus {len(terpilih)} baris terpilih", disabled=not terpilih):
        save_expenses(df[~df["id"].isin(terpilih)])
        st.rerun()

    with st.expander("✏️ Edit transaksi"):
        urut = hasil.sort_values(["tanggal", "id"], ascending=False)
        if urut.empty:
            st.caption("Tidak ada transaksi yang cocok dengan filter di atas.")
        else:
            pilihan = {
                int(b["id"]): f"{b['tanggal'].strftime('%d %b %Y')} · "
                              f"{b['catatan'] or '-'} · {rp(b['nominal'])}"
                for _, b in urut.iterrows()
            }
            id_pilih = st.selectbox("Pilih transaksi", list(pilihan),
                                    format_func=lambda i: pilihan[i])
            lama = df[df["id"] == id_pilih].iloc[0]
            e1, e2 = st.columns(2)
            tgl = e1.date_input("Tanggal", value=lama["tanggal"].date(),
                                max_value=date.today(), format="DD/MM/YYYY",
                                key=f"e_tgl_{id_pilih}")
            nom = e2.number_input("Nominal (Rp)", min_value=0, step=1000,
                                  value=int(lama["nominal"]), key=f"e_nom_{id_pilih}")
            idx = KATEGORI.index(lama["kategori"]) if lama["kategori"] in KATEGORI else 0
            kat = st.radio("Kategori", KATEGORI, index=idx, horizontal=True,
                           key=f"e_kat_{id_pilih}")
            cat = st.text_input("Catatan", value=lama["catatan"], key=f"e_cat_{id_pilih}")
            if st.button("Simpan perubahan", type="primary"):
                if nom <= 0:
                    st.error("Nominal harus lebih dari Rp 0.")
                else:
                    ubah_pengeluaran(id_pilih, tgl, nom, kat, cat)
                    st.rerun()


# ---------------------------------------------------------------------------
# Halaman: Analisis
# ---------------------------------------------------------------------------
def halaman_analisis() -> None:
    df = load_expenses()
    s = load_settings()
    hari_ini = date.today()
    r = hitung_ringkasan(df, s["budget"], hari_ini)
    bulan_ini = r["bulan_ini"]

    st.title("Analisis Pengeluaran")
    st.caption("Distribusi kategori bulan ini, tren 6 bulan terakhir, dan prediksi akhir bulan.")

    if df.empty:
        st.info("Belum ada data untuk dianalisis.")
        return

    kiri, kanan = st.columns([1, 1.4])
    with kiri.container(border=True):
        st.subheader("Pengeluaran per kategori")
        st.caption(f"Proporsi bulan {BULAN[hari_ini.month - 1]} {hari_ini.year}")
        kat = bulan_ini.groupby("kategori", as_index=False)["nominal"].sum()
        if kat.empty:
            st.caption("Belum ada data bulan ini.")
        else:
            kat["persen"] = kat["nominal"] / kat["nominal"].sum()
            kat["Rp"] = kat["nominal"].map(rp)
            donat = alt.Chart(kat).mark_arc(innerRadius=70).encode(
                theta="nominal:Q",
                color=alt.Color("kategori:N", legend=alt.Legend(title=None),
                                scale=alt.Scale(domain=list(WARNA), range=list(WARNA.values()))),
                tooltip=["kategori", alt.Tooltip("nominal:Q", format=",.0f"),
                         alt.Tooltip("persen:Q", format=".0%")],
            ).properties(height=280)
            st.altair_chart(donat, width="stretch")
            st.caption(f"Total {rp(kat['nominal'].sum())}")

    with kanan.container(border=True):
        st.subheader("Pengeluaran 6 bulan terakhir")
        idx = pd.period_range(end=pd.Period(hari_ini.strftime("%Y-%m"), "M"),
                              periods=6, freq="M")
        per = (df.assign(bulan=df["tanggal"].dt.to_period("M"))
               .groupby("bulan")["nominal"].sum().reindex(idx, fill_value=0))
        data = pd.DataFrame({
            "Bulan": [f"{BULAN_SINGKAT[p.month - 1]} {p.year}" for p in idx],
            "Pengeluaran": per.values,
            "Rp": [rp(v) for v in per.values],
        })
        bar = alt.Chart(data).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
            x=alt.X("Bulan:N", sort=None, title=None),
            y=alt.Y("Pengeluaran:Q", title=None, axis=alt.Axis(labelExpr=SUMBU_RP)),
            color=alt.condition(alt.datum.Bulan == data["Bulan"].iloc[-1],
                                alt.value("#2B2B2B"), alt.value("#B9CDDF")),
            tooltip=["Bulan", alt.Tooltip("Rp:N", title="Pengeluaran")],
        ).properties(height=300)
        st.altair_chart(bar, width="stretch")

    with st.container(border=True):
        kepala, status = st.columns([4, 1], vertical_alignment="center")
        kepala.subheader("Analisis prediktif & pola mingguan")
        kepala.caption("Dihitung otomatis dari rata-rata pengeluaran harianmu.")
        status.write(f"**Status: {r['status']}**")

        harian = bulan_ini.groupby(bulan_ini["tanggal"].dt.normalize())["nominal"].sum()
        kerja = harian[harian.index.dayofweek < 5].mean()
        akhir_pekan = harian[harian.index.dayofweek >= 5].mean()
        kerja = 0 if pd.isna(kerja) else kerja
        akhir_pekan = 0 if pd.isna(akhir_pekan) else akhir_pekan

        a, b, c, d = st.columns(4)
        a.metric("Rata-rata harian", f"{rp(r['rata_harian'])} / hari")
        b.metric("Hari kerja vs akhir pekan", f"{rp(kerja)} vs {rp(akhir_pekan)}")
        c.metric(f"Sisa hari di {BULAN[hari_ini.month - 1]}", f"{r['sisa_hari']} hari")
        d.metric("Proyeksi sisa akhir bulan", rp(r["proyeksi_sisa"]))

        kalimat = (f"Dengan rata-rata pengeluaran **{rp(r['rata_harian'])}/hari**, "
                   f"sisa budget sebesar **{rp(max(r['sisa_budget'], 0))}** ")
        if r["sisa_budget"] <= 0:
            kalimat = "Budget bulan ini sudah habis. "
        elif r["rata_harian"] * r["sisa_hari"] <= r["sisa_budget"]:
            kalimat += f"masih mencukupi untuk {r['sisa_hari']} hari ke depan."
        else:
            kalimat += (f"diperkirakan tidak cukup untuk {r['sisa_hari']} hari ke depan. "
                        f"Coba tahan pengeluaran di bawah {rp(r['jatah_harian'])}/hari.")
        if kerja > 0 and akhir_pekan > kerja:
            kalimat += (f" Pengeluaran akhir pekan tercatat "
                        f"{(akhir_pekan / kerja - 1):.0%} lebih tinggi dari hari kerja.")
        st.write(kalimat)


# ---------------------------------------------------------------------------
# Halaman: Tim Kami
# ---------------------------------------------------------------------------
def halaman_tim() -> None:
    st.title("Tim di balik KosKas")
    st.caption("Kami percaya hidup anak kos tidak harus penuh drama akhir bulan. "
               "KosKas kami bangun bersama sebagai satu ruang tenang untuk memantau pengeluaran.")
    kolom = st.columns(2)
    for i, anggota in enumerate(TIM):
        with kolom[i % 2].container(border=True):
            st.subheader(anggota["nama"])
            st.write(anggota["peran"])
            st.link_button("GitHub", anggota["github"])


# ---------------------------------------------------------------------------
# Sidebar + routing
# ---------------------------------------------------------------------------
PROFIL_AWAL = {"nama": "", "kos": "", "semester": 1, "umur": 19, "email": ""}

def file_profil() -> Path:
    return auth.folder_user(st.session_state["user"]) / "profil.json"

def baca_profil() -> dict:
    profil = dict(PROFIL_AWAL)
    if file_profil().exists():
        profil.update(json.loads(file_profil().read_text(encoding="utf-8")))
    return profil

def simpan_profil(profil: dict) -> None:
    file_profil().write_text(json.dumps(profil, indent=2, ensure_ascii=False), encoding="utf-8")

def inisial(teks: str) -> str:
    kata = teks.split()
    if len(kata) >= 2:
        return (kata[0][0] + kata[1][0]).upper()
    return teks[:2].upper()

@st.dialog("Edit Profil Akun", width="medium")
def dialog_profil() -> None:
    profil = baca_profil()
    username = st.session_state["user"]
    st.caption("Perbarui nama, nama kos, semester, dan umurmu saat ini.")
    nama = st.text_input("Nama Lengkap", value=profil["nama"], max_chars=40,
                         placeholder="Contoh: Raka Pratama")
    kolom_kos, kolom_sem, kolom_umur = st.columns([2.2, 1.4, 1])
    kos = kolom_kos.text_input("Nama Kos", value=profil["kos"], max_chars=30,
                               placeholder="Contoh: Kos Melati")
    semester = kolom_sem.selectbox("Semester", list(range(1, 15)),
                                   index=int(profil["semester"]) - 1,
                                   format_func=lambda n: f"Semester {n}")
    umur = kolom_umur.number_input("Umur", min_value=15, max_value=60, step=1,
                                   value=int(profil["umur"]))
    email = st.text_input("Email Akun", value=profil["email"],
                          placeholder="nama@kampus.ac.id")

    tampil_nama = nama.strip() or username
    keterangan = " \u2022 ".join(x for x in [kos.strip(), f"Sem. {semester}", f"{umur} th"] if x)
    st.markdown(
        "<div class='profil-pratinjau'>"
        f"<span class='profil-avatar'>{inisial(tampil_nama)}</span>"
        f"<div><b>{tampil_nama}</b><br><small>{keterangan}</small></div>"
        "<span class='profil-tag'>Pratinjau profil</span></div>",
        unsafe_allow_html=True)

    kiri, batal, simpan = st.columns([1.3, 1, 1.4], vertical_alignment="center")
    if kiri.button("Keluar Akun", key="keluar_profil", type="tertiary"):
        del st.session_state["user"]
        st.rerun()
    if batal.button("Batal", width="stretch"):
        st.rerun()
    if simpan.button("Simpan Profil", type="primary", width="stretch"):
        if not nama.strip():
            st.error("Nama tidak boleh kosong")
        else:
            simpan_profil({"nama": nama.strip(), "kos": kos.strip(), "semester": int(semester),
                           "umur": int(umur), "email": email.strip()})
            st.rerun()

def halaman_login() -> None:
    _, tengah, _ = st.columns([1, 1.15, 1])
    with tengah:
        st.markdown(
            f"<div class='merek' style='margin:4vh 0 1.2rem'>{logo_html()}"
            "<div><div class='nama-kos'>KosKas</div>"
            "<div class='sub-kos'>Keuangan Anak Kos</div></div></div>",
            unsafe_allow_html=True)
        with st.container(border=True):
            st.subheader("Selamat datang")
            st.caption("Masuk atau buat akun untuk mulai mencatat pengeluaran kosmu.")
            tab_masuk, tab_daftar = st.tabs(["Masuk", "Daftar"])
            with tab_masuk:
                with st.form("form_masuk"):
                    u = st.text_input("Username")
                    p = st.text_input("Password", type="password")
                    if st.form_submit_button("Masuk", type="primary", width="stretch"):
                        if auth.masuk(u, p):
                            st.session_state["user"] = u.strip().lower()
                            st.rerun()
                        else:
                            st.error("Username atau password salah")
            with tab_daftar:
                with st.form("form_daftar"):
                    u2 = st.text_input("Pilih username")
                    p2 = st.text_input("Password", type="password", key="daftar_p1")
                    p3 = st.text_input("Ulangi password", type="password", key="daftar_p2")
                    if st.form_submit_button("Buat akun", type="primary", width="stretch"):
                        if p2 != p3:
                            st.error("Password tidak sama")
                        else:
                            pesan = auth.daftar(u2, p2)
                            if pesan:
                                st.error(pesan)
                            else:
                                st.success("Akun dibuat! Silakan masuk lewat tab Masuk.")

def footer_rayo() -> None:
    st.markdown(
        "<div class='footer-rayo'>"
        "<div class='footer-merek'>KosKas</div>"
        "<div class='footer-kolom'>"
        "<div><b>Menu</b><span>Dashboard</span><span>Tambah Pengeluaran</span>"
        "<span>Riwayat Transaksi</span><span>Analisis</span></div>"
        "<div><b>Tentang</b><span>Tim Kami</span><span>Proyek DDP1</span><span>Fasilkom UI</span></div>"
        "<div class='footer-slogan'><i>Catat dulu, jajan kemudian.</i>"
        "<p>Pantau pengeluaran kos supaya akhir bulan tidak panik.</p></div>"
        "</div>"
        "<div class='footer-bawah'><span>&copy; 2026 KosKas</span>"
        "<span>Proyek Kelompok Dasar-Dasar Pemrograman 1</span></div>"
        "</div>",
        unsafe_allow_html=True)

def logo_html() -> str:
    """Logo dari file logo.png di samping app.py (kalau tidak ada, pakai huruf K)."""
    for nama in ("logo.png", "logo.jpg", "logo.jpeg", "logo.webp"):
        file = Path(__file__).parent / nama
        if file.exists():
            tipe = "jpeg" if nama.endswith(("jpg", "jpeg")) else nama.split(".")[-1]
            data = base64.b64encode(file.read_bytes()).decode()
            return f"<img class='logo-kos logo-img' src='data:image/{tipe};base64,{data}'>"
    return "<div class='logo-kos'>K</div>"

def terapkan_gaya() -> None:
    """Muat tampilan (warna, font, kartu) dari file gaya.css."""
    file_css = Path(__file__).parent / "gaya.css"
    if file_css.exists():
        st.markdown(f"<style>{file_css.read_text(encoding='utf-8')}</style>",
                    unsafe_allow_html=True)

    # Tooltip diagram meluncur mulus saat pindah dari satu titik/batang ke yang lain
        # Tooltip diagram: muncul dengan fade + scale (gaya Material Design)
        st.markdown(
        """
        <style>
        /* ---- Tooltip diagram (fade + scale) ---- */
        #vg-tooltip-element {
            opacity: 0;
            transform: scale(0.85);
            transform-origin: top left;
            pointer-events: none;
            transition: opacity 100ms cubic-bezier(0.4, 0, 1, 1),
                        transform 100ms cubic-bezier(0.4, 0, 1, 1),
                        visibility 0s linear 100ms !important;
        }
        #vg-tooltip-element.visible {
            opacity: 1;
            transform: scale(1);
            transition: opacity 150ms cubic-bezier(0, 0, 0.2, 1),
                        transform 150ms cubic-bezier(0, 0, 0.2, 1),
                        visibility 0s !important;
        }
        /* Sembunyikan tooltip kalau tidak ada diagram di halaman (cegah tooltip nyangkut) */
body:not(:has(.vega-embed)) #vg-tooltip-element {
    display: none !important;
}
        /* ---- Efek halaman, kartu, tombol ---- */
        @keyframes naik-masuk {
            from { opacity: 0; transform: translateY(10px); }
            to   { opacity: 1; transform: translateY(0); }
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            animation: naik-masuk 0.35s cubic-bezier(0, 0, 0.2, 1) both;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 24px rgba(43, 43, 43, 0.08);
        }
        .stButton > button, .stDownloadButton > button {
            transition: transform 0.15s ease, box-shadow 0.15s ease, background-color 0.15s ease;
        }
        .stButton > button:hover { transform: translateY(-1px); }
        .stButton > button:active { transform: scale(0.97); }

        @media (prefers-reduced-motion: reduce) {
            * { animation: none !important; transition: none !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

def main() -> None:
    terapkan_gaya()
    titik_otomatis()
    if "user" not in st.session_state:
        halaman_login()
        return

    nama = st.session_state["user"]
    with st.container(key="topbar"):
        kiri, tengah, kanan = st.columns([1.8, 6.0, 2.2], vertical_alignment="center")
        kiri.markdown(f"<div class='merek merek-kecil'>{logo_html()}"
                      "<div class='nama-kos'>KosKas</div></div>", unsafe_allow_html=True)
        halaman = tengah.radio("Menu", HALAMAN, key="halaman", horizontal=True,
                               label_visibility="collapsed")
        with kanan:
            profil_chip, keluar = st.columns([1.5, 1], vertical_alignment="center")
            tampil = baca_profil()["nama"] or nama
            if profil_chip.button(tampil, key="btn_profil", help="Edit profil",
                                  width="stretch"):
                dialog_profil()
            if keluar.button("Keluar", width="stretch"):
                del st.session_state["user"]
                st.rerun()

    {
        "Dashboard": halaman_dashboard,
        "Tambah Pengeluaran": halaman_tambah,
        "Riwayat Transaksi": halaman_riwayat,
        "Analisis": halaman_analisis,
        "Tim Kami": halaman_tim,
    }[halaman]()

    with st.expander("Alat demo"):
        kolom_a, kolom_b, _ = st.columns([1, 1, 3])
        if kolom_a.button("Isi data contoh"):
            isi_data_contoh()
            st.rerun()
        if kolom_b.button("Hapus semua data"):
            file_expenses().unlink(missing_ok=True)
            st.rerun()

    footer_rayo()

main()
