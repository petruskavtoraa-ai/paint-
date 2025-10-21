import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw
import os
import math

class MiniPaint:
    def __init__(self, root):
        self.root = root
        self.root.title("Мини Paint")
        self.root.geometry("800x600")
        
        # Переменные для рисования
        self.current_tool = "pencil"
        self.draw_color = "black"
        self.eraser_color = "white"
        self.line_width = 2
        self.start_x = None
        self.start_y = None
        self.previous_x = None
        self.previous_y = None
        self.is_fullscreen = False
        
        # История для кнопки "Назад"
        self.history = []
        self.max_history = 10
        
        # Размеры холста
        self.canvas_width = 600
        self.canvas_height = 500
        
        self.setup_ui()
        self.bind_events()
        
    def setup_ui(self):
        # Главный фрейм
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Верхнее меню
        self.setup_menu()
        
        # Панель инструментов
        self.setup_toolbar(main_frame)
        
        # Область с холстом и скроллбарами
        self.setup_canvas_area(main_frame)
        
        # Панель статуса
        self.setup_statusbar(main_frame)
    
    def setup_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Меню File
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_canvas)
        file_menu.add_command(label="Open", command=self.open_image)
        file_menu.add_command(label="Save as PNG", command=self.save_image)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Меню Edit
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Pencil", command=lambda: self.set_tool("pencil"))
        edit_menu.add_command(label="Eraser", command=lambda: self.set_tool("eraser"))
        edit_menu.add_command(label="Ruler", command=lambda: self.set_tool("ruler"))
        edit_menu.add_command(label="Rectangle", command=lambda: self.set_tool("rectangle"))
        edit_menu.add_separator()
        edit_menu.add_command(label="Undo", command=self.undo)
        
        # Меню Canvas
        canvas_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Canvas", menu=canvas_menu)
        canvas_menu.add_command(label="Resize Canvas", command=self.resize_canvas)
        canvas_menu.add_separator()
        canvas_menu.add_command(label="Fullscreen", command=self.toggle_fullscreen)
    
    def setup_toolbar(self, parent):
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, padx=2, pady=2)
        
        # Кнопки инструментов
        ttk.Button(toolbar, text="Pencil", command=lambda: self.set_tool("pencil")).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Eraser", command=lambda: self.set_tool("eraser")).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Ruler", command=lambda: self.set_tool("ruler")).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Rectangle", command=lambda: self.set_tool("rectangle")).pack(side=tk.LEFT, padx=2)
        
        # Выбор цвета
        ttk.Label(toolbar, text="Color:").pack(side=tk.LEFT, padx=5)
        self.color_var = tk.StringVar(value="black")
        color_combo = ttk.Combobox(toolbar, textvariable=self.color_var, 
                                  values=["black", "red", "green", "blue", "yellow", "purple", "orange", "white", "gray"],
                                  state="readonly", width=8)
        color_combo.pack(side=tk.LEFT, padx=2)
        color_combo.bind('<<ComboboxSelected>>', self.change_color)
        
        # Толщина линии
        ttk.Label(toolbar, text="Width:").pack(side=tk.LEFT, padx=5)
        self.width_var = tk.StringVar(value="2")
        width_combo = ttk.Combobox(toolbar, textvariable=self.width_var,
                                  values=["1", "2", "3", "5", "8", "10", "15", "20", "30", "50"],
                                  state="readonly", width=3)
        width_combo.pack(side=tk.LEFT, padx=2)
        width_combo.bind('<<ComboboxSelected>>', self.change_width)
        
        # Кнопка "Назад"
        ttk.Button(toolbar, text="Undo", command=self.undo).pack(side=tk.LEFT, padx=10)
        
        # Кнопка изменения размера холста
        ttk.Button(toolbar, text="Resize Canvas", command=self.resize_canvas).pack(side=tk.LEFT, padx=2)
        
        # Кнопка полноэкранного режима
        ttk.Button(toolbar, text="Fullscreen", command=self.toggle_fullscreen).pack(side=tk.LEFT, padx=2)
    
    def setup_canvas_area(self, parent):
        # Фрейм для холста со скроллбарами
        canvas_frame = ttk.Frame(parent)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Горизонтальный скроллбар
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Вертикальный скроллбар
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Холст
        self.canvas = tk.Canvas(canvas_frame, 
                               width=600,  # Фиксированный размер виджета
                               height=500,
                               bg="white",
                               xscrollcommand=h_scrollbar.set,
                               yscrollcommand=v_scrollbar.set,
                               scrollregion=(0, 0, self.canvas_width, self.canvas_height))
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Настройка скроллбаров
        h_scrollbar.config(command=self.canvas.xview)
        v_scrollbar.config(command=self.canvas.yview)
        
        # Создаем PIL изображение для рисования
        self.image = Image.new("RGB", (self.canvas_width, self.canvas_height), "white")
        self.draw = ImageDraw.Draw(self.image)
        self.photo_image = ImageTk.PhotoImage(self.image)
        self.canvas_image = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo_image)
        
        # Визуализация кисти (круг для предпросмотра)
        self.brush_preview = None
    
    def setup_statusbar(self, parent):
        statusbar = ttk.Frame(parent)
        statusbar.pack(fill=tk.X, side=tk.BOTTOM, padx=2, pady=2)
        
        self.status_var = tk.StringVar(value="Ready | Tool: Pencil")
        status_label = ttk.Label(statusbar, textvariable=self.status_var)
        status_label.pack(side=tk.LEFT)
        
        self.coord_var = tk.StringVar(value="x: 0, y: 0")
        coord_label = ttk.Label(statusbar, textvariable=self.coord_var)
        coord_label.pack(side=tk.RIGHT)
    
    def bind_events(self):
        self.canvas.bind("<Button-1>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.draw_motion)
        self.canvas.bind("<ButtonRelease-1>", self.end_draw)
        self.canvas.bind("<Motion>", self.update_coordinates)
        self.canvas.bind("<Leave>", self.hide_brush_preview)
        
        # Бинды для полноэкранного режима
        self.root.bind("<F11>", lambda e: self.toggle_fullscreen())
        self.root.bind("<Escape>", lambda e: self.exit_fullscreen() if self.is_fullscreen else None)
    
    def set_tool(self, tool):
        self.current_tool = tool
        tool_names = {
            "pencil": "Pencil",
            "eraser": "Eraser", 
            "ruler": "Ruler",
            "rectangle": "Rectangle"
        }
        self.status_var.set(f"Ready | Tool: {tool_names[tool]}")
    
    def change_color(self, event=None):
        self.draw_color = self.color_var.get()
    
    def change_width(self, event=None):
        self.line_width = int(self.width_var.get())
    
    def update_coordinates(self, event):
        # Получаем координаты относительно холста с учетом прокрутки
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        
        # Проверяем, что координаты в пределах холста
        if 0 <= x <= self.canvas_width and 0 <= y <= self.canvas_height:
            self.coord_var.set(f"x: {int(x)}, y: {int(y)}")
            
            # Показываем предпросмотр кисти для ластика
            if self.current_tool == "eraser":
                self.show_brush_preview(x, y)
        else:
            self.coord_var.set(f"x: {int(x)}, y: {int(y)} (outside)")
            self.hide_brush_preview()
    
    def show_brush_preview(self, x, y):
        # Удаляем старый предпросмотр
        if self.brush_preview:
            self.canvas.delete(self.brush_preview)
        
        # Создаем новый предпросмотр в виде круга
        brush_size = self.line_width * 3
        self.brush_preview = self.canvas.create_oval(
            x - brush_size, y - brush_size,
            x + brush_size, y + brush_size,
            outline="gray", dash=(2, 2), width=1
        )
    
    def hide_brush_preview(self, event=None):
        if self.brush_preview:
            self.canvas.delete(self.brush_preview)
            self.brush_preview = None
    
    def save_to_history(self):
        # Сохраняем текущее состояние изображения в историю
        if len(self.history) >= self.max_history:
            self.history.pop(0)
        self.history.append(self.image.copy())
    
    def draw_brush_circle(self, x, y, size, color):
        """Рисует круг кистью в указанных координатах"""
        # Проверяем, что координаты в пределах изображения
        if 0 <= x <= self.canvas_width and 0 <= y <= self.canvas_height:
            self.draw.ellipse([x - size, y - size, x + size, y + size], 
                             fill=color, outline=color)
    
    def start_draw(self, event):
        # Получаем координаты с учетом прокрутки
        self.start_x = self.canvas.canvasx(event.x)
        self.start_y = self.canvas.canvasy(event.y)
        self.previous_x = self.start_x
        self.previous_y = self.start_y
        
        # Проверяем, что клик был в пределах холста
        if (0 <= self.start_x <= self.canvas_width and 
            0 <= self.start_y <= self.canvas_height):
            
            if self.current_tool in ["pencil", "eraser"]:
                self.save_to_history()
                
                # Для ластика сразу рисуем первую точку
                if self.current_tool == "eraser":
                    brush_size = self.line_width * 1.5
                    self.draw_brush_circle(self.start_x, self.start_y, brush_size, self.eraser_color)
                    self.update_canvas()
    
    def draw_motion(self, event):
        # Получаем текущие координаты с учетом прокрутки
        current_x = self.canvas.canvasx(event.x)
        current_y = self.canvas.canvasy(event.y)
        
        # Проверяем, что координаты в пределах холста
        if not (0 <= current_x <= self.canvas_width and 0 <= current_y <= self.canvas_height):
            return
        
        if self.current_tool == "pencil":
            # Рисуем плавную линию
            if (0 <= self.previous_x <= self.canvas_width and 
                0 <= self.previous_y <= self.canvas_height):
                self.draw.line([(self.previous_x, self.previous_y), (current_x, current_y)], 
                              fill=self.draw_color, width=self.line_width)
                self.update_canvas()
            
        elif self.current_tool == "eraser":
            # Рисуем круги-кисть для ластика
            brush_size = self.line_width * 1.5
            
            # Вычисляем расстояние между точками для плавного закрашивания
            distance = math.sqrt((current_x - self.previous_x)**2 + (current_y - self.previous_y)**2)
            if distance > brush_size:
                # Интерполируем точки между предыдущей и текущей позицией
                steps = int(distance / (brush_size * 0.5))
                for i in range(steps + 1):
                    t = i / steps
                    x = self.previous_x + (current_x - self.previous_x) * t
                    y = self.previous_y + (current_y - self.previous_y) * t
                    if 0 <= x <= self.canvas_width and 0 <= y <= self.canvas_height:
                        self.draw_brush_circle(x, y, brush_size, self.eraser_color)
            else:
                self.draw_brush_circle(current_x, current_y, brush_size, self.eraser_color)
            
            self.update_canvas()
            self.show_brush_preview(current_x, current_y)
        
        self.previous_x = current_x
        self.previous_y = current_y
    
    def end_draw(self, event):
        # Получаем координаты с учетом прокрутки
        end_x = self.canvas.canvasx(event.x)
        end_y = self.canvas.canvasy(event.y)
        
        # Проверяем, что координаты в пределах холста
        if not (0 <= self.start_x <= self.canvas_width and 
                0 <= self.start_y <= self.canvas_height and
                0 <= end_x <= self.canvas_width and 
                0 <= end_y <= self.canvas_height):
            return
        
        if self.current_tool == "ruler":
            self.save_to_history()
            self.draw.line([(self.start_x, self.start_y), (end_x, end_y)], 
                          fill=self.draw_color, width=self.line_width)
            self.update_canvas()
            
        elif self.current_tool == "rectangle":
            self.save_to_history()
            self.draw.rectangle([(self.start_x, self.start_y), (end_x, end_y)], 
                               outline=self.draw_color, width=self.line_width)
            self.update_canvas()
        
        # Скрываем предпросмотр кисти после окончания рисования
        self.hide_brush_preview()
    
    def update_canvas(self):
        self.photo_image = ImageTk.PhotoImage(self.image)
        self.canvas.itemconfig(self.canvas_image, image=self.photo_image)
    
    def new_canvas(self):
        if messagebox.askyesno("New Canvas", "Create new canvas? Current work will be lost."):
            self.image = Image.new("RGB", (self.canvas_width, self.canvas_height), "white")
            self.draw = ImageDraw.Draw(self.image)
            self.update_canvas()
            self.history.clear()
    
    def open_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp")]
        )
        if file_path:
            try:
                opened_image = Image.open(file_path)
                # Конвертируем в RGB если нужно
                if opened_image.mode != "RGB":
                    opened_image = opened_image.convert("RGB")
                
                # Обновляем размеры холста под размер изображения
                self.canvas_width, self.canvas_height = opened_image.size
                self.image = opened_image
                self.draw = ImageDraw.Draw(self.image)
                
                # Обновляем область прокрутки
                self.canvas.config(scrollregion=(0, 0, self.canvas_width, self.canvas_height))
                self.update_canvas()
                self.history.clear()
                
            except Exception as e:
                messagebox.showerror("Error", f"Could not open image: {str(e)}")
    
    def save_image(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        if file_path:
            try:
                self.image.save(file_path, "PNG")
                messagebox.showinfo("Success", "Image saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save image: {str(e)}")
    
    def undo(self):
        if self.history:
            self.image = self.history.pop()
            self.draw = ImageDraw.Draw(self.image)
            self.update_canvas()
        else:
            messagebox.showinfo("Info", "No more actions to undo")
    
    def resize_canvas(self):
        def apply_resize():
            try:
                new_width = int(width_entry.get())
                new_height = int(height_entry.get())
                
                if new_width <= 0 or new_height <= 0:
                    messagebox.showerror("Error", "Dimensions must be positive numbers")
                    return
                
                # Сохраняем в историю перед изменением размера
                self.save_to_history()
                
                # Создаем новое изображение с новыми размерами
                new_image = Image.new("RGB", (new_width, new_height), "white")
                
                # Вставляем старое изображение в центр нового
                old_width, old_height = self.image.size
                paste_x = max(0, (new_width - old_width) // 2)
                paste_y = max(0, (new_height - old_height) // 2)
                new_image.paste(self.image, (paste_x, paste_y))
                
                self.image = new_image
                self.draw = ImageDraw.Draw(self.image)
                self.canvas_width = new_width
                self.canvas_height = new_height
                
                # Обновляем область прокрутки
                self.canvas.config(scrollregion=(0, 0, new_width, new_height))
                self.update_canvas()
                
                resize_window.destroy()
                
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers")
        
        # Окно для ввода новых размеров
        resize_window = tk.Toplevel(self.root)
        resize_window.title("Resize Canvas")
        resize_window.geometry("300x150")
        resize_window.transient(self.root)
        resize_window.grab_set()
        
        ttk.Label(resize_window, text="New Width:").pack(pady=5)
        width_entry = ttk.Entry(resize_window)
        width_entry.pack(pady=5)
        width_entry.insert(0, str(self.canvas_width))
        
        ttk.Label(resize_window, text="New Height:").pack(pady=5)
        height_entry = ttk.Entry(resize_window)
        height_entry.pack(pady=5)
        height_entry.insert(0, str(self.canvas_height))
        
        ttk.Button(resize_window, text="Apply", command=apply_resize).pack(pady=10)
    
    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)
        
        if self.is_fullscreen:
            # Скрываем меню для максимального пространства
            self.root.config(menu=tk.Menu(self.root))
        else:
            # Восстанавливаем интерфейс
            self.setup_menu()
    
    def exit_fullscreen(self):
        self.is_fullscreen = False
        self.root.attributes("-fullscreen", False)
        self.setup_menu()

def main():
    root = tk.Tk()
    app = MiniPaint(root)
    root.mainloop()

if __name__ == "__main__":
    main()