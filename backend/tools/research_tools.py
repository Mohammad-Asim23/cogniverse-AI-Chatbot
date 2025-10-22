"""
Research Tools for Cogniverse v2.0
PubMed, arXiv, and academic research capabilities.
"""

from .base_tool import BaseTool, ToolResult, ToolCategory
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class PubMedTool(BaseTool):
    """
    PubMed medical research search (free, no API key required).
    """
    
    def _get_name(self) -> str:
        return "pubmed_search"
    
    def _get_description(self) -> str:
        return "Search PubMed for medical and biomedical research papers. Returns paper titles, abstracts, authors, and PubMed IDs."
    
    def _get_category(self) -> ToolCategory:
        return ToolCategory.RESEARCH
    
    def _get_parameters(self) -> Dict[str, Any]:
        return {
            "query": {
                "type": "string",
                "description": "The medical/biomedical research query",
                "required": True
            },
            "max_results": {
                "type": "integer",
                "description": "Maximum number of papers to return (default: 5)",
                "required": False
            }
        }
    
    async def execute(self, query: str, max_results: int = 5) -> ToolResult:
        """Execute PubMed search."""
        try:
            from Bio import Entrez
            import xml.etree.ElementTree as ET
            
            # Set email for Entrez (required)
            Entrez.email = "cogniverse@example.com"
            
            # Search PubMed
            handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)
            record = Entrez.read(handle)
            handle.close()
            
            id_list = record["IdList"]
            
            if not id_list:
                return ToolResult(
                    success=False,
                    data=None,
                    error=f"No PubMed articles found for '{query}'"
                )
            
            # Fetch details for the papers
            handle = Entrez.efetch(db="pubmed", id=id_list, rettype="xml", retmode="text")
            xml_data = handle.read()
            handle.close()
            
            # Parse XML
            root = ET.fromstring(xml_data)
            
            papers = []
            for article in root.findall(".//PubmedArticle"):
                try:
                    # Extract article info
                    medline_citation = article.find("MedlineCitation")
                    article_elem = medline_citation.find("Article")
                    
                    pmid = medline_citation.find("PMID").text if medline_citation.find("PMID") is not None else ""
                    
                    title_elem = article_elem.find("ArticleTitle")
                    title = title_elem.text if title_elem is not None else "No title"
                    
                    abstract_elem = article_elem.find("Abstract/AbstractText")
                    abstract = abstract_elem.text if abstract_elem is not None else "No abstract available"
                    
                    # Authors
                    authors = []
                    author_list = article_elem.find("AuthorList")
                    if author_list is not None:
                        for author in author_list.findall("Author")[:3]:  # First 3 authors
                            last_name = author.find("LastName")
                            first_name = author.find("ForeName")
                            if last_name is not None:
                                author_name = last_name.text
                                if first_name is not None:
                                    author_name = f"{first_name.text} {author_name}"
                                authors.append(author_name)
                    
                    papers.append({
                        "pmid": pmid,
                        "title": title,
                        "abstract": abstract[:500] + "..." if len(abstract) > 500 else abstract,
                        "authors": authors,
                        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                    })
                except Exception as e:
                    logger.warning(f"Error parsing article: {str(e)}")
                    continue
            
            return ToolResult(
                success=True,
                data={
                    "query": query,
                    "papers": papers,
                    "count": len(papers)
                },
                metadata={"source": "PubMed"}
            )
            
        except ImportError:
            return ToolResult(
                success=False,
                data=None,
                error="biopython library not installed. Run: pip install biopython"
            )
        except Exception as e:
            logger.error(f"PubMed search failed: {str(e)}")
            return ToolResult(
                success=False,
                data=None,
                error=f"PubMed search error: {str(e)}"
            )


