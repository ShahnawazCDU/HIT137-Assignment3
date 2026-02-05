"""
ImageEditorGUI Class - Main GUI application using Tkinter
Demonstrates: Encapsulation, Constructor, Methods, Class Interaction
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import cv2

from image_processor import ImageProcessor
from image_manager import ImageManager

class ImageEditorGUI:
    """
    Main GUI class for the Image Editor application.
    Interacts with ImageManager and ImageProcessor classes.
    """

    def __init__(self, root):
        """
        Constructor - Initializes the GUI application.
        
        Args:
            root: The Tkinter root window
        """
        self._root = root
        self._root.title("Image Editor - OpenCV & Tkinter")
        self._root.geometry("1200x800")
        self._root.minsize(900, 600)
        
        # Initialize manager (Class Interaction)
        self._manager = ImageManager()
        
        # Store current slider values for adjustments
        self._current_brightness = 0
        self._current_contrast = 1.0
        self._current_blur = 1
        self._base_image = None  # Image before slider adjustments
        
        # Configure root grid
        self._root.grid_rowconfigure(0, weight=1)
        self._root.grid_columnconfigure(1, weight=1)
        
        # Create GUI components
        self._create_menu()
        self._create_control_panel()
        self._create_image_display()
        self._create_status_bar()
        
        # Bind keyboard shortcuts
        self._bind_shortcuts()

    def _create_menu(self):
        """Create the menu bar with File and Edit menus."""
        menubar = tk.Menu(self._root)
        
        # File Menu
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Open", command=self._open_image, accelerator="Ctrl+O")
        filemenu.add_command(label="Save", command=self._save_image, accelerator="Ctrl+S")
        filemenu.add_command(label="Save As...", command=self._save_image_as, accelerator="Ctrl+Shift+S")
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self._on_exit, accelerator="Alt+F4")
        menubar.add_cascade(label="File", menu=filemenu)
        
        # Edit Menu
        editmenu = tk.Menu(menubar, tearoff=0)
        editmenu.add_command(label="Undo", command=self._undo, accelerator="Ctrl+Z")
        editmenu.add_command(label="Redo", command=self._redo, accelerator="Ctrl+Y")
        editmenu.add_separator()
        editmenu.add_command(label="Reset to Original", command=self._reset_image)
        menubar.add_cascade(label="Edit", menu=editmenu)
        
        self._root.config(menu=menubar)

    def _create_control_panel(self):
        """Create the left control panel with all filter/effect options."""
        # Main control panel frame
        control_frame = tk.Frame(self._root, bg='#f0f0f0', width=280)
        control_frame.grid(row=0, column=0, sticky='ns', padx=5, pady=5)
        control_frame.grid_propagate(False)
        
        # Title
        title_label = tk.Label(control_frame, text="Control Panel", 
                              font=('Arial', 14, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # === Filters Section ===
        filters_frame = tk.LabelFrame(control_frame, text="Filters", 
                                      font=('Arial', 10, 'bold'), bg='#f0f0f0')
        filters_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Button(filters_frame, text="Grayscale", command=self._apply_grayscale,
                 width=20, bg='#4CAF50', fg='white').pack(pady=3)
        tk.Button(filters_frame, text="Edge Detection", command=self._apply_edge_detection,
                 width=20, bg='#2196F3', fg='white').pack(pady=3)
        
        # Blur with slider
        blur_frame = tk.Frame(filters_frame, bg='#f0f0f0')
        blur_frame.pack(fill='x', pady=5)
        tk.Label(blur_frame, text="Blur Intensity:", bg='#f0f0f0').pack()
        self._blur_slider = tk.Scale(blur_frame, from_=1, to=31, orient=tk.HORIZONTAL,
                                     command=self._on_blur_change, length=200)
        self._blur_slider.set(1)
        self._blur_slider.pack()
        tk.Button(blur_frame, text="Apply Blur", command=self._apply_blur,
                 width=20, bg='#9C27B0', fg='white').pack(pady=3)
        
        # === Adjustments Section ===
        adjust_frame = tk.LabelFrame(control_frame, text="Adjustments", 
                                     font=('Arial', 10, 'bold'), bg='#f0f0f0')
        adjust_frame.pack(fill='x', padx=10, pady=5)
        
        # Brightness slider
        tk.Label(adjust_frame, text="Brightness:", bg='#f0f0f0').pack()
        self._brightness_slider = tk.Scale(adjust_frame, from_=-100, to=100, 
                                           orient=tk.HORIZONTAL,
                                           command=self._on_brightness_change, length=200)
        self._brightness_slider.set(0)
        self._brightness_slider.pack()
        
        # Contrast slider
        tk.Label(adjust_frame, text="Contrast:", bg='#f0f0f0').pack()
        self._contrast_slider = tk.Scale(adjust_frame, from_=0.5, to=3.0, 
                                         orient=tk.HORIZONTAL, resolution=0.1,
                                         command=self._on_contrast_change, length=200)
        self._contrast_slider.set(1.0)
        self._contrast_slider.pack()
        
        tk.Button(adjust_frame, text="Apply Adjustments", command=self._apply_adjustments,
                 width=20, bg='#FF9800', fg='white').pack(pady=5)
        
        # === Transform Section ===
        transform_frame = tk.LabelFrame(control_frame, text="Transform", 
                                        font=('Arial', 10, 'bold'), bg='#f0f0f0')
        transform_frame.pack(fill='x', padx=10, pady=5)
        
        # Rotation buttons
        rotate_frame = tk.Frame(transform_frame, bg='#f0f0f0')
        rotate_frame.pack(fill='x', pady=5)
        tk.Label(rotate_frame, text="Rotate:", bg='#f0f0f0').pack()
        rotate_btn_frame = tk.Frame(rotate_frame, bg='#f0f0f0')
        rotate_btn_frame.pack()
        tk.Button(rotate_btn_frame, text="90°", command=lambda: self._rotate(90),
                 width=6).pack(side='left', padx=2)
        tk.Button(rotate_btn_frame, text="180°", command=lambda: self._rotate(180),
                 width=6).pack(side='left', padx=2)
        tk.Button(rotate_btn_frame, text="270°", command=lambda: self._rotate(270),
                 width=6).pack(side='left', padx=2)
        
        # Flip buttons
        flip_frame = tk.Frame(transform_frame, bg='#f0f0f0')
        flip_frame.pack(fill='x', pady=5)
        tk.Label(flip_frame, text="Flip:", bg='#f0f0f0').pack()
        flip_btn_frame = tk.Frame(flip_frame, bg='#f0f0f0')
        flip_btn_frame.pack()
        tk.Button(flip_btn_frame, text="Horizontal", command=lambda: self._flip(1),
                 width=10).pack(side='left', padx=2)
        tk.Button(flip_btn_frame, text="Vertical", command=lambda: self._flip(0),
                 width=10).pack(side='left', padx=2)
        
        # Resize section
        resize_frame = tk.Frame(transform_frame, bg='#f0f0f0')
        resize_frame.pack(fill='x', pady=5)
        tk.Label(resize_frame, text="Resize Scale:", bg='#f0f0f0').pack()
        self._resize_slider = tk.Scale(resize_frame, from_=0.25, to=2.0, 
                                       orient=tk.HORIZONTAL, resolution=0.25, length=200)
        self._resize_slider.set(1.0)
        self._resize_slider.pack()
        tk.Button(resize_frame, text="Apply Resize", command=self._apply_resize,
                 width=20, bg='#607D8B', fg='white').pack(pady=3)
        
        # === Actions Section ===
        actions_frame = tk.LabelFrame(control_frame, text="Actions", 
                                      font=('Arial', 10, 'bold'), bg='#f0f0f0')
        actions_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Button(actions_frame, text="Reset Sliders", command=self._reset_sliders,
                 width=20).pack(pady=3)
        tk.Button(actions_frame, text="Reset to Original", command=self._reset_image,
                 width=20, bg='#f44336', fg='white').pack(pady=3)

    def _create_image_display(self):
        """Create the main image display area with canvas."""
        # Image display frame
        display_frame = tk.Frame(self._root, bg='#333333')
        display_frame.grid(row=0, column=1, sticky='nsew', padx=5, pady=5)
        display_frame.grid_rowconfigure(0, weight=1)
        display_frame.grid_columnconfigure(0, weight=1)
        
        # Canvas for image display with scrollbars
        self._canvas = tk.Canvas(display_frame, bg='#2d2d2d', highlightthickness=0)
        
        # Scrollbars
        h_scrollbar = tk.Scrollbar(display_frame, orient='horizontal', 
                                   command=self._canvas.xview)
        v_scrollbar = tk.Scrollbar(display_frame, orient='vertical', 
                                   command=self._canvas.yview)
        
        self._canvas.configure(xscrollcommand=h_scrollbar.set, 
                              yscrollcommand=v_scrollbar.set)
        
        # Grid layout
        self._canvas.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        # Store reference to image
        self._tk_image = None
        
        # Placeholder text
        self._canvas.create_text(400, 300, text="Open an image to start editing\n(File → Open or Ctrl+O)", 
                                fill='#888888', font=('Arial', 16), tags='placeholder')

    def _create_status_bar(self):
        """Create the status bar at the bottom of the window."""
        self._status_bar = tk.Label(self._root, text="Ready - No image loaded", 
                                   bd=1, relief=tk.SUNKEN, anchor='w',
                                   bg='#e0e0e0', font=('Arial', 10))
        self._status_bar.grid(row=1, column=0, columnspan=2, sticky='ew')

    def _bind_shortcuts(self):
        """Bind keyboard shortcuts."""
        self._root.bind('<Control-o>', lambda e: self._open_image())
        self._root.bind('<Control-O>', lambda e: self._open_image())
        self._root.bind('<Control-s>', lambda e: self._save_image())
        self._root.bind('<Control-S>', lambda e: self._save_image())
        self._root.bind('<Control-Shift-s>', lambda e: self._save_image_as())
        self._root.bind('<Control-Shift-S>', lambda e: self._save_image_as())
        self._root.bind('<Control-z>', lambda e: self._undo())
        self._root.bind('<Control-Z>', lambda e: self._undo())
        self._root.bind('<Control-y>', lambda e: self._redo())
        self._root.bind('<Control-Y>', lambda e: self._redo())

    def _update_status_bar(self):
        """Update the status bar with current image information."""
        info = self._manager.get_image_info()
        if self._manager.has_image():
            status = f"File: {info['filename']} | Dimensions: {info['dimensions']} | Size: {info['size']}"
            if self._manager.can_undo():
                status += " | Undo available"
        else:
            status = "Ready - No image loaded"
        self._status_bar.config(text=status)

    def _display_image(self, image):
        """
        Display an image on the canvas.
        
        Args:
            image: OpenCV image (BGR format)
        """
        if image is None:
            return
        
        # Clear placeholder
        self._canvas.delete('placeholder')
        self._canvas.delete('all')
        
        # Convert BGR to RGB for display
        img_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Convert to PIL Image
        pil_image = Image.fromarray(img_rgb)
        
        # Resize for display if too large
        canvas_width = self._canvas.winfo_width()
        canvas_height = self._canvas.winfo_height()
        
        if canvas_width > 1 and canvas_height > 1:
            # Calculate scaling to fit in canvas while maintaining aspect ratio
            img_width, img_height = pil_image.size
            scale = min(canvas_width / img_width, canvas_height / img_height, 1.0)
            
            if scale < 1.0:
                new_width = int(img_width * scale)
                new_height = int(img_height * scale)
                display_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            else:
                display_image = pil_image
        else:
            display_image = pil_image
        
        # Convert to PhotoImage
        self._tk_image = ImageTk.PhotoImage(display_image)
        
        # Center image on canvas
        x = max(0, (self._canvas.winfo_width() - display_image.width) // 2)
        y = max(0, (self._canvas.winfo_height() - display_image.height) // 2)
        
        self._canvas.create_image(x, y, anchor='nw', image=self._tk_image)
        self._canvas.configure(scrollregion=self._canvas.bbox('all'))
        
        # Update status bar
        self._update_status_bar()

    # === File Operations ===
    def _open_image(self):
        """Open an image file using file dialog."""
        filetypes = [
            ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff"),
            ("JPEG files", "*.jpg *.jpeg"),
            ("PNG files", "*.png"),
            ("BMP files", "*.bmp"),
            ("All files", "*.*")
        ]
        
        path = filedialog.askopenfilename(
            title="Open Image",
            filetypes=filetypes
        )
        
        if path:
            image = self._manager.load(path)
            if image is not None:
                self._base_image = image.copy()
                self._reset_sliders()
                self._display_image(image)
                messagebox.showinfo("Success", f"Image loaded successfully!\n{path}")
            else:
                messagebox.showerror("Error", f"Failed to load image:\n{path}")

    def _save_image(self):
        """Save the image to the current file path."""
        if not self._manager.has_image():
            messagebox.showwarning("Warning", "No image to save!")
            return
        
        if self._manager.filepath:
            if self._manager.save():
                messagebox.showinfo("Success", "Image saved successfully!")
            else:
                messagebox.showerror("Error", "Failed to save image!")
        else:
            self._save_image_as()

    def _save_image_as(self):
        """Save the image with a new filename."""
        if not self._manager.has_image():
            messagebox.showwarning("Warning", "No image to save!")
            return
        
        filetypes = [
            ("JPEG files", "*.jpg"),
            ("PNG files", "*.png"),
            ("BMP files", "*.bmp"),
            ("All files", "*.*")
        ]
        
        path = filedialog.asksaveasfilename(
            title="Save Image As",
            defaultextension=".jpg",
            filetypes=filetypes
        )
        
        if path:
            if self._manager.save(path):
                self._update_status_bar()
                messagebox.showinfo("Success", f"Image saved successfully!\n{path}")
            else:
                messagebox.showerror("Error", "Failed to save image!")

    def _on_exit(self):
        """Handle application exit."""
        if messagebox.askokcancel("Exit", "Are you sure you want to exit?"):
            self._root.quit()

    # === Edit Operations ===
    def _undo(self):
        """Undo the last operation."""
        if not self._manager.has_image():
            return
        
        if self._manager.can_undo():
            image = self._manager.undo()
            self._base_image = image.copy()
            self._display_image(image)
        else:
            messagebox.showinfo("Info", "Nothing to undo!")

    def _redo(self):
        """Redo a previously undone operation."""
        if not self._manager.has_image():
            return
        
        if self._manager.can_redo():
            image = self._manager.redo()
            self._base_image = image.copy()
            self._display_image(image)
        else:
            messagebox.showinfo("Info", "Nothing to redo!")

    def _reset_image(self):
        """Reset image to original state."""
        if not self._manager.has_image():
            messagebox.showwarning("Warning", "No image loaded!")
            return
        
        if messagebox.askyesno("Confirm", "Reset image to original?"):
            image = self._manager.reset_to_original()
            self._base_image = image.copy()
            self._reset_sliders()
            self._display_image(image)

    # === Filter Operations ===
    def _check_image_loaded(self):
        """Check if an image is loaded and show warning if not."""
        if not self._manager.has_image():
            messagebox.showwarning("Warning", "Please open an image first!")
            return False
        return True

    def _apply_grayscale(self):
        """Apply grayscale filter."""
        if not self._check_image_loaded():
            return
        
        processor = ImageProcessor(self._manager.image)
        self._manager.image = processor.grayscale()
        self._manager.save_state()
        self._base_image = self._manager.image.copy()
        self._display_image(self._manager.image)

    def _apply_edge_detection(self):
        """Apply edge detection filter."""
        if not self._check_image_loaded():
            return
        
        processor = ImageProcessor(self._manager.image)
        self._manager.image = processor.edge_detection()
        self._manager.save_state()
        self._base_image = self._manager.image.copy()
        self._display_image(self._manager.image)

    def _on_blur_change(self, value):
        """Handle blur slider change (preview only)."""
        self._current_blur = int(float(value))

    def _apply_blur(self):
        """Apply blur effect with current slider value."""
        if not self._check_image_loaded():
            return
        
        intensity = self._blur_slider.get()
        # Ensure odd kernel size
        if intensity % 2 == 0:
            intensity += 1
        
        processor = ImageProcessor(self._manager.image)
        self._manager.image = processor.blur(intensity)
        self._manager.save_state()
        self._base_image = self._manager.image.copy()
        self._blur_slider.set(1)
        self._display_image(self._manager.image)

    # === Adjustment Operations ===
    def _on_brightness_change(self, value):
        """Handle brightness slider change (live preview)."""
        if not self._manager.has_image() or self._base_image is None:
            return
        
        self._current_brightness = int(float(value))
        self._preview_adjustments()

    def _on_contrast_change(self, value):
        """Handle contrast slider change (live preview)."""
        if not self._manager.has_image() or self._base_image is None:
            return
        
        self._current_contrast = float(value)
        self._preview_adjustments()

    def _preview_adjustments(self):
        """Preview brightness and contrast adjustments."""
        if self._base_image is None:
            return
        
        # Apply adjustments to base image
        processor = ImageProcessor(self._base_image.copy())
        adjusted = processor.adjust_brightness(self._current_brightness)
        
        processor2 = ImageProcessor(adjusted)
        adjusted = processor2.adjust_contrast(self._current_contrast)
        
        # Display preview without saving state
        self._manager.image = adjusted
        self._display_image(adjusted)

    def _apply_adjustments(self):
        """Apply and save brightness/contrast adjustments."""
        if not self._check_image_loaded():
            return
        
        self._manager.save_state()
        self._base_image = self._manager.image.copy()
        self._brightness_slider.set(0)
        self._contrast_slider.set(1.0)
        self._current_brightness = 0
        self._current_contrast = 1.0
        messagebox.showinfo("Success", "Adjustments applied!")

    # === Transform Operations ===
    def _rotate(self, angle):
        """Rotate image by specified angle."""
        if not self._check_image_loaded():
            return
        
        processor = ImageProcessor(self._manager.image)
        self._manager.image = processor.rotate(angle)
        self._manager.save_state()
        self._base_image = self._manager.image.copy()
        self._display_image(self._manager.image)

    def _flip(self, mode):
        """Flip image (0=vertical, 1=horizontal)."""
        if not self._check_image_loaded():
            return
        
        processor = ImageProcessor(self._manager.image)
        self._manager.image = processor.flip(mode)
        self._manager.save_state()
        self._base_image = self._manager.image.copy()
        self._display_image(self._manager.image)

    def _apply_resize(self):
        """Apply resize with current slider value."""
        if not self._check_image_loaded():
            return
        
        scale = self._resize_slider.get()
        
        processor = ImageProcessor(self._manager.image)
        self._manager.image = processor.resize(scale)
        self._manager.save_state()
        self._base_image = self._manager.image.copy()
        self._resize_slider.set(1.0)
        self._display_image(self._manager.image)
        messagebox.showinfo("Success", f"Image resized to {int(scale * 100)}%")

    def _reset_sliders(self):
        """Reset all sliders to default values."""
        self._brightness_slider.set(0)
        self._contrast_slider.set(1.0)
        self._blur_slider.set(1)
        self._resize_slider.set(1.0)
        self._current_brightness = 0
        self._current_contrast = 1.0
        self._current_blur = 1
