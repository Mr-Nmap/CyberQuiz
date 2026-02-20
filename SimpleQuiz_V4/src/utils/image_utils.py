"""
Image utility functions
Handles image loading, conversion, and display
"""

import base64
import io
from PIL import Image, ImageTk


def base64_to_image(base64_string):
    """
    Convert base64 string to PIL Image
    
    Args:
        base64_string: Base64 encoded image string
        
    Returns:
        PIL Image object or None if conversion fails
    """
    try:
        image_data = base64.b64decode(base64_string)
        image = Image.open(io.BytesIO(image_data))
        return image
    except Exception as e:
        print(f"Fehler beim Konvertieren von Base64 zu Image: {e}")
        return None


def image_to_photoimage(pil_image, max_width=None, max_height=None):
    """
    Convert PIL Image to Tkinter PhotoImage with optional resizing
    
    Args:
        pil_image: PIL Image object
        max_width: Maximum width (optional)
        max_height: Maximum height (optional)
        
    Returns:
        Tkinter PhotoImage object
    """
    try:
        if max_width or max_height:
            pil_image = resize_image(pil_image, max_width, max_height)
        
        return ImageTk.PhotoImage(pil_image)
    except Exception as e:
        print(f"Fehler beim Konvertieren zu PhotoImage: {e}")
        return None


def resize_image(image, max_width=None, max_height=None):
    """
    Resize image while maintaining aspect ratio
    
    Args:
        image: PIL Image object
        max_width: Maximum width
        max_height: Maximum height
        
    Returns:
        Resized PIL Image
    """
    if not max_width and not max_height:
        return image
    
    width, height = image.size
    
    # Calculate scaling factor
    scale = 1.0
    if max_width:
        scale = min(scale, max_width / width)
    if max_height:
        scale = min(scale, max_height / height)
    
    if scale < 1.0:
        new_width = int(width * scale)
        new_height = int(height * scale)
        return image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    return image
