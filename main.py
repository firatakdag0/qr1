import customtkinter as ctk

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PDF QR Kod Okuyucu")
        self.geometry("600x400")

        self.label = ctk.CTkLabel(self, text="PDF QR Kod Okuyucuya Hoş Geldiniz", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.pack(pady=20)

        self.button = ctk.CTkButton(self, text="PDF Seç ve Tara", command=self.select_pdf)
        self.button.pack(pady=20)

    def select_pdf(self):
        print("PDF seçme işlemi buraya eklenecek...")

if __name__ == "__main__":
    app = App()
    app.mainloop()
