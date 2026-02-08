"""
Module 1: Search for community opportunities using JigsawStack Web Search API
"""

from jigsawstack import JigsawStack
from config import JIGSAWSTACK_API_KEY, SEARCH_QUERIES
import time

def init_client():
    """Initialize JigsawStack client"""
    return JigsawStack(api_key=JIGSAWSTACK_API_KEY)

def search_for_opportunities(client, queries=None, max_results_per_query=10):
    """
    Use JigsawStack Web Search to find relevant community discussions
    
    Args:
        client: JigsawStack client
        queries: List of search queries (uses default if None)
        max_results_per_query: Max results per query
    
    Returns:
        List of opportunity dictionaries
    """
    if queries is None:
        queries = SEARCH_QUERIES
    
    all_results = []
    seen_urls = set()
    
    print(f"\n{'='*60}")
    print("STEP 1: SEARCHING FOR COMMUNITY OPPORTUNITIES")
    print(f"{'='*60}")
    print(f"Running {len(queries)} search queries using JigsawStack Web Search API...")
    
    for i, query in enumerate(queries):
        print(f"\n[{i+1}/{len(queries)}] Searching: {query[:50]}...")
        
        try:
            # Use JigsawStack Web Search API
            result = client.web.search({
                "query": query
            })
            
            if result.get("success") and result.get("results"):
                results_found = 0
                for item in result.get("results", [])[:max_results_per_query]:
                    url = item.get("url", "")
                    
                    # Skip if we've seen this URL
                    if url in seen_urls:
                        continue
                    
                    # Filter for Reddit, HN, and relevant dev communities
                    is_relevant_platform = any(domain in url.lower() for domain in [
                        "reddit.com", 
                        "news.ycombinator.com",
                        "dev.to",
                        "hashnode.com",
                        "stackoverflow.com",
                        "medium.com"
                    ])
                    
                    if is_relevant_platform or "api" in url.lower() or "scraping" in url.lower():
                        seen_urls.add(url)
                        
                        # Determine platform
                        if "reddit.com" in url.lower():
                            platform = "reddit"
                        elif "ycombinator.com" in url.lower():
                            platform = "hackernews"
                        elif "dev.to" in url.lower():
                            platform = "devto"
                        elif "stackoverflow.com" in url.lower():
                            platform = "stackoverflow"
                        else:
                            platform = "other"
                        
                        all_results.append({
                            "title": item.get("title", ""),
                            "url": url,
                            "snippet": item.get("snippet", item.get("description", "")),
                            "platform": platform,
                            "source_query": query,
                            "ai_overview": result.get("ai_overview", "")
                        })
                        results_found += 1
                
                print(f"   Found {results_found} relevant results")
            else:
                print(f"   No results found")
                
        except Exception as e:
            print(f"   Error: {str(e)[:50]}")
        
        # Small delay to be respectful to API
        time.sleep(0.5)
    
    print(f"\n{'='*60}")
    print(f"SEARCH COMPLETE: Found {len(all_results)} unique opportunities")
    print(f"{'='*60}")
    
    return all_results


def scrape_post_details(client, url):
    """
    Use JigsawStack AI Scraper to extract detailed post content
    
    Args:
        client: JigsawStack client
        url: URL to scrape
    
    Returns:
        Dictionary with scraped content
    """
    try:
        result = client.web.ai_scrape({
            "url": url,
            "element_prompts": [
                "main post title",
                "main post content or body text",
                "author username",
                "post score or upvotes",
                "number of comments",
                "top 3 comments with their text"
            ]
        })
        
        return {
            "success": True,
            "title": result.get("main post title", ""),
            "content": result.get("main post content or body text", ""),
            "author": result.get("author username", ""),
            "score": result.get("post score or upvotes", ""),
            "comments": result.get("number of comments", ""),
            "top_comments": result.get("top 3 comments with their text", ""),
            "raw": result
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    # Test the search functionality
    client = init_client()
    
    # Run with just a few queries for testing
    test_queries = [
        "best web scraping API reddit",
        "OCR API recommendation developer"
    ]
    
    results = search_for_opportunities(client, queries=test_queries, max_results_per_query=5)
    
    print("\n\nSample Results:")
    for i, r in enumerate(results[:5]):
        print(f"\n{i+1}. [{r['platform']}] {r['title'][:60]}...")
        print(f"   URL: {r['url'][:70]}...")