class ArxivTool(BaseTool):
    """
    arXiv research paper search (free, no API key required).
    """
    
    def _get_name(self) -> str:
        return "arxiv_search"
    
    def _get_description(self) -> str:
        return "Search arXiv for scientific research papers (CS, physics, math, etc.). Returns paper titles, abstracts, authors, and PDF links."
    
    def _get_category(self) -> ToolCategory:
        return ToolCategory.RESEARCH
    
    def _get_parameters(self) -> Dict[str, Any]:
        return {
            "query": {
                "type": "string",
                "description": "The research query (e.g., 'machine learning', 'quantum computing')",
                "required": True
            },
            "max_results": {
                "type": "integer",
                "description": "Maximum number of papers to return (default: 5)",
                "required": False
            }
        }
    
    async def execute(self, query: str, max_results: int = 5) -> ToolResult:
        """Execute arXiv search."""
        try:
            import arxiv
            
            # Search arXiv
            search = arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.Relevance
            )
            
            papers = []
            for result in search.results():
                papers.append({
                    "title": result.title,
                    "authors": [author.name for author in result.authors[:3]],  # First 3 authors
                    "abstract": result.summary[:500] + "..." if len(result.summary) > 500 else result.summary,
                    "published": result.published.strftime("%Y-%m-%d"),
                    "arxiv_id": result.entry_id.split("/")[-1],
                    "url": result.entry_id,
                    "pdf_url": result.pdf_url,
                    "categories": result.categories[:3]  # First 3 categories
                })
            
            if not papers:
                return ToolResult(
                    success=False,
                    data=None,
                    error=f"No arXiv papers found for '{query}'"
                )
            
            return ToolResult(
                success=True,
                data={
                    "query": query,
                    "papers": papers,
                    "count": len(papers)
                },
                metadata={"source": "arXiv"}
            )
            
        except ImportError:
            return ToolResult(
                success=False,
                data=None,
                error="arxiv library not installed. Run: pip install arxiv"
            )
        except Exception as e:
            logger.error(f"arXiv search failed: {str(e)}")
            return ToolResult(
                success=False,
                data=None,
                error=f"arXiv search error: {str(e)}"
            )


class StackOverflowTool(BaseTool):
    """
    Stack Overflow search for programming questions (free API, no key required for basic usage).
    """
    
    def _get_name(self) -> str:
        return "stackoverflow_search"
    
    def _get_description(self) -> str:
        return "Search Stack Overflow for programming questions and answers. Returns question titles, answers, and links."
    
    def _get_category(self) -> ToolCategory:
        return ToolCategory.CODE
    
    def _get_parameters(self) -> Dict[str, Any]:
        return {
            "query": {
                "type": "string",
                "description": "The programming question or error message",
                "required": True
            },
            "max_results": {
                "type": "integer",
                "description": "Maximum number of results to return (default: 3)",
                "required": False
            }
        }
    
    async def execute(self, query: str, max_results: int = 3) -> ToolResult:
        """Execute Stack Overflow search."""
        try:
            import requests
            import urllib.parse
            
            # Stack Exchange API (no key required for basic usage)
            encoded_query = urllib.parse.quote(query)
            url = f"https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=relevance&q={encoded_query}&site=stackoverflow"
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            items = data.get("items", [])[:max_results]
            
            if not items:
                return ToolResult(
                    success=False,
                    data=None,
                    error=f"No Stack Overflow results found for '{query}'"
                )
            
            results = []
            for item in items:
                results.append({
                    "title": item.get("title", ""),
                    "score": item.get("score", 0),
                    "answer_count": item.get("answer_count", 0),
                    "is_answered": item.get("is_answered", False),
                    "tags": item.get("tags", []),
                    "url": item.get("link", ""),
                    "question_id": item.get("question_id", "")
                })
            
            return ToolResult(
                success=True,
                data={
                    "query": query,
                    "results": results,
                    "count": len(results)
                },
                metadata={"source": "Stack Overflow"}
            )
            
        except Exception as e:
            logger.error(f"Stack Overflow search failed: {str(e)}")
            return ToolResult(
                success=False,
                data=None,
                error=f"Stack Overflow search error: {str(e)}"
            )

