import threading
import base64  # Додано для роботи з зображеннями
import io  # Додано для роботи з бінарними даними
import os  # Додано для роботи з шляхами файлів
from socket import *
from customtkinter import *
from tkinter import filedialog  # Додано для вибору файлів
from PIL import Image  # Додано для роботи з зображеннями

class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('400x300')
        self.label = None
        self.entry = None
        
        # Додано - словник доступних тем з кольорами
        self.themes = {
            'Темна': {
                'app_mode': 'dark',
                'menu_bg': 'dodger blue',
                'chat_bg': '#2B2B2B',
                'message_bg': '#3E3E3E',
                'text_color': 'white',
                'button_color': '#1F6AA5',
                'button_hover': '#2980b9',
                'entry_bg': '#404040'
            },
            'Світла': {
                'app_mode': 'light',
                'menu_bg': 'light blue',
                'chat_bg': '#F0F0F0',
                'message_bg': '#D9D9D9',
                'text_color': 'black',
                'button_color': '#6BA5D7',
                'button_hover': '#89CFF0',
                'entry_bg': '#FFFFFF'
            },
            'Зелена': {  # Додано - нова тема
                'app_mode': 'dark',
                'menu_bg': '#2E8B57',  # SeaGreen
                'chat_bg': '#1E3B2C',
                'message_bg': '#305D42',
                'text_color': '#E0F0E0',
                'button_color': '#3CB371',  # MediumSeaGreen
                'button_hover': '#66CDAA',  # MediumAquamarine
                'entry_bg': '#2F4F4F'  # DarkSlateGray
            },
            'Фіолетова': {  # Додано - нова тема
                'app_mode': 'dark',
                'menu_bg': '#8A2BE2',  # BlueViolet
                'chat_bg': '#2D1B40',
                'message_bg': '#483D8B',  # DarkSlateBlue
                'text_color': '#E6E6FA',  # Lavender
                'button_color': '#9370DB',  # MediumPurple
                'button_hover': '#BA55D3',  # MediumOrchid
                'entry_bg': '#4B0082'  # Indigo
            },
            'Бежева': {  # Додано - нова тема
                'app_mode': 'light',
                'menu_bg': '#DEB887',  # BurlyWood
                'chat_bg': '#F5F5DC',  # Beige
                'message_bg': '#D2B48C',  # Tan
                'text_color': '#8B4513',  # SaddleBrown
                'button_color': '#CD853F',  # Peru
                'button_hover': '#F4A460',  # SandyBrown
                'entry_bg': '#FFF8DC'  # Cornsilk
            },
            'Синя': {  # Додано - нова тема
                'app_mode': 'light',
                'menu_bg': '#4682B4',  # SteelBlue
                'chat_bg': '#E6F3FF',
                'message_bg': '#B0C4DE',  # LightSteelBlue
                'text_color': '#000080',  # Navy
                'button_color': '#1E90FF',  # DodgerBlue
                'button_hover': '#00BFFF',  # DeepSkyBlue
                'entry_bg': '#F0F8FF'  # AliceBlue
            }
        }
        
        # Додано - поточна активна тема (за замовчуванням 'Світла')
        self.current_theme = 'Світла'

        self.menu_frame = CTkFrame(self, fg_color=self.themes[self.current_theme]['menu_bg'], width=30, height=300)
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0, y=0)
        self.is_show_menu = False
        self.speed_animate_menu = -5
        
        #кнопка
        self.btn = CTkButton(self, text='▶️', command=self.toggle_show_menu, width=30)
        self.btn.place(x=0, y=0)
        
        # Додано - оновлено опцію вибору теми з більшою кількістю варіантів
        self.label_theme = CTkOptionMenu(
            self.menu_frame, 
            values=list(self.themes.keys()), 
            command=self.change_theme
        )
        self.label_theme.pack(side='bottom', pady=20)
        
        # Додано - встановлення початкового значення теми в опції вибору
        self.label_theme.set(self.current_theme)
        
        self.chat_field = CTkScrollableFrame(self)
        self.chat_field.place(x=0, y=0)

        self.message_input = CTkEntry(self, placeholder_text='Введіть повідомлення:')
        self.message_input.place(x=0, y=250)
        self.send_button = CTkButton(self, text='▶', width=40, height=30, command=self.send_message)
        self.send_button.place(x=200, y=250)
        self.open_img_button = CTkButton(self, text='📂', width=40, height=30, command=self.open_image)
        self.open_img_button.place(x=0, y=0)  # Точні координати будуть оновлені в функції adaptive_ui
        self.username = 'Користувач'

        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('localhost', 8080))
            hello = f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!\n"
            self.sock.send(hello.encode('utf-8'))
            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception as e:
            self.add_message(f"Не вдалося підключитися до сервера: {e}")

        # Додано - застосовуємо початкову тему до всіх елементів
        self.apply_theme(self.current_theme)
        
        self.adaptive_ui()

    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.speed_animate_menu *= -1
            self.btn.configure(text='▶️')
            self.show_menu()
        else:
            self.is_show_menu = True
            self.speed_animate_menu *= -1
            self.btn.configure(text='◀️')
            self.show_menu()
            # setting menu widgets
            self.label = CTkLabel(self.menu_frame, text='Імʼя')
            self.label.pack(pady=30)
            self.entry = CTkEntry(self.menu_frame)
            self.entry.pack()
            self.save_btn = CTkButton(self.menu_frame, text='Зберегти', command=self.save_username)
            self.save_btn.pack(pady=10)
            
            # Додано - застосування стилів теми до нових елементів меню
            theme_config = self.themes[self.current_theme]
            if hasattr(self, 'label') and self.label:
                self.label.configure(text_color=theme_config['text_color'])
            if hasattr(self, 'entry') and self.entry:
                self.entry.configure(fg_color=theme_config['entry_bg'])
            if hasattr(self, 'save_btn') and self.save_btn:
                self.save_btn.configure(
                    fg_color=theme_config['button_color'],
                    hover_color=theme_config['button_hover']
                )
                
    def save_username(self):
        if self.entry and self.entry.get().strip():
            self.username = self.entry.get().strip()
            self.add_message(f"Ваше ім'я змінено на: {self.username}")

    def show_menu(self):
        self.menu_frame.configure(width=self.menu_frame.winfo_width() + self.speed_animate_menu)
        if not self.menu_frame.winfo_width() >= 200 and self.is_show_menu:
            self.after(10, self.show_menu)
        elif self.menu_frame.winfo_width() >= 40 and not self.is_show_menu:
            self.after(10, self.show_menu)
            if hasattr(self, 'label') and self.label:
                self.label.destroy()
            if hasattr(self, 'entry') and self.entry:
                self.entry.destroy()
            if hasattr(self, 'save_btn') and self.save_btn:
                self.save_btn.destroy()

    # Додано - повністю оновлена функція зміни теми
    def change_theme(self, value):
        self.current_theme = value
        self.apply_theme(value)
        
    # Додано - нова функція для застосування параметрів теми до всіх елементів
    def apply_theme(self, theme_name):
        if theme_name not in self.themes:
            return
            
        theme_config = self.themes[theme_name]
        
        # Застосовуємо режим теми (темний/світлий)
        set_appearance_mode(theme_config['app_mode'])
        
        # Застосовуємо колір до меню
        self.menu_frame.configure(fg_color=theme_config['menu_bg'])
        
        # Застосовуємо колір до кнопок
        self.btn.configure(
            fg_color=theme_config['button_color'],
            hover_color=theme_config['button_hover']
        )
        self.send_button.configure(
            fg_color=theme_config['button_color'],
            hover_color=theme_config['button_hover']
        )
        self.open_img_button.configure(
            fg_color=theme_config['button_color'],
            hover_color=theme_config['button_hover']
        )
        
        # Застосовуємо колір до поля вводу
        self.message_input.configure(fg_color=theme_config['entry_bg'])
        
        # Застосовуємо колір до фону чату
        self.chat_field.configure(fg_color=theme_config['chat_bg'])
        
        # Оновлюємо існуючі повідомлення в чаті
        for child in self.chat_field.winfo_children():
            if isinstance(child, CTkFrame):
                child.configure(fg_color=theme_config['message_bg'])
                
                # Оновлюємо текст повідомлень
                for label in child.winfo_children():
                    if isinstance(label, CTkLabel):
                        label.configure(text_color=theme_config['text_color'])
        
        # Оновлюємо елементи меню, якщо вони існують
        if hasattr(self, 'label') and self.label:
            self.label.configure(text_color=theme_config['text_color'])
        if hasattr(self, 'entry') and self.entry:
            self.entry.configure(fg_color=theme_config['entry_bg'])
        if hasattr(self, 'save_btn') and self.save_btn:
            self.save_btn.configure(
                fg_color=theme_config['button_color'],
                hover_color=theme_config['button_hover']
            )

    def adaptive_ui(self):
        self.menu_frame.configure(height=self.winfo_height())
        self.chat_field.place(x=self.menu_frame.winfo_width())
        self.chat_field.configure(width=self.winfo_width() - self.menu_frame.winfo_width() - 20,
                                  height=self.winfo_height() - 40)
        self.send_button.place(x=self.winfo_width() - 100, y=self.winfo_height() - 40)
        self.open_img_button.place(x=self.winfo_width() - 50, y=self.winfo_height() - 40)
        self.message_input.place(x=self.menu_frame.winfo_width(), y=self.send_button.winfo_y())
        self.message_input.configure(
            width=self.winfo_width() - self.menu_frame.winfo_width() - 110)

        self.after(50, self.adaptive_ui)

    # Оновлено - функція додавання повідомлень тепер враховує поточну тему
    def add_message(self, message, img=None):
        theme_config = self.themes[self.current_theme]
        message_frame = CTkFrame(self.chat_field, fg_color=theme_config['message_bg'])
        message_frame.pack(pady=5, anchor='w')
        wrapleng_size = self.winfo_width() - self.menu_frame.winfo_width() - 40

        if not img:
            CTkLabel(message_frame, text=message, wraplength=wrapleng_size,
                     text_color=theme_config['text_color'], justify='left').pack(padx=10, pady=5)
        else:
            CTkLabel(message_frame, text=message, wraplength=wrapleng_size,
                     text_color=theme_config['text_color'], image=img, compound='top',
                     justify='left').pack(padx=10, pady=5)

    def send_message(self):
        message = self.message_input.get()
        if message:
            data = f"TEXT@{self.username}@{message}\n"
            try:
                self.sock.sendall(data.encode())
                self.add_message(f"{self.username}: {message}")
            except Exception as e:
                self.add_message(f"Помилка надсилання: {e}")
        self.message_input.delete(0, END)

    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    # Підключення закрито
                    self.add_message("[SYSTEM] Підключення до сервера втрачено")
                    break
                buffer += chunk.decode('utf-8', errors='ignore')  # Додано параметр errors='ignore'

                # Обробка отриманих даних
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except Exception as e:
                self.add_message(f"[SYSTEM] Помилка отримання: {e}")
                break
        # Закриття з'єднання
        self.sock.close()


    def handle_line(self, line):
        if not line:
            return
        parts = line.split("@", 3)
        if len(parts) < 2:
            self.add_message(line)
            return

        msg_type = parts[0]

        if msg_type == "TEXT":
            if len(parts) >= 3:
                author = parts[1]
                message = parts[2]
                # Перевіряємо чи це не наше власне повідомлення
                if author != self.username:
                    self.add_message(f"{author}: {message}")
        elif msg_type == "IMAGE":
            if len(parts) >= 4:
                author = parts[1]
                filename = parts[2]
                b64_img = parts[3]
                try:
                    img_data = base64.b64decode(b64_img)
                    pil_img = Image.open(io.BytesIO(img_data))
                    ctk_img = CTkImage(pil_img, size=(300, 300))
                    self.add_message(f"{author} надіслав(ла) зображення: {filename}", img=ctk_img)
                except Exception as e:
                    self.add_message(f"Помилка відображення зображення: {e}")
        else:
            self.add_message(line)

    def open_image(self):
        file_name = filedialog.askopenfilename(
            filetypes=[("Зображення", "*.jpg *.jpeg *.png *.gif *.bmp")])  # Додано фільтр типів файлів
        if not file_name:
            return
        try:
            # Відкриття та масштабування зображення перед відправкою
            pil_img = Image.open(file_name)
            # Обмежуємо максимальний розмір для відправки
            max_size = (800, 800)
            pil_img.thumbnail(max_size, Image.Resampling.LANCZOS)

            # Збереження у буфер для отримання даних
            img_buffer = io.BytesIO()
            pil_img.save(img_buffer, format=pil_img.format if pil_img.format else 'PNG')
            img_buffer.seek(0)
            raw = img_buffer.read()

            b64_data = base64.b64encode(raw).decode()
            short_name = os.path.basename(file_name)
            data = f"IMAGE@{self.username}@{short_name}@{b64_data}\n"
            self.sock.sendall(data.encode())

            # Створюємо зображення для відображення в інтерфейсі
            ctk_img = CTkImage(pil_img, size=(300, 300))
            self.add_message(f"{self.username} надіслав(ла) зображення: {short_name}", img=ctk_img)
        except Exception as e:
            self.add_message(f"Не вдалося надіслати зображення: {e}")

win = MainWindow()
win.mainloop()
