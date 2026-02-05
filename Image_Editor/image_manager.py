"""
ImageManager Class - Manages image loading, saving, and history (undo/redo)
Demonstrates: Encapsulation, Constructor, Methods, Class Interaction
"""
import cv2
import os

class ImageManager:
    """
    A class that manages image state, file operations, and edit history.
    Provides undo/redo functionality and file I/O operations.
    """

    def __init__(self):
        """
        Constructor - Initializes the ImageManager with empty state.
        """
        self._image = None  # Encapsulation: private attribute
        self._original_image = None  # Store original for reference
        self._history = []  # Undo stack
        self._future = []   # Redo stack
        self._filepath = None  # Current file path
        self._filename = None  # Current filename
        self._max_history = 20  # Limit history to prevent memory issues

    # Properties for encapsulation
    @property
    def image(self):
        """Getter for current image."""
        return self._image

    @image.setter
    def image(self, value):
        """Setter for current image."""
        self._image = value

    @property
    def filepath(self):
        """Getter for current file path."""
        return self._filepath

    @property
    def filename(self):
        """Getter for current filename."""
        return self._filename

    @property
    def original_image(self):
        """Getter for original image."""
        return self._original_image.copy() if self._original_image is not None else None

    def load(self, path):
        """
        Load an image from file.
        
        Args:
            path: File path to the image
            
        Returns:
            Loaded image or None if loading failed
        """
        if not os.path.exists(path):
            return None
        
        self._image = cv2.imread(path)
        if self._image is None:
            return None
        
        self._original_image = self._image.copy()
        self._filepath = path
        self._filename = os.path.basename(path)
        self._history = [self._image.copy()]
        self._future.clear()
        
        return self._image

    def save(self, path=None):
        """
        Save current image to file.
        
        Args:
            path: File path to save to (uses original path if None)
            
        Returns:
            True if successful, False otherwise
        """
        if self._image is None:
            return False
        
        save_path = path if path else self._filepath
        if save_path is None:
            return False
        
        try:
            success = cv2.imwrite(save_path, self._image)
            if success and path:
                self._filepath = path
                self._filename = os.path.basename(path)
            return success
        except Exception:
            return False

    def save_state(self):
        """
        Save current state to history for undo functionality.
        """
        if self._image is None:
            return
        
        # Limit history size to prevent memory issues
        if len(self._history) >= self._max_history:
            self._history.pop(0)
        
        self._history.append(self._image.copy())
        self._future.clear()

    def undo(self):
        """
        Undo the last operation.
        
        Returns:
            Previous image state or current if no history
        """
        if len(self._history) > 1:
            self._future.append(self._history.pop())
            self._image = self._history[-1].copy()
        return self._image

    def redo(self):
        """
        Redo a previously undone operation.
        
        Returns:
            Next image state or current if no future states
        """
        if self._future:
            self._image = self._future.pop()
            self._history.append(self._image.copy())
        return self._image

    def can_undo(self):
        """Check if undo is available."""
        return len(self._history) > 1

    def can_redo(self):
        """Check if redo is available."""
        return len(self._future) > 0

    def reset_to_original(self):
        """
        Reset image to original loaded state.
        
        Returns:
            Original image or None
        """
        if self._original_image is not None:
            self._image = self._original_image.copy()
            self.save_state()
        return self._image

    def get_image_info(self):
        """
        Get information about the current image.
        
        Returns:
            Dictionary with image information
        """
        if self._image is None:
            return {
                'filename': 'No image loaded',
                'dimensions': 'N/A',
                'size': 'N/A',
                'filepath': None
            }
        
        height, width = self._image.shape[:2]
        channels = self._image.shape[2] if len(self._image.shape) > 2 else 1
        
        # Calculate file size if file exists
        file_size = 'N/A'
        if self._filepath and os.path.exists(self._filepath):
            size_bytes = os.path.getsize(self._filepath)
            if size_bytes < 1024:
                file_size = f"{size_bytes} B"
            elif size_bytes < 1024 * 1024:
                file_size = f"{size_bytes / 1024:.1f} KB"
            else:
                file_size = f"{size_bytes / (1024 * 1024):.1f} MB"
        
        return {
            'filename': self._filename or 'Untitled',
            'dimensions': f"{width} x {height}",
            'channels': channels,
            'size': file_size,
            'filepath': self._filepath
        }

    def has_image(self):
        """Check if an image is currently loaded."""
        return self._image is not None

    def clear(self):
        """Clear all image data and history."""
        self._image = None
        self._original_image = None
        self._history.clear()
        self._future.clear()
        self._filepath = None
        self._filename = None
