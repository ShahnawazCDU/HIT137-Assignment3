"""
ImageProcessor Class - Handles all image processing operations using OpenCV
Demonstrates: Encapsulation, Constructor, Methods
"""

import cv2
import numpy as np


class ImageProcessor:
    """
    A class that encapsulates all image processing operations.
    Uses OpenCV for image manipulation.
    """

    def __init__(self, image):
        """
        Constructor - Initializes the ImageProcessor with an image.
        
        Args:
            image: A numpy array representing the image (BGR format from OpenCV)
        """
        self._image = image  # Encapsulation: private attribute
        self._original = image.copy() if image is not None else None

    # Property for encapsulation - controlled access to image
    @property
    def image(self):
        """Getter for the image - demonstrates encapsulation."""
        return self._image

    @image.setter
    def image(self, value):
        """Setter for the image - demonstrates encapsulation."""
        self._image = value

    def get_original(self):
        """Returns the original image before processing."""
        return self._original.copy() if self._original is not None else None

    def grayscale(self):
        """
        Convert image to grayscale (black and white).
        
        Returns:
            Grayscale image as a 3-channel BGR image for consistency
        """
        if self._image is None:
            return None
        gray = cv2.cvtColor(self._image, cv2.COLOR_BGR2GRAY)
        # Convert back to BGR for consistent display
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    def blur(self, intensity=5):
        """
        Apply Gaussian blur with adjustable intensity.
        
        Args:
            intensity: Blur kernel size (must be odd number, default 5)
            
        Returns:
            Blurred image
        """
        if self._image is None:
            return None
        # Ensure intensity is odd and at least 1
        ksize = max(1, intensity)
        if ksize % 2 == 0:
            ksize += 1
        return cv2.GaussianBlur(self._image, (ksize, ksize), 0)

    def edge_detection(self, threshold1=100, threshold2=200):
        """
        Apply Canny edge detection algorithm.
        
        Args:
            threshold1: First threshold for hysteresis procedure
            threshold2: Second threshold for hysteresis procedure
            
        Returns:
            Edge-detected image as 3-channel BGR
        """
        if self._image is None:
            return None
        gray = cv2.cvtColor(self._image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, threshold1, threshold2)
        # Convert to BGR for consistent display
        return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)

    def adjust_brightness(self, value):
        """
        Adjust image brightness.
        
        Args:
            value: Brightness adjustment value (-100 to 100)
            
        Returns:
            Brightness-adjusted image
        """
        if self._image is None:
            return None
        # Using addWeighted for smoother brightness adjustment
        hsv = cv2.cvtColor(self._image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        
        # Adjust value channel
        if value >= 0:
            lim = 255 - value
            v[v > lim] = 255
            v[v <= lim] += np.uint8(value)
        else:
            lim = abs(value)
            v[v < lim] = 0
            v[v >= lim] -= np.uint8(abs(value))
        
        final_hsv = cv2.merge((h, s, v))
        return cv2.cvtColor(final_hsv, cv2.COLOR_HSV2BGR)

    def adjust_contrast(self, value):
        """
        Adjust image contrast.
        
        Args:
            value: Contrast factor (0.5 to 3.0, where 1.0 is original)
            
        Returns:
            Contrast-adjusted image
        """
        if self._image is None:
            return None
        # Ensure value is in valid range
        alpha = max(0.1, min(3.0, value))
        return cv2.convertScaleAbs(self._image, alpha=alpha, beta=0)

    def rotate(self, angle):
        """
        Rotate image by specified angle.
        
        Args:
            angle: Rotation angle (90, 180, or 270 degrees)
            
        Returns:
            Rotated image
        """
        if self._image is None:
            return None
        if angle == 90:
            return cv2.rotate(self._image, cv2.ROTATE_90_CLOCKWISE)
        elif angle == 180:
            return cv2.rotate(self._image, cv2.ROTATE_180)
        elif angle == 270:
            return cv2.rotate(self._image, cv2.ROTATE_90_COUNTERCLOCKWISE)
        else:
            return self._image

    def flip(self, mode):
        """
        Flip image horizontally or vertically.
        
        Args:
            mode: 0 for vertical flip, 1 for horizontal flip, -1 for both
            
        Returns:
            Flipped image
        """
        if self._image is None:
            return None
        return cv2.flip(self._image, mode)

    def resize(self, scale):
        """
        Resize/scale the image.
        
        Args:
            scale: Scale factor (e.g., 0.5 for 50%, 2.0 for 200%)
            
        Returns:
            Resized image
        """
        if self._image is None:
            return None
        if scale <= 0:
            return self._image
        width = int(self._image.shape[1] * scale)
        height = int(self._image.shape[0] * scale)
        # Ensure minimum dimensions
        width = max(1, width)
        height = max(1, height)
        return cv2.resize(self._image, (width, height), interpolation=cv2.INTER_AREA)

    def get_dimensions(self):
        """
        Get image dimensions.
        
        Returns:
            Tuple of (height, width, channels) or None if no image
        """
        if self._image is None:
            return None
        return self._image.shape
