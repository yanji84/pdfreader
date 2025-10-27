"""
PDF Processing Module
Handles PDF-to-image conversion and text extraction using DeepSeek-OCR
"""
import fitz  # PyMuPDF
from PIL import Image
import io
import torch
from transformers import AutoModel, AutoTokenizer
from typing import List, Tuple, Dict


class PDFProcessor:
    """Process PDFs and extract text using DeepSeek-OCR"""
    
    def __init__(self):
        """Initialize the processor and load DeepSeek-OCR model"""
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.tokenizer = None
        self._load_model()
        
    def _load_model(self):
        """Load DeepSeek-OCR model from Hugging Face"""
        model_name = 'deepseek-ai/DeepSeek-OCR'
        
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_name, 
                trust_remote_code=True
            )
            
            # Load model with appropriate settings based on available hardware
            if self.device.type == 'cuda':
                self.model = AutoModel.from_pretrained(
                    model_name,
                    _attn_implementation='flash_attention_2',
                    trust_remote_code=True,
                    use_safetensors=True
                )
                self.model = self.model.eval().cuda().to(torch.bfloat16)
            else:
                # CPU fallback
                self.model = AutoModel.from_pretrained(
                    model_name,
                    trust_remote_code=True,
                    use_safetensors=True
                )
                self.model = self.model.eval()
                
        except Exception as e:
            print(f"Error loading model: {e}")
            print("The model will be downloaded on first use. This may take some time.")
    
    def pdf_to_images(self, pdf_path: str) -> List[Image.Image]:
        """
        Convert PDF pages to PIL Images
        
        Args:
            pdf_path: Path to the PDF file or file-like object
            
        Returns:
            List of PIL Images, one per page
        """
        images = []
        doc = fitz.open(pdf_path)
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            # Render page at 2x resolution for better OCR accuracy
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            images.append(img)
        
        doc.close()
        return images
    
    def extract_text_with_ocr(self, image: Image.Image) -> str:
        """
        Extract text from an image using DeepSeek-OCR
        
        Args:
            image: PIL Image to process
            
        Returns:
            Extracted text string
        """
        if self.model is None or self.tokenizer is None:
            return ""
        
        try:
            # Convert image to bytes for processing
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='PNG')
            img_byte_arr = img_byte_arr.getvalue()
            
            # Use the model's infer method
            prompt = "<image>\n<|grounding|>Convert the document to markdown."
            output_path = 'temp_output'
            
            result = self.model.infer(
                self.tokenizer,
                prompt=prompt,
                image_file=image,
                output_path=output_path,
                base_size=1024,
                image_size=640,
                crop_mode=True,
                save_results=False,
                test_compress=True
            )
            
            return result if result else ""
            
        except Exception as e:
            print(f"Error during OCR: {e}")
            return ""
    
    def process_pdf(self, pdf_path: str) -> Dict:
        """
        Process a PDF file and extract text from all pages
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing:
                - 'pages': List of page images
                - 'texts': List of extracted text per page
                - 'num_pages': Total number of pages
        """
        # Convert PDF to images
        pages = self.pdf_to_images(pdf_path)
        
        # Extract text using OCR
        texts = []
        for page_image in pages:
            text = self.extract_text_with_ocr(page_image)
            texts.append(text)
        
        return {
            'pages': pages,
            'texts': texts,
            'num_pages': len(pages)
        }

