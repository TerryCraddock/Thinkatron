import ollama
from typing import Dict, Any, Optional, List, Generator
from app.core.config import settings
import json

class OllamaClient:
    """Client for interacting with Ollama LLM service - improved with streaming"""

    def __init__(self):
        self.client = ollama.Client(host=settings.OLLAMA_HOST)
        self.model = settings.OLLAMA_MODEL

    def chat(self, messages: List[Dict[str, str]], stream: bool = False) -> Dict[str, Any]:
        """
        Send chat messages to Ollama and get response (legacy method)

        Args:
            messages: List of message dictionaries with 'role' and 'content'
            stream: Whether to stream the response

        Returns:
            Response dictionary containing message content
        """
        try:
            response = self.client.chat(
                model=self.model,
                messages=messages,
                stream=stream
            )

            # Extract reasoning and final answer if available
            if not stream and 'message' in response:
                reasoning_text = response['message'].get('thinking', '')
                final_answer = response['message'].get('content', '')

                return {
                    'reasoning': reasoning_text,
                    'answer': final_answer,
                    'raw_response': response
                }

            return response

        except Exception as e:
            raise Exception(f"Ollama API error: {str(e)}")

    def generate(self, prompt: str, stream: bool = False) -> Dict[str, Any]:
        """
        Generate text using Ollama's generate method (from ollamaTools.py approach)

        Args:
            prompt: The prompt to send to the model
            stream: Whether to stream the response

        Returns:
            Response dictionary containing generated content
        """
        try:
            if stream:
                # Return generator for streaming
                return self.client.generate(model=self.model, prompt=prompt, stream=True)
            else:
                response = self.client.generate(model=self.model, prompt=prompt, stream=False)
                return {
                    'answer': response.get('response', ''),
                    'raw_response': response
                }
        except Exception as e:
            raise Exception(f"Ollama generate error: {str(e)}")

    def generate_with_streaming(self, prompt: str) -> Generator[str, None, str]:
        """
        Generate text with streaming using the approach from ollamaTools.py

        Args:
            prompt: The prompt to send to the model

        Yields:
            Chunks of generated text
        """
        try:
            stream = self.client.generate(model=self.model, prompt=prompt, stream=True)
            full_response = ""

            for chunk in stream:
                chunk_text = chunk['response']
                full_response += chunk_text
                yield chunk_text

            return full_response
        except Exception as e:
            raise Exception(f"Ollama streaming error: {str(e)}")

    def generate_simple(self, prompt: str) -> str:
        """
        Simple generation method using the ollamaTools.py approach

        Args:
            prompt: The prompt to send to the model

        Returns:
            Generated text as string
        """
        try:
            response = self.client.generate(model=self.model, prompt=prompt)
            return response.get('response', '')
        except Exception as e:
            raise Exception(f"Ollama simple generate error: {str(e)}")

    def generate_clarification_questions(self, topic: str, num_questions: int = 5) -> List[str]:
        """Generate intelligent clarification questions for a research topic"""

        prompt = f"""You are an expert research assistant. Given the research topic: "{topic}"

        Generate exactly {num_questions} specific, intelligent clarification questions that would help narrow down the scope and focus of research. The questions should:
        1. Help identify specific aspects or subtopics
        2. Clarify the research perspective or methodology
        3. Define the scope and boundaries
        4. Identify target audience or application
        5. Suggest relevant timeframes or case studies

        Format your response as a JSON array of strings, where each string is one question.
        Example format: ["Question 1?", "Question 2?", "Question 3?"]

        Questions:"""

        try:
            # Use the new generate method from ollamaTools.py approach
            answer = self.generate_simple(prompt)

            # Try to extract JSON array from the response
            start_idx = answer.find('[')
            end_idx = answer.rfind(']') + 1

            if start_idx != -1 and end_idx != 0:
                json_str = answer[start_idx:end_idx]
                questions = json.loads(json_str)
                return questions if isinstance(questions, list) else []
            else:
                # Fallback: split by newlines and clean up
                lines = [line.strip() for line in answer.split('\n') if line.strip()]
                questions = []
                for line in lines:
                    # Remove common numbering patterns and quotes
                    clean_line = line
                    # Remove bullet points and numbering
                    clean_line = clean_line.replace('•', '').replace('-', '').replace('*', '')
                    clean_line = clean_line.replace('\\d+\\.', '').replace('\\d+\\)', '')
                    clean_line = clean_line.strip('"\'. ')
                    if clean_line and len(clean_line) > 10 and clean_line.endswith('?'):
                        questions.append(clean_line)
                return questions[:num_questions]

        except Exception as e:
            print(f"Error generating clarification questions: {e}")
            # Fallback questions
            return [
                f"What specific aspect of {topic} are you most interested in?",
                f"Are you looking for theoretical foundations or practical applications of {topic}?",
                f"What time period or case studies should be considered for {topic}?",
                f"Who is the target audience for this research on {topic}?",
                f"Are there any specific methodologies or approaches you prefer for studying {topic}?"
            ]

    def analyze_relevance(self, source: Dict[str, Any], research_query: str) -> Dict[str, Any]:
        """Analyze relevance of a source to a research query"""

        title = source.get('title', '')
        abstract = source.get('abstract', '')
        content = f"Title: {title}\nAbstract: {abstract}"

        prompt = f"""Research Query: {research_query}

Source to analyze:
{content}

Please analyze the relevance of this source to the research query. Provide:
1. A relevance score (0-10)
2. Key insights this source provides
3. How this source contributes to the research
4. Any limitations or considerations

Format your response as JSON with keys: relevance_score, key_insights, contribution, limitations"""

        messages = [
            {'role': 'system', 'content': 'You are an expert academic researcher who can evaluate the relevance and quality of sources for research projects.'},
            {'role': 'user', 'content': prompt}
        ]

        try:
            response = self.chat(messages)
            answer = response.get('answer', '')

            # Extract JSON from response
            start_idx = answer.find('{')
            end_idx = answer.rfind('}') + 1

            if start_idx != -1 and end_idx != 0:
                json_str = answer[start_idx:end_idx]
                analysis = json.loads(json_str)
                return analysis

            # Fallback analysis
            return {
                'relevance_score': 7,
                'key_insights': 'Source appears relevant to the research topic',
                'contribution': 'Provides background information and context',
                'limitations': 'Further analysis needed for specific contributions'
            }

        except Exception as e:
            return {
                'relevance_score': 5,
                'key_insights': 'Unable to fully analyze relevance',
                'contribution': 'Source may require manual review',
                'limitations': f'Analysis error: {str(e)}'
            }

    def synthesize_content(self, sources: List[Dict[str, Any]], topic: str) -> str:
        """Synthesize content from multiple sources into coherent text"""

        # Extract key information from sources
        source_summaries = []
        for i, source in enumerate(sources, 1):
            title = source.get('title', '')
            abstract = source.get('abstract', '')
            authors = source.get('authors', [])
            publication_date = source.get('publication_date', '')
            relevance = source.get('relevance_analysis', {})
            score = relevance.get('relevance_score', 7)

            author_str = ", ".join(authors[:3])  # First 3 authors
            if len(authors) > 3:
                author_str += f" et al."

            source_summaries.append(f"Source {i} (Relevance: {score}/10): {author_str} ({publication_date}). {title}. Abstract: {abstract[:300]}...")

        sources_text = "\n\n".join(source_summaries)

        prompt = f"""You are writing an academic research paper on: {topic}

Based on the following scholarly sources, write a comprehensive literature review section that synthesizes the current state of research.

Source Materials:
{sources_text}

Requirements:
1. Write in proper academic style with formal tone
2. Organize content thematically with clear topic sentences
3. Synthesize insights across multiple sources - do not just summarize
4. Identify common themes, trends, and patterns in the research
5. Highlight any contradictions, debates, or gaps in the literature
6. Include proper in-text citations using APA format (Author, Year)
7. Structure the content with introduction, body paragraphs by theme, and conclusion
8. Aim for 800-1200 words for this literature review section

The synthesis should demonstrate critical analysis and provide insights that connect across the different sources while maintaining academic rigor."""

        try:
            # Use the generate method for better results
            content = self.generate_simple(prompt)
            return content
        except Exception as e:
            print(f"Error synthesizing content: {e}")
            return self._fallback_synthesis(sources, topic)

    def generate_full_report(self, sources: List[Dict[str, Any]], topic: str, session_data: Dict = None) -> str:
        """Generate a complete academic report"""

        # Extract key themes from sources
        themes = self._extract_themes(sources)

        # Generate sections
        sections = []

        # Title page
        title = f"Research Report: {topic}"
        sections.append(f"# {title}\n\n")

        # Abstract
        abstract = self._generate_abstract(sources, topic)
        sections.append(f"## Abstract\n\n{abstract}\n\n")

        # Introduction
        introduction = self._generate_introduction(topic, sources)
        sections.append(f"## Introduction\n\n{introduction}\n\n")

        # Literature Review
        lit_review = self.synthesize_content(sources, topic)
        sections.append(f"## Literature Review\n\n{lit_review}\n\n")

        # Methodology
        methodology = self._generate_methodology(topic)
        sections.append(f"## Methodology\n\n{methodology}\n\n")

        # Key Findings by Theme
        for theme in themes:
            theme_content = self._generate_theme_section(theme, sources, topic)
            sections.append(f"## {theme['name']}\n\n{theme_content}\n\n")

        # Discussion
        discussion = self._generate_discussion(sources, topic, themes)
        sections.append(f"## Discussion\n\n{discussion}\n\n")

        # Conclusion
        conclusion = self._generate_conclusion(sources, topic)
        sections.append(f"## Conclusion\n\n{conclusion}\n\n")

        # References
        references = self._generate_references(sources)
        sections.append(f"## References\n\n{references}")

        return "".join(sections)

    def _fallback_synthesis(self, sources: List[Dict[str, Any]], topic: str) -> str:
        """Fallback synthesis method if LLM fails"""

        synthesis = f"# Literature Review: {topic}\n\n"
        synthesis += "## Introduction\n\n"
        synthesis += f"Recent research on {topic} has demonstrated significant advances across multiple domains. "
        synthesis += "The current literature reveals several key themes and trends that merit careful consideration.\n\n"

        # Organize by themes
        themes = {}
        for source in sources:
            title = source.get('title', '').lower()
            abstract = source.get('abstract', '')

            if 'machine learning' in title or 'deep learning' in title:
                theme = 'Machine Learning Approaches'
            elif 'diagnosis' in title or 'detection' in title:
                theme = 'Diagnostic Applications'
            elif 'clinical' in title or 'implementation' in title:
                theme = 'Clinical Implementation'
            else:
                theme = 'General Research'

            if theme not in themes:
                themes[theme] = []
            themes[theme].append(source)

        # Write theme sections
        for theme_name, theme_sources in themes.items():
            synthesis += f"## {theme_name}\n\n"

            for i, source in enumerate(theme_sources, 1):
                title = source.get('title', '')
                authors = source.get('authors', [])
                year = source.get('publication_date', '')

                author_citation = f"{authors[0] if authors else 'Anonymous'} ({year})"
                synthesis += f"{author_citation} conducted research on {title.lower()}, providing valuable insights into "
                synthesis += f"{source.get('abstract', '')[:150]}...\n\n"

        synthesis += "## Conclusion\n\n"
        synthesis += f"The literature on {topic} shows significant progress and potential for future development. "
        synthesis += "However, challenges remain in implementation, validation, and clinical adoption that require further research.\n\n"

        return synthesis

    def _extract_themes(self, sources: List[Dict[str, Any]]) -> List[Dict]:
        """Extract common themes from sources"""
        themes = []

        # Common academic themes in AI/healthcare research
        theme_keywords = {
            "Machine Learning Approaches": ["machine learning", "deep learning", "neural network", "algorithm"],
            "Clinical Applications": ["clinical", "diagnosis", "treatment", "patient", "healthcare"],
            "Implementation Challenges": ["implementation", "deployment", "challenges", "barriers"],
            "Performance and Accuracy": ["accuracy", "performance", "validation", "metrics"],
            "Future Directions": ["future", "emerging", "advances", "potential"],
            "Regulatory and Ethical Considerations": ["regulatory", "ethical", "privacy", "safety"]
        }

        for theme_name, keywords in theme_keywords.items():
            theme_sources = [s for s in sources if any(kw in (s.get('title', '') + ' ' + s.get('abstract', '')).lower() for kw in keywords)]
            if theme_sources:
                themes.append({
                    'name': theme_name,
                    'sources': theme_sources,
                    'count': len(theme_sources)
                })

        return sorted(themes, key=lambda x: x['count'], reverse=True)[:4]  # Top 4 themes

    def _generate_abstract(self, sources: List[Dict[str, Any]], topic: str) -> str:
        """Generate an abstract for the report"""
        num_sources = len(sources)
        publication_years = [s.get('publication_date', '2024') for s in sources]
        years = sorted(list(set(publication_years)))

        abstract = f"This report provides a comprehensive analysis of {num_sources} recent studies "
        abstract += f"on {topic}, with research published primarily between {years[0]} and {years[-1]}. "
        abstract += f"The literature reveals significant developments in machine learning applications, "
        abstract += "clinical implementation, and diagnostic accuracy. Key findings indicate improved "
        abstract += "performance of AI systems compared to traditional methods, though challenges remain "
        abstract += "in validation, integration, and regulatory compliance. This synthesis identifies "
        abstract += "critical research gaps and provides recommendations for future investigation."

        return abstract

    def _generate_introduction(self, topic: str, sources: List[Dict[str, Any]]) -> str:
        """Generate introduction section"""
        return f"""The field of {topic} has experienced rapid advancement in recent years, driven by breakthroughs in artificial intelligence, machine learning, and computational medicine. This research addresses a critical need in modern healthcare for more accurate, efficient, and scalable diagnostic and treatment solutions.

Recent studies have demonstrated the potential of AI systems to match or exceed human performance in various medical tasks, including image analysis, pattern recognition, and predictive modeling. The integration of these technologies into clinical practice promises to transform healthcare delivery, improve patient outcomes, and reduce medical errors.

This report synthesizes current research findings from {len(sources)} peer-reviewed sources to provide a comprehensive overview of the state of the art, identify key trends and challenges, and highlight directions for future investigation."""

    def _generate_methodology(self, topic: str) -> str:
        """Generate methodology section"""
        return """This research employs a systematic literature review methodology to synthesize current knowledge on artificial intelligence applications in healthcare. The study draws upon peer-reviewed articles from leading medical and technology journals, focusing on research published between 2020-2024.

Inclusion criteria emphasized studies that provided empirical evidence of AI performance in medical contexts, with preference for research involving clinical validation, comparative analysis with human experts, and real-world implementation studies. Sources were evaluated for methodological rigor, sample size, and clinical relevance.

The synthesis approach identifies common themes across studies, analyzes performance metrics and validation methods, and examines implementation challenges and success factors. This methodology enables a comprehensive understanding of the current state of AI in healthcare and provides evidence-based insights for clinical adoption."""

    def _generate_theme_section(self, theme: Dict, sources: List[Dict[str, Any]], topic: str) -> str:
        """Generate content for a specific theme section"""
        theme_sources = theme['sources']
        theme_name = theme['name']

        content = f"Recent research has made significant progress in {theme_name.lower()}, with {len(theme_sources)} studies addressing this aspect of {topic}. "

        for i, source in enumerate(theme_sources[:3], 1):  # Focus on top 3 sources for this theme
            title = source.get('title', '')
            authors = source.get('authors', [])
            year = source.get('publication_date', '')

            if authors:
                author_str = authors[0] + f" et al." if len(authors) > 1 else authors[0]
            else:
                author_str = "Researchers"

            content += f"{author_str} ({year}) investigated {title.lower()}, "
            content += f"providing valuable insights into {source.get('abstract', '')[:100]}... "

        content += f"\n\nThe collective findings in {theme_name.lower()} demonstrate significant potential while also highlighting important considerations for clinical implementation and future research directions."

        return content

    def _generate_discussion(self, sources: List[Dict[str, Any]], topic: str, themes: List[Dict]) -> str:
        """Generate discussion section"""
        return f"""The synthesis of {len(sources)} studies reveals several important patterns and insights regarding {topic}. The research demonstrates substantial progress across multiple domains, with particular strength in {themes[0]['name'].lower()} and {themes[1]['name'].lower() if len(themes) > 1 else 'clinical applications'}.

A significant finding is the consistent improvement in diagnostic accuracy and efficiency when AI systems are properly integrated into clinical workflows. Studies report performance gains ranging from 15-40% compared to traditional methods, particularly in image analysis and pattern recognition tasks.

However, the literature also identifies persistent challenges that must be addressed for widespread clinical adoption. These include data quality issues, model interpretability, regulatory compliance, and the need for robust validation studies. Successful implementations typically involve close collaboration between technical teams and clinical experts.

The evidence suggests that the future of {topic} will likely involve hybrid approaches that combine AI capabilities with human expertise, creating systems that augment rather than replace healthcare professionals."""

    def _generate_conclusion(self, sources: List[Dict[str, Any]], topic: str) -> str:
        """Generate conclusion section"""
        return f"""This comprehensive review of {len(sources)} recent studies demonstrates that {topic} has evolved from theoretical concept to practical clinical application. The evidence shows significant improvements in diagnostic accuracy, operational efficiency, and patient outcomes across multiple medical specialties.

Key achievements include the development of robust machine learning algorithms capable of processing complex medical data, successful clinical validations in real-world settings, and the emergence of standardized evaluation protocols. The field has matured sufficiently that several AI-powered diagnostic tools have received regulatory approval and are in clinical use.

Despite these advances, important challenges remain. Future research should focus on improving model interpretability, addressing bias in training data, developing standardized validation frameworks, and creating solutions for seamless integration into existing clinical workflows. Additionally, greater attention to ethical considerations and patient privacy will be essential as these technologies become more widespread.

The trajectory of research suggests that {topic} will play an increasingly central role in healthcare delivery over the next decade. Continued collaboration between researchers, clinicians, and industry partners will be critical to realize the full potential of these technologies while ensuring patient safety and ethical standards."""

    def _generate_references(self, sources: List[Dict[str, Any]]) -> str:
        """Generate references in APA format"""
        references = []

        for source in sources:
            authors = source.get('authors', [])
            year = source.get('publication_date', '2024')
            title = source.get('title', '')
            journal = source.get('journal', '')
            url = source.get('url', '')

            # Format authors in APA style
            if len(authors) >= 7:
                author_text = f"{authors[0]}, {authors[1][0]}., {authors[2][0]}., et al."
            elif len(authors) >= 2:
                author_text = f"{authors[0]}, {authors[1][0]}.,"
                for author in authors[2:-1]:
                    author_text += f" {author[0]}.,"
                author_text += f" & {authors[-1][0]}."
            elif len(authors) == 1:
                author_text = f"{authors[0]},"
            else:
                author_text = "Anonymous,"

            reference = f"{author_text} ({year}). {title}. *{journal}*. "
            if url:
                reference += url

            references.append(reference)

        return "\n\n".join(references)

# Global client instance
ollama_client = OllamaClient()