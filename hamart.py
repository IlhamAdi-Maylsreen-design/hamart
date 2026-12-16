"""
HaMart - Kartu/Aplikasi Terpadu Pembayaran Parkir dan Belanja
Mata Kuliah : Pemrograman Dasar
Program Studi: Teknologi Informasi - UIN Salatiga


Logika program mengikuti rancangan UTS (3 tahap percabangan if-elif-else):
    Tahap 1 : menentukan tarif dasar parkir
    Tahap 2 : menentukan potongan dari total belanja
    Tahap 3 : memeriksa saldo dan menentukan status pembayaran
"""

import csv
import os
import sys
from datetime import datetime

FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_pengguna_hamart.csv")
KOLOM_DATA = [
    "waktu", "nama", "jenis_kendaraan", "durasi_jam", "total_belanja",
    "saldo_awal", "tarif_dasar", "potongan", "total_bayar",
    "status_pembayaran", "sisa_saldo",
]


# ---------------------------------------------------------------------------
# LOGIKA UTAMA 
# ---------------------------------------------------------------------------
def hitung_parkir(jenis_kendaraan, durasi_jam, total_belanja, saldo_kartu):
    """Menghitung pembayaran parkir HaMart. Mengembalikan dictionary hasil."""

    # Menentukan tarif sesuai jenis kendaraan
    if jenis_kendaraan == "motor":
        tarif_jam_pertama = 2000
        tarif_jam_berikutnya = 1000
        tarif_maksimal = 6000
    else:  # mobil
        tarif_jam_pertama = 5000
        tarif_jam_berikutnya = 2000
        tarif_maksimal = 15000

    # TAHAP 1 - Menentukan tarif dasar
    if durasi_jam <= 1:
        tarif_dasar = tarif_jam_pertama
        cabang1 = "if (durasi <= 1 jam)"
    elif durasi_jam <= 5:
        tarif_dasar = tarif_jam_pertama + (durasi_jam - 1) * tarif_jam_berikutnya
        cabang1 = "elif (durasi <= 5 jam)"
    else:
        tarif_dasar = tarif_maksimal
        cabang1 = "else (tarif maksimal per hari)"

    # TAHAP 2 - Menentukan potongan dari total belanja
    if total_belanja >= 200000:
        potongan = tarif_dasar              # parkir gratis
        cabang2 = "if (belanja >= Rp200.000)"
    elif total_belanja >= 100000:
        potongan = int(tarif_dasar * 0.5)   # potongan 50%
        cabang2 = "elif (belanja >= Rp100.000)"
    else:
        potongan = 0
        cabang2 = "else (tanpa potongan)"

    total_bayar = tarif_dasar - potongan

    # TAHAP 3 - Memeriksa saldo dan menentukan status pembayaran
    if total_bayar == 0:
        status_pembayaran = "Gratis"
        sisa_saldo = saldo_kartu
        cabang3 = "if (total bayar == 0)"
    elif saldo_kartu >= total_bayar:
        status_pembayaran = "Berhasil"
        sisa_saldo = saldo_kartu - total_bayar
        cabang3 = "elif (saldo >= total bayar)"
    else:
        status_pembayaran = "Saldo Kurang"
        sisa_saldo = saldo_kartu            # saldo tidak dipotong
        cabang3 = "else (saldo tidak cukup)"

    return {
        "tarif_dasar": tarif_dasar,
        "potongan": potongan,
        "total_bayar": total_bayar,
        "status_pembayaran": status_pembayaran,
        "sisa_saldo": sisa_saldo,
        "cabang": (cabang1, cabang2, cabang3),
    }


def rupiah(angka):
    """Format angka menjadi Rupiah, contoh 4500 -> Rp4.500"""
    return "Rp" + f"{angka:,}".replace(",", ".")


# ---------------------------------------------------------------------------
# PENYIMPANAN & REKAP DATA
# ---------------------------------------------------------------------------
def simpan_data(baris):
    ada = os.path.exists(FILE_DATA)
    with open(FILE_DATA, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=KOLOM_DATA)
        if not ada:
            w.writeheader()
        w.writerow(baris)


