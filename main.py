import customtkinter as ctk
from customtkinter import filedialog
from qr_processor import process_file_for_qrs, process_image_for_qrs
import threading
from PIL import ImageGrab, ImageTk
import tkinter as tk

class SnippingTool(ctk.CTkToplevel):
    def __init__(self, parent, image, callback):
        super().__init__(parent)
        self.callback = callback
        self.original_image = image
        
        self.title("Alan Seçin")
        self.attributes('-fullscreen', True)
        self.attributes('-topmost', True)
        self.configure(cursor="crosshair")
        
        # CTkCanvas yerine tk.Canvas resim yerleştirmede daha sorunsuzdur
        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        
        self.tk_image = ImageTk.PhotoImage(self.original_image)
        self.canvas.create_image(0, 0, image=self.tk_image, anchor='nw')
        
        self.start_x = None
        self.start_y = None
        self.rect = None
        
        # Fare olaylarını bağlama
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        
        # Çıkış olayları
        self.bind("<Escape>", lambda e: self.cancel())
        self.bind("<Button-3>", lambda e: self.cancel())

    def on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        if self.rect:
            self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(self.start_x, self.start_y, self.start_x, self.start_y, outline='red', width=3)

    def on_drag(self, event):
        self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)

    def on_release(self, event):
        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)
        
        self.destroy()
        
        # Eğer çok küçük bir alan seçilmemişse (yanlış tıklamayı önler) kırpmayı yap
        if x2 - x1 > 10 and y2 - y1 > 10:
            cropped = self.original_image.crop((x1, y1, x2, y2))
            self.callback(cropped)
        else:
            self.callback(None)

    def cancel(self):
        self.destroy()
        self.callback(None)

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Gelişmiş QR Kod Okuyucu")
        self.geometry("750x600")
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.label = ctk.CTkLabel(self, text="Akıllı QR Kod Okuyucu", font=ctk.CTkFont(size=26, weight="bold"))
        self.label.pack(pady=(20, 5))
        
        self.desc = ctk.CTkLabel(self, text="PDF, Resim dosyaları veya doğrudan Ekran Görüntüsü üzerinden QR okuyun.", text_color="gray")
        self.desc.pack(pady=(0, 15))

        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=10)

        self.btn_file = ctk.CTkButton(self.btn_frame, text="📄 Dosya Seç (PDF/Resim)", command=self.select_file, width=180, height=40)
        self.btn_file.pack(side="left", padx=10)
        
        self.btn_screen = ctk.CTkButton(self.btn_frame, text="✂️ Ekrandan Kırp ve Tara", command=self.start_snipping, width=180, height=40, fg_color="#E07B00", hover_color="#C06A00")
        self.btn_screen.pack(side="left", padx=10)

        self.status_label = ctk.CTkLabel(self, text="Durum: İşlem bekleniyor...", text_color="gray")
        self.status_label.pack(pady=5)

        self.textbox = ctk.CTkTextbox(self, width=680, height=350, font=ctk.CTkFont(size=14))
        self.textbox.pack(pady=10, padx=20)

    def select_file(self):
        file_path = filedialog.askopenfilename(
            title="Bir Dosya Seçin",
            filetypes=[("Desteklenen Dosyalar", "*.pdf *.png *.jpg *.jpeg *.bmp"), ("PDF Dosyaları", "*.pdf"), ("Resim Dosyaları", "*.png;*.jpg;*.jpeg;*.bmp")]
        )
        
        if file_path:
            self.status_label.configure(text="Durum: Dosya işleniyor, lütfen bekleyin...", text_color="orange")
            self.textbox.delete("0.0", "end")
            self._disable_buttons()
            
            threading.Thread(target=self.scan_file, args=(file_path,), daemon=True).start()

    def start_snipping(self):
        self._disable_buttons()
        self.status_label.configure(text="Durum: Ekran görüntüsü bekleniyor...", text_color="orange")
        self.withdraw() # Ana pencereyi gizle ki ekranda çıkmasın
        
        # Pencerenin gizlenmesi için 300ms bekle ve ekranı çek
        self.after(300, self._capture_and_snip)
        
    def _capture_and_snip(self):
        screen = ImageGrab.grab()
        SnippingTool(self, screen, self._on_snip_done)

    def _on_snip_done(self, cropped_image):
        self.deiconify() # Ana pencereyi geri getir
        if cropped_image is None:
            self.status_label.configure(text="Durum: Ekran kırpma iptal edildi.", text_color="gray")
            self._enable_buttons()
            return
            
        self.status_label.configure(text="Durum: Kırpılan alan işleniyor...", text_color="orange")
        self.textbox.delete("0.0", "end")
        threading.Thread(target=self.scan_image_obj, args=(cropped_image,), daemon=True).start()

    def scan_file(self, file_path):
        results, error = process_file_for_qrs(file_path)
        self.after(0, self.update_ui, results, error)
        
    def scan_image_obj(self, image_obj):
        results, error = process_image_for_qrs(image_obj)
        self.after(0, self.update_ui, results, error)

    def _disable_buttons(self):
        self.btn_file.configure(state="disabled")
        self.btn_screen.configure(state="disabled")
        
    def _enable_buttons(self):
        self.btn_file.configure(state="normal")
        self.btn_screen.configure(state="normal")

    def update_ui(self, results, error):
        self._enable_buttons()
        
        if error:
            self.status_label.configure(text="Durum: Bir hata oluştu!", text_color="red")
            self.textbox.insert("end", f"Hata detayı:\n{error}\n")
            return
            
        if results:
            self.status_label.configure(text=f"Durum: İşlem bitti. Toplam {len(results)} adet QR kod bulundu.", text_color="#00FF00")
            for idx, res in enumerate(results, 1):
                qr_text = res['data']
                self.textbox.insert("end", f"[{idx}] Kaynak: {res['source']} :\n{qr_text}\n")
                
                # Eğer okunan değer bir web linki ise otomatik olarak aç
                if qr_text.startswith("http://") or qr_text.startswith("https://"):
                    import webbrowser
                    webbrowser.open(qr_text)
                    self.textbox.insert("end", ">> (Tarayıcıda otomatik olarak açıldı.)\n")
                
                self.textbox.insert("end", "\n" + "-" * 60 + "\n\n")
        else:
            self.status_label.configure(text="Durum: Seçilen alanda/dosyada QR kod bulunamadı.", text_color="yellow")
            self.textbox.insert("end", "Herhangi bir QR kod tespit edilemedi.\n")

if __name__ == "__main__":
    app = App()
    app.mainloop()
