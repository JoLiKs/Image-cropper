import os
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

script_dir = os.path.dirname(os.path.abspath(__file__))
extensions = (".png", ".jpg", ".jpeg", ".webp")
images = [f for f in os.listdir(script_dir) if f.lower().endswith(extensions)]

if not images:
    raise FileNotFoundError("В папке нет изображений подходящего формата.")

class CropTool:
    def __init__(self, image_path):
        self.image_path = image_path
        self.img = Image.open(image_path)
        self.start_x = self.start_y = None
        self.rect = None
        self.crop_coords = None

        self.root = tk.Tk()
        self.root.title(f"Обрезка: {os.path.basename(image_path)}")

        # Панель управления
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill="x", pady=5)

        ttk.Label(control_frame, text="Ширина:").pack(side="left")
        self.width_entry = ttk.Entry(control_frame, width=6)
        self.width_entry.pack(side="left", padx=2)

        ttk.Label(control_frame, text="Высота:").pack(side="left")
        self.height_entry = ttk.Entry(control_frame, width=6)
        self.height_entry.pack(side="left", padx=2)

        ttk.Label(control_frame, text="Качество (1-100):").pack(side="left")
        self.quality_entry = ttk.Entry(control_frame, width=4)
        self.quality_entry.insert(0, "85")  # по умолчанию
        self.quality_entry.pack(side="left", padx=2)

        ttk.Button(control_frame, text="Сохранить", command=self.save_original_quality).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Сохранить сжато", command=self.save_compressed).pack(side="left", padx=5)

        # Канвас с изображением
        self.tk_img = ImageTk.PhotoImage(self.img)
        self.canvas = tk.Canvas(self.root, width=self.img.width, height=self.img.height, cursor="cross")
        self.canvas.pack()
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_img)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

        self.root.mainloop()

    def on_press(self, event):
        self.start_x, self.start_y = event.x, event.y
        if self.rect:
            self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(self.start_x, self.start_y, self.start_x, self.start_y, outline="red", width=2)

    def on_drag(self, event):
        self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)

    def on_release(self, event):
        end_x, end_y = event.x, event.y
        self.crop_coords = (min(self.start_x, end_x), min(self.start_y, end_y),
                            max(self.start_x, end_x), max(self.start_y, end_y))

    def process_crop(self):
        if not self.crop_coords:
            return None
        cropped = self.img.crop(self.crop_coords)

        # Если указаны размеры — масштабируем
        try:
            w = int(self.width_entry.get())
            h = int(self.height_entry.get())
            if w > 0 and h > 0:
                cropped = cropped.resize((w, h), Image.LANCZOS)
        except ValueError:
            pass  # если размеры не заданы, оставляем как есть

        return cropped

    def save_original_quality(self):
        cropped = self.process_crop()
        if cropped:
            output_name = f"cropped_{os.path.basename(self.image_path)}"
            cropped.save(os.path.join(script_dir, output_name))
            print(f"{self.image_path} → {output_name}")
            self.root.destroy()

    def save_compressed(self):
        cropped = self.process_crop()
        if cropped:
            try:
                quality = int(self.quality_entry.get())
            except ValueError:
                quality = 85
            output_name = f"cropped_{os.path.basename(self.image_path)}"
            ext = os.path.splitext(output_name)[1].lower()
            if ext in [".jpg", ".jpeg"]:
                cropped.save(os.path.join(script_dir, output_name), quality=quality, optimize=True)
            else:
                cropped.save(os.path.join(script_dir, output_name), quality=quality, optimize=True, format="WEBP")
            print(f"{self.image_path} → {output_name} (сжато)")
            self.root.destroy()

# Запуск для всех изображений
for img_file in images:
    CropTool(os.path.join(script_dir, img_file))

print("Готово! Все выбранные области сохранены.")
