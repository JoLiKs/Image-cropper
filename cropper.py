import os
import tkinter as tk
from tkinter import simpledialog
from PIL import Image, ImageTk

# Папка, где лежит скрипт
script_dir = os.path.dirname(os.path.abspath(__file__))
extensions = (".png", ".jpg", ".jpeg", ".webp")
images = [f for f in os.listdir(script_dir) if f.lower().endswith(extensions)]

if not images:
    raise FileNotFoundError("В папке нет изображений подходящего формата.")

class FreeSelectCropTool:
    def __init__(self, image_path):
        self.image_path = image_path
        self.img = Image.open(image_path)
        self.start_x = self.start_y = None
        self.rect = None
        self.crop_coords = None

        self.root = tk.Tk()
        self.root.title(f"Выделите область: {os.path.basename(image_path)}")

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
        self.ask_and_save()

    def ask_and_save(self):
        if not self.crop_coords:
            return

        # Запрос размеров
        width = simpledialog.askinteger("Размер", "Введите ширину конечного изображения (px):", parent=self.root, minvalue=1)
        height = simpledialog.askinteger("Размер", "Введите высоту конечного изображения (px):", parent=self.root, minvalue=1)

        if not width or not height:
            print("Размеры не указаны, обрезка отменена.")
            self.root.destroy()
            return

        cropped = self.img.crop(self.crop_coords)
        resized = cropped.resize((width, height), Image.LANCZOS)

        output_name = f"cropped_{os.path.basename(self.image_path)}"
        output_path = os.path.join(script_dir, output_name)
        resized.save(output_path)
        print(f"{self.image_path} → {output_name} ({width}x{height})")

        self.root.destroy()

# Запуск для всех изображений
for img_file in images:
    FreeSelectCropTool(os.path.join(script_dir, img_file))

print("Готово! Все выбранные области сохранены и подогнаны под указанные размеры.")
