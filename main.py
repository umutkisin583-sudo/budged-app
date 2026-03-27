
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from database import Database
from datetime import datetime, timedelta

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


KAT_GELIR = ["Maaş", "Yatırım", "Ek İş", "Diğer"]
KAT_GIDER = ["Kira", "Fatura", "Market", "Ulaşım", "Eğlence"]


class BudgetApp:


    def __init__(self, root):
        self.root = root
        self.root.title("Kişisel Bütçe ve Gider Takip Sistemi")
        self.root.geometry("1100x650")


        self.current_user_id = None


        self.baslangic_tarih = None
        self.bitis_tarih = None
        self.filtre_aktif = False


        self.liste_kutusu = None
        self.lbl_gelir = None
        self.lbl_gider = None
        self.lbl_bakiye = None
        self.secim_var = None
        self.kutu_kategori = None
        self.giris_tutar = None
        self.entry_user = None
        self.entry_pass = None
        self.entry_reg_user = None
        self.entry_reg_pass = None
        self.entry_reg_mail = None
        self.lbl_filtre_durum = None

        self.giris_sayfa_ac()



    def ekrani_temizle(self):

        for widget in self.root.winfo_children():
            widget.destroy()



    def bugun_filtrele(self):

        bugun = datetime.now().date()
        self.baslangic_tarih = bugun.strftime('%Y-%m-%d 00:00:00')
        self.bitis_tarih = bugun.strftime('%Y-%m-%d 23:59:59')
        self.filtre_aktif = True
        self.lbl_filtre_durum.configure(text="Filtre: Bugün", text_color="#2CC985")
        self.verileri_yukle()

    def bu_hafta_filtrele(self):

        bugun = datetime.now().date()
        hafta_basi = bugun - timedelta(days=bugun.weekday())
        self.baslangic_tarih = hafta_basi.strftime('%Y-%m-%d 00:00:00')
        self.bitis_tarih = bugun.strftime('%Y-%m-%d 23:59:59')
        self.filtre_aktif = True
        self.lbl_filtre_durum.configure(text="Filtre: Bu Hafta", text_color="#2CC985")
        self.verileri_yukle()

    def bu_ay_filtrele(self):
        bugun = datetime.now().date()
        ay_basi = bugun.replace(day=1)
        self.baslangic_tarih = ay_basi.strftime('%Y-%m-%d 00:00:00')
        self.bitis_tarih = bugun.strftime('%Y-%m-%d 23:59:59')
        self.filtre_aktif = True
        self.lbl_filtre_durum.configure(text="Filtre: Bu Ay", text_color="#2CC985")
        self.verileri_yukle()

    def gecen_ay_filtrele(self):
        bugun = datetime.now().date()
        bu_ay_basi = bugun.replace(day=1)
        gecen_ay_sonu = bu_ay_basi - timedelta(days=1)
        gecen_ay_basi = gecen_ay_sonu.replace(day=1)
        self.baslangic_tarih = gecen_ay_basi.strftime('%Y-%m-%d 00:00:00')
        self.bitis_tarih = gecen_ay_sonu.strftime('%Y-%m-%d 23:59:59')
        self.filtre_aktif = True
        self.lbl_filtre_durum.configure(text="Filtre: Geçen Ay", text_color="#2CC985")
        self.verileri_yukle()

    def filtreyi_kaldir(self):
        self.baslangic_tarih = None
        self.bitis_tarih = None
        self.filtre_aktif = False
        self.lbl_filtre_durum.configure(text="Filtre: Tümü", text_color="gray")
        self.verileri_yukle()


    def giris_kontrol(self):
        kullanici_adi = self.entry_user.get()
        sifre = self.entry_pass.get()

        user = Database.kullanici_giris(kullanici_adi, sifre)

        if user:
            self.current_user_id = user['id']
            self.ana_sayfa_ac()
        else:
            messagebox.showerror("Hata", "Kullanıcı adı veya şifre hatalı!")

    def kayit_tamamla(self):
        kullanici_adi = self.entry_reg_user.get().strip()
        sifre = self.entry_reg_pass.get()
        mail = self.entry_reg_mail.get().strip()

        if not kullanici_adi or not sifre or not mail:
            messagebox.showwarning("Uyarı", "Tüm alanları doldurunuz!")
            return

        if len(kullanici_adi) < 3:
            messagebox.showwarning("Uyarı", "Kullanıcı adı en az 3 karakter olmalı!")
            return

        if len(sifre) < 6:
            messagebox.showwarning("Uyarı", "Şifre en az 6 karakter olmalı!")
            return

        if "@" not in mail or "." not in mail:
            messagebox.showwarning("Uyarı", "Geçerli bir e-posta adresi giriniz!")
            return

        basarili, mesaj = Database.kullanici_kayit(kullanici_adi, sifre, mail)

        if basarili:
            messagebox.showinfo("Başarılı", mesaj + " Giriş yapabilirsiniz.")
            self.giris_sayfa_ac()
        else:
            messagebox.showerror("Hata", mesaj)

    def cikis_yap(self):

        self.current_user_id = None
        self.baslangic_tarih = None
        self.bitis_tarih = None
        self.filtre_aktif = False
        self.giris_sayfa_ac()


    def radio_degisti(self):
        secim = self.secim_var.get()

        if secim == "Gelir":
            self.kutu_kategori.configure(values=KAT_GELIR)
            self.kutu_kategori.set(KAT_GELIR[0])
        else:
            self.kutu_kategori.configure(values=KAT_GIDER)
            self.kutu_kategori.set(KAT_GIDER[0])

    def verileri_yukle(self):
        self.liste_kutusu.delete(0, tk.END)

        islemler = Database.islemleri_getir(
            self.current_user_id,
            self.baslangic_tarih,
            self.bitis_tarih
        )

        for islem in islemler:
            tarih_str = islem[4].strftime('%d.%m.%Y %H:%M') if islem[4] else "Tarih yok"
            self.liste_kutusu.insert(
                tk.END,
                f"{islem[0]} | {islem[1]} | {islem[2]} | {islem[3]} TL | {tarih_str}"
            )

        gelir = Database.toplam_gelir_getir(
            self.current_user_id,
            self.baslangic_tarih,
            self.bitis_tarih
        )
        gider = Database.toplam_gider_getir(
            self.current_user_id,
            self.baslangic_tarih,
            self.bitis_tarih
        )
        bakiye = gelir - gider

        self.lbl_gelir.configure(text=f"{gelir:.2f} TL")
        self.lbl_gider.configure(text=f"{gider:.2f} TL")
        self.lbl_bakiye.configure(text=f"{bakiye:.2f} TL")

    def islem_ekle(self):
        tutar_str = self.giris_tutar.get().strip()

        if not tutar_str:
            messagebox.showwarning("Uyarı", "Lütfen tutar giriniz!")
            return

        try:
            tutar = float(tutar_str)
        except ValueError:
            messagebox.showerror("Hata", "Geçerli bir tutar giriniz! (Örn: 100 veya 100.50)")
            return

        if tutar <= 0:
            messagebox.showwarning("Uyarı", "Tutar sıfırdan büyük olmalı!")
            return

        if tutar > 1000000000:
            messagebox.showwarning("Uyarı", "Tutar çok büyük! Lütfen gerçekçi bir değer girin.")
            return

        tur = self.secim_var.get()
        kategori = self.kutu_kategori.get()

        if Database.islem_ekle(self.current_user_id, tur, kategori, tutar):
            self.giris_tutar.delete(0, tk.END)
            self.verileri_yukle()
        else:
            messagebox.showerror("Hata", "İşlem eklenemedi!")

    def islem_sil(self):
        try:
            secili = self.liste_kutusu.get(self.liste_kutusu.curselection())
            islem_id = secili.split(" | ")[0]

            if Database.islem_sil(islem_id, self.current_user_id):
                self.verileri_yukle()
        except tk.TclError:
            messagebox.showwarning("Uyarı", "Lütfen silinecek işlemi seçiniz!")


    def giris_sayfa_ac(self):
        self.ekrani_temizle()

        frame = ctk.CTkFrame(self.root, width=400, height=450, corner_radius=20)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        frame.grid_columnconfigure(0, weight=1)


        ctk.CTkLabel(
            frame, text="HOŞ GELDİNİZ",
            font=("Arial", 24, "bold")
        ).grid(row=0, column=0, pady=(40, 20))

        self.entry_user = ctk.CTkEntry(
            frame, width=250, height=40,
            placeholder_text="Kullanıcı Adı"
        )
        self.entry_user.grid(row=1, column=0, pady=10)

        self.entry_pass = ctk.CTkEntry(
            frame, width=250, height=40,
            placeholder_text="Şifre", show="*"
        )
        self.entry_pass.grid(row=2, column=0, pady=10)

        ctk.CTkButton(
            frame, text="GİRİŞ YAP",
            command=self.giris_kontrol,
            width=250, height=40,
            fg_color="#2CC985", hover_color="#209663"
        ).grid(row=3, column=0, pady=20)

        ctk.CTkLabel(
            frame, text="Hesabın yok mu?",
            text_color="gray"
        ).grid(row=4, column=0)

        ctk.CTkButton(
            frame, text="Hemen Kayıt Ol",
            command=self.kayit_sayfa_ac,
            width=150, fg_color="transparent",
            border_width=0, text_color="#3B8ED0", hover=False
        ).grid(row=5, column=0)

    def kayit_sayfa_ac(self):
        self.ekrani_temizle()

        frame = ctk.CTkFrame(self.root, width=400, height=520, corner_radius=20)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame, text="YENİ HESAP",
            font=("Arial", 24, "bold")
        ).grid(row=0, column=0, pady=(40, 20))

        ctk.CTkLabel(
            frame, text="Bilgilerini girerek aramıza katıl.",
            text_color="gray"
        ).grid(row=1, column=0, pady=(0, 20))

        self.entry_reg_user = ctk.CTkEntry(
            frame, width=250, height=40,
            placeholder_text="Kullanıcı Adı"
        )
        self.entry_reg_user.grid(row=2, column=0, pady=10)

        # E-posta
        self.entry_reg_mail = ctk.CTkEntry(
            frame, width=250, height=40,
            placeholder_text="E-posta"
        )
        self.entry_reg_mail.grid(row=3, column=0, pady=10)

        # Şifre
        self.entry_reg_pass = ctk.CTkEntry(
            frame, width=250, height=40,
            placeholder_text="Şifre (En az 6 karakter)", show="*"
        )
        self.entry_reg_pass.grid(row=4, column=0, pady=10)


        ctk.CTkButton(
            frame, text="KAYDI TAMAMLA",
            command=self.kayit_tamamla,
            width=250, height=40, fg_color="#3B8ED0"
        ).grid(row=5, column=0, pady=20)

        ctk.CTkButton(
            frame, text="< Giriş Ekranına Dön",
            command=self.giris_sayfa_ac,
            width=200, fg_color="transparent", text_color="gray"
        ).grid(row=6, column=0)

    def ana_sayfa_ac(self):
        self.ekrani_temizle()

        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_columnconfigure(2, weight=0)
        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)

        self.ust_panel_olustur()

        self.sol_panel_olustur()
        self.orta_panel_olustur()
        self.sag_panel_olustur()

        self.verileri_yukle()

    def ust_panel_olustur(self):
        frame = ctk.CTkFrame(self.root, height=80, corner_radius=15)
        frame.grid(row=0, column=0, columnspan=3, padx=20, pady=(20, 10), sticky="ew")
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=0)
        frame.grid_columnconfigure(2, weight=0)
        frame.grid_columnconfigure(3, weight=0)
        frame.grid_columnconfigure(4, weight=0)
        frame.grid_columnconfigure(5, weight=0)

        self.lbl_filtre_durum = ctk.CTkLabel(
            frame, text="Filtre: Tümü",
            font=("Arial", 14, "bold"),
            text_color="gray"
        )
        self.lbl_filtre_durum.grid(row=0, column=0, padx=20, sticky="w")

        ctk.CTkButton(
            frame, text="Bugün",
            command=self.bugun_filtrele,
            width=90, height=35,
            fg_color="#3B8ED0", hover_color="#2d6da8"
        ).grid(row=0, column=1, padx=5)

        ctk.CTkButton(
            frame, text="Bu Hafta",
            command=self.bu_hafta_filtrele,
            width=90, height=35,
            fg_color="#3B8ED0", hover_color="#2d6da8"
        ).grid(row=0, column=2, padx=5)

        ctk.CTkButton(
            frame, text="Bu Ay",
            command=self.bu_ay_filtrele,
            width=90, height=35,
            fg_color="#3B8ED0", hover_color="#2d6da8"
        ).grid(row=0, column=3, padx=5)

        ctk.CTkButton(
            frame, text="Geçen Ay",
            command=self.gecen_ay_filtrele,
            width=90, height=35,
            fg_color="#3B8ED0", hover_color="#2d6da8"
        ).grid(row=0, column=4, padx=5)

        ctk.CTkButton(
            frame, text="✖ Filtreyi Kaldır",
            command=self.filtreyi_kaldir,
            width=120, height=35,
            fg_color="#555", hover_color="#444"
        ).grid(row=0, column=5, padx=(5, 20))

    def sol_panel_olustur(self):
        frame = ctk.CTkFrame(self.root, width=250, corner_radius=15)
        frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ns")
        frame.grid_propagate(False)

        ctk.CTkLabel(
            frame, text="İŞLEM EKLE",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=20)

        self.secim_var = tk.StringVar(value="Gelir")

        ctk.CTkLabel(frame, text="Tür:").grid(row=1, column=0, padx=10, sticky="e")

        ctk.CTkRadioButton(
            frame, text="Gelir",
            variable=self.secim_var, value="Gelir",
            command=self.radio_degisti, fg_color="#2CC985"
        ).grid(row=1, column=1, sticky="w", pady=5)

        ctk.CTkRadioButton(
            frame, text="Gider",
            variable=self.secim_var, value="Gider",
            command=self.radio_degisti, fg_color="#FF4757"
        ).grid(row=2, column=1, sticky="w", pady=5)

        ctk.CTkLabel(frame, text="Kategori:").grid(
            row=3, column=0, padx=10, sticky="e", pady=10
        )

        self.kutu_kategori = ctk.CTkComboBox(frame, values=KAT_GELIR, width=140)
        self.kutu_kategori.grid(row=3, column=1, sticky="w")

        ctk.CTkLabel(frame, text="Tutar:").grid(
            row=4, column=0, padx=10, sticky="e", pady=5
        )

        self.giris_tutar = ctk.CTkEntry(frame, width=140, placeholder_text="0.00")
        self.giris_tutar.grid(row=4, column=1, sticky="w")

        ctk.CTkButton(
            frame, text="EKLE",
            command=self.islem_ekle,
            width=200, height=40, font=("Arial", 14, "bold"),
            fg_color="#2CC985", hover_color="#25a86e"
        ).grid(row=5, column=0, columnspan=2, pady=30)

    def orta_panel_olustur(self):
        frame = ctk.CTkFrame(self.root, corner_radius=15)
        frame.grid(row=1, column=1, padx=0, pady=(0, 20), sticky="nsew")
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame, text="GEÇMİŞ İŞLEMLER",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, pady=15)

        scroll_frame = ctk.CTkScrollableFrame(
            frame,
            fg_color="#2b2b2b",
            corner_radius=10
        )
        scroll_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=5)
        scroll_frame.grid_columnconfigure(0, weight=1)

        self.liste_kutusu = tk.Listbox(
            scroll_frame, bg="#2b2b2b", fg="white",
            font=("Courier", 10),
            borderwidth=0, highlightthickness=0
        )
        self.liste_kutusu.grid(row=0, column=0, sticky="nsew")

        ctk.CTkButton(
            frame, text="SEÇİLİ OLANI SİL",
            command=self.islem_sil,
            fg_color="#FF4757", hover_color="#d63030"
        ).grid(row=2, column=0, pady=20, padx=20, sticky="ew")

    def sag_panel_olustur(self):
        frame = ctk.CTkFrame(self.root, width=250, corner_radius=15)
        frame.grid(row=1, column=2, padx=20, pady=(0, 20), sticky="ns")
        frame.grid_propagate(False)
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            frame, text="ÇIKIŞ YAP",
            command=self.cikis_yap,
            fg_color="#555", height=30
        ).grid(row=0, column=0, pady=10, padx=10, sticky="e")

        ctk.CTkLabel(
            frame, text="ÖZET DURUM",
            font=("Arial", 18, "bold")
        ).grid(row=1, column=0, pady=10)

        self.gelir_karti_olustur(frame)

        self.gider_karti_olustur(frame)

        self.bakiye_karti_olustur(frame)

        ctk.CTkButton(
            frame, text="DETAYLI RAPOR",
            command=self.rapor_sayfa_ac,
            fg_color="#3B8ED0", height=50
        ).grid(row=5, column=0, pady=30, sticky="ew", padx=15)

    def gelir_karti_olustur(self, parent):
        kart = ctk.CTkFrame(
            parent, fg_color="#2b2b2b",
            border_color="#2CC985", border_width=2, corner_radius=10
        )
        kart.grid(row=2, column=0, sticky="ew", padx=15, pady=5)
        kart.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kart, text="Toplam Gelir",
            text_color="gray"
        ).grid(row=0, column=0, pady=(10, 0))

        self.lbl_gelir = ctk.CTkLabel(
            kart, text="0 TL",
            font=("Arial", 20, "bold"), text_color="#2CC985"
        )
        self.lbl_gelir.grid(row=1, column=0, pady=(0, 10))

    def gider_karti_olustur(self, parent):
        kart = ctk.CTkFrame(
            parent, fg_color="#2b2b2b",
            border_color="#FF4757", border_width=2, corner_radius=10
        )
        kart.grid(row=3, column=0, sticky="ew", padx=15, pady=5)
        kart.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kart, text="Toplam Gider",
            text_color="gray"
        ).grid(row=0, column=0, pady=(10, 0))

        self.lbl_gider = ctk.CTkLabel(
            kart, text="0 TL",
            font=("Arial", 20, "bold"), text_color="#FF4757"
        )
        self.lbl_gider.grid(row=1, column=0, pady=(0, 10))

    def bakiye_karti_olustur(self, parent):
        kart = ctk.CTkFrame(
            parent, fg_color="#2b2b2b",
            border_color="#3B8ED0", border_width=2, corner_radius=10
        )
        kart.grid(row=4, column=0, sticky="ew", padx=15, pady=5)
        kart.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kart, text="Net Bakiye",
            text_color="gray"
        ).grid(row=0, column=0, pady=(10, 0))

        self.lbl_bakiye = ctk.CTkLabel(
            kart, text="0 TL",
            font=("Arial", 20, "bold"), text_color="#3B8ED0"
        )
        self.lbl_bakiye.grid(row=1, column=0, pady=(0, 10))

    def rapor_sayfa_ac(self):
        self.ekrani_temizle()

        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)

        baslik_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        baslik_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        baslik_frame.grid_columnconfigure(0, weight=0)
        baslik_frame.grid_columnconfigure(1, weight=1)
        baslik_frame.grid_columnconfigure(2, weight=0)

        ctk.CTkButton(
            baslik_frame, text="< GERİ DÖN",
            command=self.ana_sayfa_ac,
            fg_color="#555", width=150, height=40
        ).grid(row=0, column=0, sticky="w")

        orta_frame = ctk.CTkFrame(baslik_frame, fg_color="transparent")
        orta_frame.grid(row=0, column=1)

        ctk.CTkLabel(
            orta_frame, text="DETAYLI KATEGORİ RAPORU",
            font=("Arial", 26, "bold"), text_color="#3B8ED0"
        ).grid(row=0, column=0, pady=(0, 5))

        filtre_text = "Tüm Zamanlar"
        if self.filtre_aktif:
            if self.baslangic_tarih and self.bitis_tarih:
                bas_tarih = datetime.strptime(self.baslangic_tarih, '%Y-%m-%d %H:%M:%S')
                bit_tarih = datetime.strptime(self.bitis_tarih, '%Y-%m-%d %H:%M:%S')
                filtre_text = f"{bas_tarih.strftime('%d.%m.%Y')} - {bit_tarih.strftime('%d.%m.%Y')}"

        ctk.CTkLabel(
            orta_frame, text=f"Rapor Dönemi: {filtre_text}",
            font=("Arial", 14), text_color="gray"
        ).grid(row=1, column=0)

        scroll_alan = ctk.CTkScrollableFrame(self.root)
        scroll_alan.grid(row=1, column=0, sticky="nsew", padx=150, pady=(0, 30))
        scroll_alan.grid_columnconfigure(0, weight=1)

        rapor = Database.kategori_raporu_getir(
            self.current_user_id,
            self.baslangic_tarih,
            self.bitis_tarih
        )

        if not rapor:
            bos_frame = ctk.CTkFrame(scroll_alan, fg_color="transparent")
            bos_frame.grid(row=0, column=0, pady=100)

            ctk.CTkLabel(
                bos_frame, text="📊",
                font=("Arial", 60)
            ).grid(row=0, column=0, pady=(0, 10))

            ctk.CTkLabel(
                bos_frame, text="Bu dönemde veri yok.",
                font=("Arial", 16), text_color="gray"
            ).grid(row=1, column=0)
        else:
            for idx, (tur, kategori, tutar) in enumerate(rapor):
                self.rapor_satiri_olustur(scroll_alan, idx, tur, kategori, tutar)

    def rapor_satiri_olustur(self, parent, idx, tur, kategori, tutar):
        renk = "#2CC985" if tur == "Gelir" else "#FF4757"

        satir = ctk.CTkFrame(
            parent, fg_color="#2b2b2b",
            border_color=renk, border_width=2,
            corner_radius=12
        )
        satir.grid(row=idx, column=0, sticky="ew", pady=8, padx=5)
        satir.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            satir, text=f"{tur} - {kategori}",
            font=("Arial", 15, "bold")
        ).grid(row=0, column=0, padx=25, pady=18, sticky="w")

        ctk.CTkLabel(
            satir, text=f"{tutar:.2f} TL",
            font=("Arial", 17, "bold"), text_color=renk
        ).grid(row=0, column=1, padx=25, pady=18, sticky="e")



if __name__ == "__main__":
    root = ctk.CTk()
    app = BudgetApp(root)
    root.mainloop()