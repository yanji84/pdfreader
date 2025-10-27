"""
Search Engine Module
Handles text search across PDF pages and finds text locations
"""
from typing import List, Dict, Tuple


class SearchEngine:
    """Search functionality for PDF content"""
    
    def __init__(self, texts: List[str]):
        """
        Initialize search engine with texts from PDF pages
        
        Args:
            texts: List of text strings, one per page
        """
        self.texts = texts
        self.num_pages = len(texts)
    
    def search(self, query: str, case_sensitive: bool = False) -> List[Dict]:
        """
        Search for query across all pages
        
        Args:
            query: Search term
            case_sensitive: Whether search should be case-sensitive
            
        Returns:
            List of search results, each containing:
                - 'page_num': Page number (0-indexed)
                - 'text': Full text of the page
                - 'matches': Number of matches on this page
                - 'context': Extracted context around matches
        """
        results = []
        
        for page_num, text in enumerate(self.texts):
            # Determine search strings
            search_text = text if case_sensitive else text.lower()
            search_query = query if case_sensitive else query.lower()
            
            # Count matches
            matches = search_text.count(search_query)
            
            if matches > 0:
                # Extract context around first match
                context = self._extract_context(text, query, case_sensitive)
                
                results.append({
                    'page_num': page_num,
                    'text': text,
                    'matches': matches,
                    'context': context
                })
        
        return results
    
    def _extract_context(self, text: str, query: str, case_sensitive: bool, 
                        window: int = 100) -> str:
        """
        Extract context around the search query
        
        Args:
            text: Full text to search in
            query: Search term
            case_sensitive: Whether to use case-sensitive search
            window: Number of characters before and after match to include
            
        Returns:
            Context string with ellipsis
        """
        search_text = text if case_sensitive else text.lower()
        search_query = query if case_sensitive else query.lower()
        
        start_idx = search_text.find(search_query)
        
        if start_idx == -1:
            return ""
        
        # Extract context
        start = max(0, start_idx - window)
        end = min(len(text), start_idx + len(query) + window)
        
        # Add ellipsis if not at boundaries
        context = text[start:end]
        if start > 0:
            context = "..." + context
        if end < len(text):
            context = context + "..."
        
        return context
    
    def find_all_positions(self, page_num: int, query: str, 
                          case_sensitive: bool = False) -> List[int]:
        """
        Find all positions of a query in a specific page
        
        Args:
            page_num: Page number to search in
            query: Search term
            case_sensitive: Whether search should be case-sensitive
            
        Returns:
            List of character indices where matches occur
        """
        if page_num < 0 or page_num >= self.num_pages:
            return []
        
        text = self.texts[page_num]
        search_text = text if case_sensitive else text.lower()
        search_query = query if case_sensitive else query.lower()
        
        positions = []
        start = 0
        
        while True:
            pos = search_text.find(search_query, start)
            if pos == -1:
                break
            positions.append(pos)
            start = pos + 1
        
        return positions

