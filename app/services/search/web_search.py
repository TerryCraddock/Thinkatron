import asyncio
import json
from typing import Dict, Any, List, Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from app.core.config import settings
import re
import urllib.parse

class WebSearchService:
    """Service for web search using MCP server - adapted for academic research"""

    def __init__(self):
        # Adjust for Windows environment - we'll use a simplified approach for testing
        self.server_params = StdioServerParameters(
            command="node",
            args=[settings.MCP_SERVER_PATH],
            env={
                "BROWSER_HEADLESS": "true",
                "MAX_BROWSERS": "1",
                "DEBUG_BROWSER_LIFECYCLE": "false",
                "FORCE_MULTI_ENGINE_SEARCH": "false",
                "DEFAULT_TIMEOUT": "15000"  # 15 seconds
            }
        )

    async def search_academic_content(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for academic content using web search with academic focus
        """

        # Enhance query for academic results
        academic_query = self._enhance_query_for_academic(query)

        try:
            async with stdio_client(self.server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()

                    result = await session.call_tool(
                        "full-web-search",
                        arguments={
                            "query": academic_query,
                            "limit": limit,
                            "includeContent": True
                        }
                    )

                    return self._process_search_results(result, query)

        except Exception as e:
            print(f"Web search error: {e}")
            return []

    def _enhance_query_for_academic(self, query: str) -> str:
        """Enhance query to focus on academic content"""

        academic_keywords = [
            "research", "study", "academic", "paper", "journal", "scholar",
            "publication", "literature review", "meta-analysis"
        ]

        # Try to determine if query needs academic enhancement
        needs_academic = True
        for keyword in academic_keywords:
            if keyword.lower() in query.lower():
                needs_academic = False
                break

        if needs_academic:
            # Add academic context to query
            enhanced_queries = [
                f"{query} academic research",
                f"{query} literature review",
                f"{query} scholarly articles",
                f"{query} peer reviewed",
                f"{query} research studies"
            ]
            # Use first enhanced query, could rotate through them for different searches
            return enhanced_queries[0]

        return query

    def _process_search_results(self, result: Any, original_query: str) -> List[Dict[str, Any]]:
        """Process and structure search results for academic use"""

        processed_results = []

        if hasattr(result, 'content'):
            for item in result.content:
                if hasattr(item, 'text'):
                    try:
                        # Parse the text content (assuming it's JSON or structured)
                        content = item.text

                        # Try to parse as JSON first
                        try:
                            search_data = json.loads(content)
                            if isinstance(search_data, list):
                                for item_data in search_data:
                                    processed_result = self._extract_academic_info(item_data, original_query)
                                    if processed_result:
                                        processed_results.append(processed_result)
                            elif isinstance(search_data, dict):
                                processed_result = self._extract_academic_info(search_data, original_query)
                                if processed_result:
                                    processed_results.append(processed_result)
                        except json.JSONDecodeError:
                            # If not JSON, try to extract URLs and titles from text
                            text_results = self._extract_from_text(content, original_query)
                            processed_results.extend(text_results)

                    except Exception as e:
                        print(f"Error processing search result item: {e}")
                        continue

        # Remove duplicates based on URL
        seen_urls = set()
        unique_results = []
        for result in processed_results:
            url = result.get('url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(result)

        return unique_results

    def _extract_academic_info(self, item_data: Dict[str, Any], query: str) -> Optional[Dict[str, Any]]:
        """Extract academic information from search result item"""

        # Common fields in search results
        title = item_data.get('title', '') or item_data.get('name', '')
        url = item_data.get('url', '') or item_data.get('link', '')
        snippet = item_data.get('snippet', '') or item_data.get('description', '') or item_data.get('content', '')

        if not title or not url:
            return None

        # Try to detect if it's an academic source
        is_academic = self._is_academic_source(url, title, snippet)

        # Extract additional academic metadata
        academic_info = self._extract_academic_metadata(url, title, snippet)

        return {
            'title': title,
            'url': url,
            'abstract': snippet[:500],  # Limit abstract length
            'source_type': 'web_search',
            'is_academic': is_academic,
            'confidence_score': self._calculate_confidence(title, snippet, query),
            **academic_info
        }

    def _extract_from_text(self, text: str, query: str) -> List[Dict[str, Any]]:
        """Extract academic information from plain text search results"""

        results = []

        # Try to find URLs and titles using regex
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, text)

        # Try to extract titles near URLs
        for url in urls:
            # Look for title-like text before URL
            url_index = text.find(url)
            if url_index > 0:
                # Get text before URL (potential title)
                before_text = text[max(0, url_index-200):url_index]
                title_candidate = self._extract_title_from_text(before_text)

                if title_candidate:
                    results.append({
                        'title': title_candidate,
                        'url': url,
                        'abstract': text[:300],
                        'source_type': 'web_search',
                        'is_academic': self._is_academic_source(url, title_candidate, ''),
                        'confidence_score': 0.6  # Lower confidence for text extraction
                    })

        return results

    def _extract_title_from_text(self, text: str) -> Optional[str]:
        """Extract a potential title from text"""

        lines = text.split('\n')
        # Look for the longest line that might be a title
        title_candidates = [line.strip() for line in lines if len(line.strip()) > 20 and len(line.strip()) < 200]

        if title_candidates:
            # Return the last (most likely to be the title before URL)
            return title_candidates[-1]

        return None

    def _is_academic_source(self, url: str, title: str, snippet: str) -> bool:
        """Determine if a source appears to be academic"""

        academic_indicators = [
            'scholar', 'academic', 'research', 'journal', 'paper', 'publication',
            'university', 'college', 'edu', 'arxiv', 'pubmed', 'ieee', 'acm',
            'springer', 'elsevier', 'wiley', 'science', 'nature', 'cell'
        ]

        # Check URL, title, and snippet for academic indicators
        text_to_check = f"{url} {title} {snippet}".lower()

        for indicator in academic_indicators:
            if indicator in text_to_check:
                return True

        return False

    def _extract_academic_metadata(self, url: str, title: str, snippet: str) -> Dict[str, Any]:
        """Extract academic metadata from source"""

        metadata = {}

        # Try to extract authors (look for "et al", "and", commas in title)
        if 'et al' in title.lower() or ' and ' in title:
            # Could be author information in title
            metadata['potential_authors'] = True

        # Try to extract publication year
        year_pattern = r'\b(19|20)\d{2}\b'
        years = re.findall(year_pattern, title + ' ' + snippet)
        if years:
            metadata['publication_year'] = years[-1]  # Most recent year

        # Try to detect publication type
        if any(word in title.lower() for word in ['review', 'survey', 'meta-analysis']):
            metadata['publication_type'] = 'review'
        elif any(word in title.lower() for word in ['study', 'experiment', 'analysis']):
            metadata['publication_type'] = 'research'
        elif 'conference' in title.lower() or 'proceedings' in title.lower():
            metadata['publication_type'] = 'conference'

        return metadata

    def _calculate_confidence(self, title: str, snippet: str, query: str) -> float:
        """Calculate confidence score for search result relevance"""

        score = 0.5  # Base score

        # Title relevance
        query_words = set(query.lower().split())
        title_words = set(title.lower().split())
        title_overlap = len(query_words.intersection(title_words))
        score += min(title_overlap * 0.1, 0.3)

        # Snippet relevance
        snippet_words = set(snippet.lower().split())
        snippet_overlap = len(query_words.intersection(snippet_words))
        score += min(snippet_overlap * 0.05, 0.2)

        # Length and quality indicators
        if len(title) > 20 and len(title) < 200:
            score += 0.1  # Good title length

        if len(snippet) > 100:
            score += 0.1  # Substantial content

        return min(score, 1.0)

# Global service instance
web_search_service = WebSearchService()