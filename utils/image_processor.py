"""
Image Processing Module
Handles image manipulation, highlighting, and cropping for search results
"""
from PIL import Image, ImageDraw, ImageFont
from typing import Tuple, List
import math


class ImageProcessor:
    """Process images for highlighting and creating zoomed-in snippets"""
    
    def __init__(self):
        """Initialize image processor"""
        try:
            # Try to load a nice font, fall back to default if not available
            self.font = ImageFont.truetype("arial.ttf", 16)
        except:
            try:
                self.font = ImageFont.truetype("LiberationSans-Regular.ttf", 16)
            except:
                self.font = ImageFont.load_default()
    
    def highlight_text_regions(self, image: Image.Image, positions: List[Tuple[int, int, int, int]], 
                              color: str = "yellow", opacity: int = 100) -> Image.Image:
        """
        Highlight rectangular regions on an image
        
        Args:
            image: PIL Image to annotate
            positions: List of (x1, y1, x2, y2) tuples for bounding boxes
            color: Color for highlighting (yellow, red, blue, etc.)
            opacity: Opacity level (0-255)
            
        Returns:
            Annotated PIL Image
        """
        # Create a copy to avoid modifying original
        annotated = image.copy()
        draw = ImageDraw.Draw(annotated, "RGBA")
        
        color_map = {
            "yellow": (255, 255, 0, opacity),
            "red": (255, 0, 0, opacity),
            "blue": (0, 0, 255, opacity),
            "green": (0, 255, 0, opacity)
        }
        
        highlight_color = color_map.get(color, (255, 255, 0, opacity))
        
        # Draw rectangles for each position
        for x1, y1, x2, y2 in positions:
            # Draw a filled rectangle with some transparency
            draw.rectangle([x1, y1, x2, y2], fill=highlight_color, outline=(255, 0, 0, 255), width=2)
        
        return annotated
    
    def create_zoomed_snippet(self, image: Image.Image, position: Tuple[int, int, int, int],
                             zoom_factor: float = 3.0, padding: int = 20) -> Image.Image:
        """
        Create a zoomed-in snippet around a specific region
        
        Args:
            image: Source image
            position: (x1, y1, x2, y2) bounding box in the original image
            zoom_factor: How much to zoom (e.g., 3.0 = 3x zoom)
            padding: Extra padding around the region
            
        Returns:
            Cropped and potentially zoomed image
        """
        x1, y1, x2, y2 = position
        
        # Add padding to the region
        padded_x1 = max(0, x1 - padding)
        padded_y1 = max(0, y1 - padding)
        padded_x2 = min(image.width, x2 + padding)
        padded_y2 = min(image.height, y2 + padding)
        
        # Crop the region
        cropped = image.crop((padded_x1, padded_y1, padded_x2, padded_y2))
        
        # Calculate zoomed dimensions
        orig_width = padded_x2 - padded_x1
        orig_height = padded_y2 - padded_y1
        new_width = int(orig_width * zoom_factor)
        new_height = int(orig_height * zoom_factor)
        
        # Resize to zoom
        zoomed = cropped.resize((new_width, new_height), Image.LANCZOS)
        
        return zoomed
    
    def create_physical_snippet_simple(self, image: Image.Image, bbox: Tuple[int, int, int, int],
                                     padding: int = 50) -> Image.Image:
        """
        Create a simpler cropped snippet (without zoom) with padding
        
        Args:
            image: Source image
            bbox: (x1, y1, x2, y2) bounding box
            padding: Padding around the bbox
            
        Returns:
            Cropped image with padding
        """
        x1, y1, x2, y2 = bbox
        
        # Add padding
        crop_x1 = max(0, x1 - padding)
        crop_y1 = max(0, y1 - padding)
        crop_x2 = min(image.width, x2 + padding)
        crop_y2 = min(image.height, y2 + padding)
        
        return image.crop((crop_x1, crop_y1, crop_x2, crop_y2))
    
    def add_label(self, image: Image.Image, label: str, position: str = "top-left",
                 bg_color: Tuple[int, int, int] = (0, 0, 0),
                 text_color: Tuple[int, int, int] = (255, 255, 255)) -> Image.Image:
        """
        Add a text label to an image
        
        Args:
            image: Image to annotate
            label: Text to display
            position: Position of label (top-left, top-right, bottom-left, bottom-right)
            bg_color: Background color RGB tuple
            text_color: Text color RGB tuple
            
        Returns:
            Annotated image
        """
        annotated = image.copy()
        draw = ImageDraw.Draw(annotated)
        
        # Get text dimensions
        bbox = draw.textbbox((0, 0), label, font=self.font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Determine position
        padding = 10
        if position == "top-left":
            x, y = padding, padding
        elif position == "top-right":
            x, y = image.width - text_width - padding, padding
        elif position == "bottom-left":
            x, y = padding, image.height - text_height - padding
        else:  # bottom-right
            x, y = image.width - text_width - padding, image.height - text_height - padding
        
        # Draw background rectangle
        draw.rectangle(
            [x - 5, y - 5, x + text_width + 5, y + text_height + 5],
            fill=bg_color
        )
        
        # Draw text
        draw.text((x, y), label, fill=text_color, font=self.font)
        
        return annotated
    
    def estimate_text_regions(self, page_width: int, page_height: int, 
                             text_positions: List[int], text: str) -> List[Tuple[int, int, int, int]]:
        """
        Estimate bounding boxes for text based on character positions
        
        Note: This is a simplified estimation. For more accurate results,
        OCR should provide actual bounding boxes.
        
        Args:
            page_width: Width of the page
            page_height: Height of the page
            text_positions: Character positions in the text
            text: Full text string
            
        Returns:
            List of estimated (x1, y1, x2, y2) bounding boxes
        """
        # This is a simplified approach
        # In a real implementation, OCR should provide bounding boxes
        boxes = []
        
        # Estimate character width and line height
        avg_char_width = page_width / 80  # Rough estimate
        line_height = page_height / 50  # Rough estimate
        
        for pos in text_positions:
            # Find the line number
            line_num = text[:pos].count('\n')
            char_in_line = pos - text[:pos].rfind('\n')
            
            # Estimate bounding box
            x1 = int(char_in_line * avg_char_width)
            y1 = int(line_num * line_height)
            x2 = int((char_in_line + len(text[pos:pos+50].split()[0] if text[pos:pos+50].split() else 'text')) * avg_char_width)
            y2 = int(y1 + line_height)
            
            boxes.append((max(0, x1), max(0, y1), min(page_width, x2), min(page_height, y2)))
        
        return boxes

