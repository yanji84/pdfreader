# PDF Reader with DeepSeek-OCR

A web-based PDF reader application that allows users to upload PDFs, search for information, and view results with highlighted text and zoomed-in snippets. Built with Streamlit and powered by DeepSeek-OCR for accurate text extraction from both text-based and scanned PDFs.

## Features

- 📄 **PDF Upload and Processing** - Support for both text-based and scanned PDFs
- 🔍 **Powerful Search** - Search across all pages with context
- 🎯 **Highlighted Results** - View search results with highlighted text
- 🔎 **Zoomed Snippets** - Zoomed-in view of relevant areas
- 📖 **Page Navigation** - Browse through the document page by page
- 🤖 **DeepSeek-OCR** - Accurate OCR using DeepSeek's vision-language model
- 💾 **Caching** - Efficient caching to avoid reprocessing

## Requirements

- Python 3.8+
- CUDA 11.8+ (optional, for GPU acceleration)
- 16GB+ RAM (recommended for model inference)
- 10GB+ disk space for model cache

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd pdfreader
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

Note: The first time you run the application, DeepSeek-OCR model will be automatically downloaded from Hugging Face (~10GB). This may take some time depending on your internet connection.

## Usage

1. Start the Streamlit application:
```bash
streamlit run app.py
```

2. Open your browser and navigate to the URL shown in the terminal (typically `http://localhost:8501`)

3. Upload a PDF file using the file uploader

4. Wait for the PDF to be processed (the DeepSeek-OCR model will extract text from all pages)

5. Search for text in the document using the search box

6. View results with:
   - Context text showing where matches were found
   - Full page view with the search term location
   - Zoomed-in snippet of the relevant area

7. Browse pages using the page slider at the bottom

## How It Works

### Architecture

The application consists of several key components:

1. **PDF Processor** (`utils/pdf_processor.py`)
   - Converts PDF pages to images using PyMuPDF
   - Extracts text using DeepSeek-OCR model
   - Handles both text-based and scanned PDFs

2. **Search Engine** (`utils/search_engine.py`)
   - Searches across all extracted text
   - Finds match positions and extracts context
   - Provides search results with metadata

3. **Image Processor** (`utils/image_processor.py`)
   - Creates highlighted versions of page images
   - Generates zoomed-in snippets
   - Handles image annotations and cropping

4. **Main Application** (`app.py`)
   - Streamlit web interface
   - File upload and management
   - Results display and navigation
   - Session state management for caching

### DeepSeek-OCR Integration

The application uses DeepSeek-OCR from Hugging Face (`deepseek-ai/DeepSeek-OCR`), which is a vision-language model specifically designed for document OCR tasks. The model:

- Processes images directly (PDF pages converted to images)
- Extracts text with high accuracy
- Handles various document layouts
- Supports multiple languages

### PDF Processing Flow

1. **Upload** - User uploads a PDF file
2. **Convert** - PDF pages are converted to high-resolution images
3. **OCR** - Each page image is processed by DeepSeek-OCR
4. **Extract** - Text is extracted and stored per page
5. **Search** - User searches across extracted text
6. **Display** - Results shown with full page and zoomed views

## Troubleshooting

### Model Download Issues

If the model fails to download or load:

1. Check your internet connection
2. Ensure you have sufficient disk space (~10GB)
3. Try downloading the model manually from Hugging Face
4. Check that you have the correct transformers version (4.46.3)

### GPU Issues

If GPU is not detected:

1. Verify CUDA installation: `nvidia-smi`
2. Check PyTorch CUDA support: `python -c "import torch; print(torch.cuda.is_available())"`
3. The app will fall back to CPU if GPU is not available (slower but functional)

### Memory Issues

If you encounter out-of-memory errors:

1. Close other applications to free up RAM
2. Process smaller PDFs (fewer pages)
3. Reduce image resolution in `pdf_processor.py`

### Performance Tips

- First run will be slower as the model is downloaded
- Subsequent runs of the same PDF will use cached results
- GPU acceleration significantly improves OCR speed
- Processing multiple pages may take time - be patient!

## Technical Details

### Dependencies

- **streamlit** - Web interface framework
- **PyMuPDF (fitz)** - PDF processing and image conversion
- **torch** - PyTorch for model inference
- **transformers** - Hugging Face transformers library
- **Pillow** - Image manipulation
- **numpy** - Numerical operations

### Model Specifications

- Model: `deepseek-ai/DeepSeek-OCR`
- Type: Vision-Language Transformer
- Size: ~10GB
- Inference: Requires significant RAM (8GB+ recommended)

## License

This project is provided as-is. Please refer to DeepSeek-OCR's license for model usage terms.

## Acknowledgments

- DeepSeek for providing the DeepSeek-OCR model
- Streamlit for the excellent web framework
- Hugging Face for model hosting

## Future Improvements

- [ ] Support for multiple PDF formats
- [ ] Export search results to various formats
- [ ] Batch processing capabilities
- [ ] Multi-language support improvements
- [ ] Advanced filtering options
- [ ] Collaborative searching
- [ ] Better bounding box detection

