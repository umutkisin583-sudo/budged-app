
import mysql.connector
from tkinter import messagebox
from datetime import datetime, timedelta

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'umut2004U.',
    'database': 'butce_db'
}


class Database:

    @staticmethod
    def get_connection():
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            return conn
        except mysql.connector.Error as err:
            messagebox.showerror("Hata", f"Veritabanı Hatası: {err}")
            return None

    @staticmethod
    def kullanici_giris(kullanici_adi, sifre):
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM users WHERE username = %s AND password = %s",
                (kullanici_adi, sifre)
            )
            user = cursor.fetchone()
            conn.close()
            return user
        return None

    @staticmethod
    def kullanici_kayit(kullanici_adi, sifre, mail):
        conn = Database.get_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, password, mail) VALUES (%s, %s, %s)",
                    (kullanici_adi, sifre, mail)
                )
                conn.commit()
                conn.close()
                return True, "Kayıt başarılı!"
            except mysql.connector.IntegrityError:
                conn.close()
                return False, "Bu kullanıcı adı veya e-posta zaten alınmış."
            except Exception as e:
                conn.close()
                return False, f"Bir hata oluştu: {e}"
        return False, "Veritabanı bağlantısı kurulamadı."

    @staticmethod
    def islemleri_getir(user_id, baslangic_tarih=None, bitis_tarih=None):
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor()

            if baslangic_tarih and bitis_tarih:
                cursor.execute(
                    "SELECT id, tur, kategori, tutar, tarih FROM islemler WHERE user_id = %s AND tarih BETWEEN %s AND %s ORDER BY tarih DESC",
                    (user_id, baslangic_tarih, bitis_tarih)
                )
            else:
                cursor.execute(
                    "SELECT id, tur, kategori, tutar, tarih FROM islemler WHERE user_id = %s ORDER BY tarih DESC",
                    (user_id,)
                )

            islemler = cursor.fetchall()
            conn.close()
            return islemler
        return []

    @staticmethod
    def toplam_gelir_getir(user_id, baslangic_tarih=None, bitis_tarih=None):
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor()

            if baslangic_tarih and bitis_tarih:
                cursor.execute(
                    "SELECT SUM(tutar) FROM islemler WHERE tur='Gelir' AND user_id=%s AND tarih BETWEEN %s AND %s",
                    (user_id, baslangic_tarih, bitis_tarih)
                )
            else:
                cursor.execute(
                    "SELECT SUM(tutar) FROM islemler WHERE tur='Gelir' AND user_id=%s",
                    (user_id,)
                )

            result = cursor.fetchone()[0]
            conn.close()
            return float(result) if result else 0.0
        return 0.0

    @staticmethod
    def toplam_gider_getir(user_id, baslangic_tarih=None, bitis_tarih=None):
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor()

            if baslangic_tarih and bitis_tarih:
                cursor.execute(
                    "SELECT SUM(tutar) FROM islemler WHERE tur='Gider' AND user_id=%s AND tarih BETWEEN %s AND %s",
                    (user_id, baslangic_tarih, bitis_tarih)
                )
            else:
                cursor.execute(
                    "SELECT SUM(tutar) FROM islemler WHERE tur='Gider' AND user_id=%s",
                    (user_id,)
                )

            result = cursor.fetchone()[0]
            conn.close()
            return float(result) if result else 0.0
        return 0.0

    @staticmethod
    def islem_ekle(user_id, tur, kategori, tutar):
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor()
            simdi = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute(
                "INSERT INTO islemler (user_id, tur, kategori, tutar, tarih) VALUES (%s, %s, %s, %s, %s)",
                (user_id, tur, kategori, tutar, simdi)
            )
            conn.commit()
            conn.close()
            return True
        return False

    @staticmethod
    def islem_sil(islem_id, user_id):
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM islemler WHERE id=%s AND user_id=%s",
                (islem_id, user_id)
            )
            conn.commit()
            conn.close()
            return True
        return False

    @staticmethod
    def kategori_raporu_getir(user_id, baslangic_tarih=None, bitis_tarih=None):
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor()

            if baslangic_tarih and bitis_tarih:
                cursor.execute(
                    "SELECT tur, kategori, SUM(tutar) FROM islemler WHERE user_id = %s AND tarih BETWEEN %s AND %s GROUP BY tur, kategori",
                    (user_id, baslangic_tarih, bitis_tarih)
                )
            else:
                cursor.execute(
                    "SELECT tur, kategori, SUM(tutar) FROM islemler WHERE user_id = %s GROUP BY tur, kategori",
                    (user_id,)
                )

            rapor = cursor.fetchall()
            conn.close()
            return rapor
        return []