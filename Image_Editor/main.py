"""
Image Editor Application
========================
A complete image editing application demonstrating:
- Object-Oriented Programming (3 classes with encapsulation, constructors, methods, class interaction)
- Image Processing with OpenCV (grayscale, blur, edge detection, brightness, contrast, rotation, flip, resize)
- Tkinter GUI (menu bar, image display, control panel, status bar, file dialogs, sliders, message boxes)

Classes:
    1. ImageProcessor - Handles all image processing operations using OpenCV
    2. ImageManager - Manages image state, file I/O, and undo/redo history
    3. ImageEditorGUI - Main GUI application using Tkinter

Author: Image Editor Project
Date: 2026
"""

import tkinter as tk
from gui import ImageEditorGUI


def main():
    """Main entry point for the Image Editor application."""
    # Create the main Tkinter window
    root = tk.Tk()
    
    # Initialize the GUI application (Class Interaction with ImageManager and ImageProcessor)
    app = ImageEditorGUI(root)
    
    # Start the Tkinter event loop
    root.mainloop()


if __name__ == "__main__":
    main()
