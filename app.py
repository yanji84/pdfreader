"""
PDF Reader with OCR and Search
Main Streamlit application
"""
import streamlit as st
import os
import tempfile
from utils.pdf_processor import PDFProcessor
from utils.search_engine import SearchEngine
from utils.image_processor import ImageProcessor


# Page configuration
st.set_page_config(
    page_title="PDF Reader with OCR",
    page_icon="📄",
    layout="wide"
)

# Initialize session state
if 'pdf_processed' not in st.session_state:
    st.session_state.pdf_processed = False
if 'processor' not in st.session_state:
    st.session_state.processor = None
if 'search_engine' not in st.session_state:
    st.session_state.search_engine = None
if 'image_processor' not in st.session_state:
    st.session_state.image_processor = ImageProcessor()
if 'pages_data' not in st.session_state:
    st.session_state.pages_data = None


def main():
    """Main application logic"""
    st.title("📄 PDF Reader with DeepSeek-OCR")
    st.markdown("Upload a PDF, search for text, and view results with highlighted snippets")
    
    # File upload section
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=['pdf'],
        help="Upload a PDF file (text-based or scanned)"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(uploaded_file.read())
            tmp_path = tmp_file.name
            
        # Initialize processor if not already done
        if st.session_state.processor is None:
            with st.spinner("Loading DeepSeek-OCR model... This may take a few minutes on first run."):
                try:
                    st.session_state.processor = PDFProcessor()
                    st.success("Model loaded successfully!")
                except Exception as e:
                    st.error(f"Error loading model: {e}")
                    return
        
        # Process PDF if not already processed
        if not st.session_state.pdf_processed:
            with st.spinner("Processing PDF and extracting text with OCR..."):
                try:
                    st.session_state.pages_data = st.session_state.processor.process_pdf(tmp_path)
                    st.session_state.search_engine = SearchEngine(st.session_state.pages_data['texts'])
                    st.session_state.pdf_processed = True
                    st.success(f"PDF processed successfully! Found {st.session_state.pages_data['num_pages']} pages.")
                except Exception as e:
                    st.error(f"Error processing PDF: {e}")
                    st.exception(e)
                    return
        
        # Display PDF info
        pages_data = st.session_state.pages_data
        st.sidebar.markdown("### PDF Information")
        st.sidebar.info(f"**Pages:** {pages_data['num_pages']}")
        
        # Search section
        st.markdown("### 🔍 Search")
        col1, col2 = st.columns([3, 1])
        
        with col1:
            search_query = st.text_input(
                "Enter search term:",
                placeholder="Type here to search...",
                key="search_input"
            )
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)  # Spacing
            search_button = st.button("Search", type="primary")
        
        # Process search
        if search_button or search_query:
            if search_query.strip():
                search_results = st.session_state.search_engine.search(search_query)
                
                if search_results:
                    st.markdown(f"### Results: Found in {len(search_results)} page(s)")
                    
                    for i, result in enumerate(search_results):
                        page_num = result['page_num']
                        
                        # Create expandable section for each result
                        with st.expander(f"Page {page_num + 1} - {result['matches']} match(es) found", expanded=i == 0):
                            # Display context
                            st.markdown("**Context:**")
                            st.text(result['context'])
                            
                            # Display images side by side
                            col_full, col_snippet = st.columns([2, 1])
                            
                            with col_full:
                                st.markdown("**Full Page:**")
                                # Display the page image
                                page_image = pages_data['pages'][page_num]
                                st.image(page_image, caption=f"Page {page_num + 1}", use_container_width=True)
                            
                            with col_snippet:
                                st.markdown("**Text Excerpt:**")
                                # Get the page text and show a snippet
                                page_text = pages_data['texts'][page_num]
                                
                                # Find the position of the search term
                                positions = st.session_state.search_engine.find_all_positions(
                                    page_num, search_query
                                )
                                
                                if positions:
                                    # Take first match and show surrounding text
                                    pos = positions[0]
                                    snippet_start = max(0, pos - 100)
                                    snippet_end = min(len(page_text), pos + 100)
                                    snippet = page_text[snippet_start:snippet_end]
                                    
                                    # Highlight the search term in the snippet
                                    highlighted_snippet = snippet.replace(
                                        search_query, 
                                        f"**{search_query}**"
                                    )
                                    
                                    st.markdown(highlighted_snippet)
                                    
                                    # Show snippet of page image if possible
                                    try:
                                        # Create a simple crop around where text might be
                                        crop_left = 0.1  # 10% from left
                                        crop_right = 0.9  # 90% from left
                                        crop_top = min(0.4 + (pos / len(page_text) * 0.2), 0.9)  # Position based on text location
                                        crop_bottom = min(crop_top + 0.2, 1.0)
                                        
                                        img_width, img_height = page_image.size
                                        crop_bbox = (
                                            int(img_width * crop_left),
                                            int(img_height * crop_top),
                                            int(img_width * crop_right),
                                            int(img_height * crop_bottom)
                                        )
                                        
                                        snippet_img = st.session_state.image_processor.create_physical_snippet_simple(
                                            page_image, crop_bbox, padding=20
                                        )
                                        st.image(snippet_img, caption="Zoomed View", use_container_width=True)
                                    except Exception as e:
                                        st.warning("Could not create zoomed view")
                                else:
                                    st.info("Full page view")
                    
                    # Summary statistics
                    total_matches = sum(r['matches'] for r in search_results)
                    st.markdown(f"**Total matches found:** {total_matches}")
                    
                else:
                    st.warning(f"No results found for '{search_query}'")
                    st.info("Try a different search term or check the spelling")
        
        # Page navigation section
        st.markdown("---")
        st.markdown("### 📖 Browse Pages")
        
        page_slider = st.slider(
            "Select page:",
            min_value=1,
            max_value=pages_data['num_pages'],
            value=1,
            key="page_navigator"
        )
        
        # Display selected page
        selected_page = page_slider - 1
        st.image(
            pages_data['pages'][selected_page],
            caption=f"Page {page_slider} of {pages_data['num_pages']}",
            use_container_width=True
        )
        
        # Show extracted text for selected page
        with st.expander("📝 View extracted text for this page"):
            st.text_area(
                "Page text:",
                pages_data['texts'][selected_page],
                height=200,
                disabled=True
            )
        
        # Cleanup
        try:
            os.unlink(tmp_path)
        except:
            pass
    
    else:
        st.info("👆 Please upload a PDF file to get started")
        
        # Instructions
        st.markdown("""
        ### 📋 Instructions
        1. **Upload a PDF** - Click on the upload area above
        2. **Wait for processing** - The app will use DeepSeek-OCR to extract text
        3. **Search** - Enter a search term to find text in the document
        4. **View results** - See highlighted results with full page and zoomed views
        5. **Browse pages** - Use the slider to navigate through the document
        
        ### ✨ Features
        - ✅ Handles both text-based and scanned PDFs
        - ✅ Accurate OCR using DeepSeek-OCR
        - ✅ Text search with context
        - ✅ Full page display with highlighted results
        - ✅ Zoomed-in snippets of relevant areas
        - ✅ Page-by-page browsing
        """)


if __name__ == "__main__":
    main()