def baca_data():
    if not os.path.exists(FILE_DATA):
        return []
    with open(FILE_DATA, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def buat_rekap(data):
    """Mengolah data transaksi menjadi ringkasan statistik."""
    if not data:
        return "Belum ada data transaksi."
    n = len(data)
    total_tarif = sum(int(d["tarif_dasar"]) for d in data)
    total_potongan = sum(int(d["potongan"]) for d in data)
    total_bayar = sum(int(d["total_bayar"]) for d in data)
    rata_durasi = sum(int(d["durasi_jam"]) for d in data) / n
    rata_belanja = sum(int(d["total_belanja"]) for d in data) / n

    status = {}
    kendaraan = {}
    for d in data:
        status[d["status_pembayaran"]] = status.get(d["status_pembayaran"], 0) + 1
        kendaraan[d["jenis_kendaraan"]] = kendaraan.get(d["jenis_kendaraan"], 0) + 1

    baris = [
        "REKAP DATA PENGGUNA HAMART",
        "=" * 38,
        f"Jumlah pengguna/transaksi : {n}",
        f"Rata-rata durasi parkir   : {rata_durasi:.1f} jam",
        f"Rata-rata total belanja   : {rupiah(int(rata_belanja))}",
        "",
        f"Total tarif dasar         : {rupiah(total_tarif)}",
        f"Total potongan            : {rupiah(total_potongan)}",
        f"Total dibayar pengguna    : {rupiah(total_bayar)}",
        "",
        "Berdasarkan jenis kendaraan:",
    ]
    for k, v in kendaraan.items():
        baris.append(f"  - {k.capitalize():<8}: {v} ({v / n * 100:.0f}%)")
    baris.append("")
    baris.append("Berdasarkan status pembayaran:")
    for k, v in status.items():
        baris.append(f"  - {k:<13}: {v} ({v / n * 100:.0f}%)")
    return "\n".join(baris)


def buat_baris_data(nama, jenis, durasi, belanja, saldo, hasil):
    return {
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "nama": nama,
        "jenis_kendaraan": jenis,
        "durasi_jam": durasi,
        "total_belanja": belanja,
        "saldo_awal": saldo,
        "tarif_dasar": hasil["tarif_dasar"],
        "potongan": hasil["potongan"],
        "total_bayar": hasil["total_bayar"],
        "status_pembayaran": hasil["status_pembayaran"],
        "sisa_saldo": hasil["sisa_saldo"],
    }


# ---------------------------------------------------------------------------
# Tampilan CLI (Command Line Interface)
# ---------------------------------------------------------------------------
def jalankan_cli():
    print("=" * 40)
    print("   HaMart - Parkir & Belanja Terpadu")
    print("=" * 40)
    while True:
        nama = input("Nama pengguna            : ").strip() or "Pengguna"
        jenis = ""
        while jenis not in ("motor", "mobil"):
            jenis = input("Jenis kendaraan (motor/mobil): ").strip().lower()
        try:
            durasi = max(1, int(input("Durasi parkir (jam)      : ")))
            belanja = max(0, int(input("Total belanja hari ini (Rp): ")))
            saldo = max(0, int(input("Saldo kartu HaMart (Rp)   : ")))
        except ValueError:
            print("Input harus berupa angka bulat.\n")
            continue

        h = hitung_parkir(jenis, durasi, belanja, saldo)
        print("-" * 40)
        print(f"Tarif dasar : {rupiah(h['tarif_dasar'])}")
        print(f"Potongan    : {rupiah(h['potongan'])}")
        print(f"Total bayar : {rupiah(h['total_bayar'])}")
        print(f"Status      : {h['status_pembayaran']}")
        print(f"Sisa saldo  : {rupiah(h['sisa_saldo'])}")
        if h["status_pembayaran"] == "Saldo Kurang":
            print("Saldo tidak cukup, silakan isi saldo terlebih dahulu.")
        print("-" * 40)
        simpan_data(buat_baris_data(nama, jenis, durasi, belanja, saldo, h))

        lagi = input("Hitung lagi? (y/n): ").strip().lower()
        if lagi != "y":
            break
    print()
    print(buat_rekap(baca_data()))


# ---------------------------------------------------------------------------
# TAMPILAN GUI (Tkinter)
# ---------------------------------------------------------------------------
def jalankan_gui():
    import tkinter as tk
    from tkinter import ttk, messagebox

    HIJAU = "#1B7F5C"
    HIJAU_MUDA = "#E6F4EE"
    ABU = "#F4F6F8"

    root = tk.Tk()
    root.title("HaMart - Parkir & Belanja Terpadu")
    root.geometry("860x640")
    root.configure(bg=ABU)
    root.minsize(820, 600)

    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TLabel", background=ABU, font=("Segoe UI", 10))
    style.configure("TLabelframe", background=ABU)
    style.configure("TLabelframe.Label", background=ABU, font=("Segoe UI", 10, "bold"),
                    foreground=HIJAU)
    style.configure("Hijau.TButton", background=HIJAU, foreground="white",
                    font=("Segoe UI", 10, "bold"), padding=6)
    style.map("Hijau.TButton", background=[("active", "#14664A")])
    style.configure("Treeview", rowheight=24, font=("Segoe UI", 9))
    style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    # Header
    header = tk.Frame(root, bg=HIJAU, height=64)
    header.pack(fill="x")
    tk.Label(header, text="HaMart", bg=HIJAU, fg="white",
             font=("Segoe UI", 20, "bold")).pack(side="left", padx=18, pady=10)
    tk.Label(header, text="Kartu Terpadu Pembayaran Parkir & Belanja", bg=HIJAU,
             fg="#CFEBDD", font=("Segoe UI", 10)).pack(side="left")

    body = tk.Frame(root, bg=ABU)
    body.pack(fill="both", expand=True, padx=14, pady=10)

    # ---- Form input ----
    frm = ttk.LabelFrame(body, text=" Data Pengguna ", padding=12)
    frm.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

    v_nama = tk.StringVar()
    v_jenis = tk.StringVar(value="motor")
    v_durasi = tk.StringVar()
    v_belanja = tk.StringVar(value="0")
    v_saldo = tk.StringVar()

    def baris(r, label, widget):
        ttk.Label(frm, text=label).grid(row=r, column=0, sticky="w", pady=5)
        widget.grid(row=r, column=1, sticky="ew", pady=5, padx=(10, 0))

    baris(0, "Nama pengguna", ttk.Entry(frm, textvariable=v_nama, width=24))
    baris(1, "Jenis kendaraan", ttk.Combobox(frm, textvariable=v_jenis, width=22,
                                             values=["motor", "mobil"], state="readonly"))
    baris(2, "Durasi parkir (jam)", ttk.Entry(frm, textvariable=v_durasi, width=24))
    baris(3, "Total belanja (Rp)", ttk.Entry(frm, textvariable=v_belanja, width=24))
    baris(4, "Saldo kartu (Rp)", ttk.Entry(frm, textvariable=v_saldo, width=24))
    frm.columnconfigure(1, weight=1)

    info = ("Tarif parkir:\n"
            "Motor : Rp2.000 jam 1, +Rp1.000/jam, maks Rp6.000\n"
            "Mobil : Rp5.000 jam 1, +Rp2.000/jam, maks Rp15.000\n\n"
            "Keringanan dari belanja:\n"
            ">= Rp200.000 : parkir gratis\n"
            ">= Rp100.000 : potongan 50%")
    tk.Label(frm, text=info, bg=HIJAU_MUDA, justify="left", anchor="w",
             font=("Segoe UI", 9), padx=10, pady=8).grid(row=6, column=0, columnspan=2,
                                                          sticky="ew", pady=(14, 0))

    # ---- Hasil ----
    hasil_frame = ttk.LabelFrame(body, text=" Hasil Perhitungan ", padding=12)
    hasil_frame.grid(row=0, column=1, sticky="nsew")
    lbl_status = tk.Label(hasil_frame, text="-", font=("Segoe UI", 16, "bold"),
                          bg=ABU, fg="#555")
    lbl_status.pack(anchor="w")
    txt_hasil = tk.Text(hasil_frame, height=13, width=44, font=("Consolas", 10),
                        bg="white", relief="flat", state="disabled", padx=8, pady=8)
    txt_hasil.pack(fill="both", expand=True, pady=(8, 0))

    body.columnconfigure(0, weight=0)
    body.columnconfigure(1, weight=1)

    # ---- Riwayat ----
    riwayat = ttk.LabelFrame(body, text=" Riwayat Transaksi ", padding=8)
    riwayat.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(10, 0))
    body.rowconfigure(1, weight=1)

    kolom = ("nama", "kendaraan", "durasi", "belanja", "tarif", "bayar", "status", "sisa")
    tree = ttk.Treeview(riwayat, columns=kolom, show="headings", height=6)
    judul = {"nama": "Nama", "kendaraan": "Kendaraan", "durasi": "Jam", "belanja": "Belanja",
             "tarif": "Tarif Dasar", "bayar": "Total Bayar", "status": "Status",
             "sisa": "Sisa Saldo"}
    lebar = {"nama": 120, "kendaraan": 80, "durasi": 40, "belanja": 90, "tarif": 85,
             "bayar": 85, "status": 95, "sisa": 90}
    for k in kolom:
        tree.heading(k, text=judul[k])
        tree.column(k, width=lebar[k], anchor="center")
    tree.pack(side="left", fill="both", expand=True)
    sb = ttk.Scrollbar(riwayat, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")

    def tambah_ke_tree(d):
        tree.insert("", "end", values=(
            d["nama"], d["jenis_kendaraan"], d["durasi_jam"],
            rupiah(int(d["total_belanja"])), rupiah(int(d["tarif_dasar"])),
            rupiah(int(d["total_bayar"])), d["status_pembayaran"],
            rupiah(int(d["sisa_saldo"]))))
        tree.yview_moveto(1)

    for d in baca_data():
        tambah_ke_tree(d)

    # ---- Aksi ----
    def tampilkan_hasil(teks, status, warna):
        lbl_status.config(text=status, fg=warna)
        txt_hasil.config(state="normal")
        txt_hasil.delete("1.0", "end")
        txt_hasil.insert("end", teks)
        txt_hasil.config(state="disabled")

    def hitung():
        nama = v_nama.get().strip()
        if not nama:
            messagebox.showwarning("Data belum lengkap", "Nama pengguna wajib diisi.")
            return
        try:
            durasi = int(v_durasi.get())
            belanja = int(v_belanja.get() or 0)
            saldo = int(v_saldo.get())
        except ValueError:
            messagebox.showerror("Input salah",
                                 "Durasi, belanja, dan saldo harus berupa angka bulat.")
            return
        if durasi < 1 or belanja < 0 or saldo < 0:
            messagebox.showerror("Input salah",
                                 "Durasi minimal 1 jam; belanja dan saldo tidak boleh negatif.")
            return

        jenis = v_jenis.get()
        h = hitung_parkir(jenis, durasi, belanja, saldo)

        teks = (
            f"Pengguna     : {nama}\n"
            f"Kendaraan    : {jenis.capitalize()}  ({durasi} jam)\n"
            f"Total belanja: {rupiah(belanja)}\n"
            f"Saldo awal   : {rupiah(saldo)}\n"
            f"{'-' * 40}\n"
            f"Tarif dasar  : {rupiah(h['tarif_dasar'])}\n"
            f"Potongan     : {rupiah(h['potongan'])}\n"
            f"Total bayar  : {rupiah(h['total_bayar'])}\n"
            f"Sisa saldo   : {rupiah(h['sisa_saldo'])}\n"
            f"{'-' * 40}\n"
            f"Cabang logika yang berjalan:\n"
            f" T1: {h['cabang'][0]}\n"
            f" T2: {h['cabang'][1]}\n"
            f" T3: {h['cabang'][2]}"
        )
        warna = {"Gratis": "#1565C0", "Berhasil": HIJAU, "Saldo Kurang": "#C62828"}
        tampilkan_hasil(teks, h["status_pembayaran"], warna[h["status_pembayaran"]])

        data = buat_baris_data(nama, jenis, durasi, belanja, saldo, h)
        simpan_data(data)
        tambah_ke_tree(data)

        if h["status_pembayaran"] == "Saldo Kurang":
            messagebox.showwarning("Saldo Kurang",
                                   "Saldo kartu tidak cukup. Silakan isi saldo terlebih dahulu.\n"
                                   "Saldo tidak dipotong.")

    def reset():
        v_nama.set("")
        v_jenis.set("motor")
        v_durasi.set("")
        v_belanja.set("0")
        v_saldo.set("")
        tampilkan_hasil("", "-", "#555")

    def rekap():
        win = tk.Toplevel(root)
        win.title("Rekap Data Pengguna")
        win.geometry("460x420")
        t = tk.Text(win, font=("Consolas", 10), padx=12, pady=12)
        t.pack(fill="both", expand=True)
        t.insert("end", buat_rekap(baca_data()))
        t.config(state="disabled")

    def buka_csv():
        messagebox.showinfo("Lokasi file data", f"Data tersimpan di:\n{FILE_DATA}\n\n"
                            "File CSV ini bisa dibuka dengan Excel untuk olah data.")

    tombol = tk.Frame(frm, bg=ABU)
    tombol.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(12, 0))
    ttk.Button(tombol, text="Hitung Parkir", style="Hijau.TButton",
               command=hitung).pack(side="left", fill="x", expand=True)
    ttk.Button(tombol, text="Reset", command=reset).pack(side="left", padx=(6, 0))

    bawah = tk.Frame(root, bg=ABU)
    bawah.pack(fill="x", padx=14, pady=(0, 10))
    ttk.Button(bawah, text="Rekap Data", command=rekap).pack(side="left")
    ttk.Button(bawah, text="Lokasi File Data (CSV)", command=buka_csv).pack(side="left", padx=6)

    root.bind("<Return>", lambda e: hitung())
    root.mainloop()


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if "--cli" in sys.argv:
        jalankan_cli()
    else:
        try:
            jalankan_gui()
        except Exception as e:  # jika Tkinter tidak tersedia
            print("GUI tidak dapat dijalankan (", e, ")\nMenjalankan mode teks...\n")
            jalankan_cli()
