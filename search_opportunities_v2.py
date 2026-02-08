"""
Module 1 v2: Search for FRESH community opportunities
Uses multiple strategies to get recent, relevant posts
"""

from jigsawstack import JigsawStack
from config import JIGSAWSTACK_API_KEY
import requests
import time
from datetime import datetime, timedelta

def init_client():
    """Initialize JigsawStack client"""
    return JigsawStack(api_key=JIGSAWSTACK_API_KEY)


# More specific search queries with time indicators
FRESH_SEARCH_QUERIES = [
    # Reddit-specific with time indicators
    "site:reddit.com web scraping API 2025",
    "site:reddit.com OCR API recommendation 2025",
    "site:reddit.com best API scraping 2024",
    "site:reddit.com scrapingbee alternative",
    "site:reddit.com apify alternative",
    "site:reddit.com document extraction API",
    "site:reddit.com PDF extraction API",
    "site:reddit.com invoice OCR",
    
    # HN specific
    "site:news.ycombinator.com web scraping API",
    "site:news.ycombinator.com OCR API",
    "site:news.ycombinator.com document extraction",
    
    # Recent discussions
    "reddit web scraping API recommendation this month",
    "reddit OCR API help",
]


def search_reddit_directly(subreddit, query, limit=25):
    """
    Search Reddit directly using their JSON API (no auth needed)
    Returns fresh, relevant posts
    """
    results = []
    
    # Reddit JSON API endpoint
    url = f"https://www.reddit.com/r/{subreddit}/search.json"
    
    params = {
        "q": query,
        "sort": "new",          # Get newest first!
        "t": "month",           # Last month only
        "limit": limit,
        "restrict_sr": "true"   # Restrict to this subreddit
    }
    
    headers = {
        "User-Agent": "JigsawStackGTM/1.0 (Community Research Tool)"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            posts = data.get("data", {}).get("children", [])
            
            for post in posts:
                post_data = post.get("data", {})
                
                # Calculate post age
                created_utc = post_data.get("created_utc", 0)
                post_date = datetime.fromtimestamp(created_utc)
                age_days = (datetime.now() - post_date).days
                
                results.append({
                    "title": post_data.get("title", ""),
                    "url": f"https://reddit.com{post_data.get('permalink', '')}",
                    "snippet": post_data.get("selftext", "")[:500],
                    "platform": "reddit",
                    "subreddit": subreddit,
                    "author": post_data.get("author", ""),
                    "score": post_data.get("score", 0),
                    "num_comments": post_data.get("num_comments", 0),
                    "created_utc": created_utc,
                    "post_date": post_date.strftime("%Y-%m-%d"),
                    "age_days": age_days,
                    "source_query": query
                })
                
    except Exception as e:
        print(f"   Reddit API error: {str(e)[:50]}")
    
    return results


def search_hackernews_algolia(query, limit=20):
    """
    Search Hacker News using Algolia API (official HN search)
    Returns fresh posts from the last 30 days
    """
    results = []
    
    # Calculate timestamp for 30 days ago
    thirty_days_ago = int((datetime.now() - timedelta(days=30)).timestamp())
    
    url = "https://hn.algolia.com/api/v1/search"
    
    params = {
        "query": query,
        "tags": "story",                    # Only stories, not comments
        "numericFilters": f"created_at_i>{thirty_days_ago}",  # Last 30 days
        "hitsPerPage": limit
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            hits = data.get("hits", [])
            
            for hit in hits:
                created_at = hit.get("created_at_i", 0)
                post_date = datetime.fromtimestamp(created_at)
                age_days = (datetime.now() - post_date).days
                
                results.append({
                    "title": hit.get("title", ""),
                    "url": f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}",
                    "snippet": hit.get("story_text", "") or f"Points: {hit.get('points', 0)}, Comments: {hit.get('num_comments', 0)}",
                    "platform": "hackernews",
                    "author": hit.get("author", ""),
                    "score": hit.get("points", 0),
                    "num_comments": hit.get("num_comments", 0),
                    "created_utc": created_at,
                    "post_date": post_date.strftime("%Y-%m-%d"),
                    "age_days": age_days,
                    "source_query": query
                })
                
    except Exception as e:
        print(f"   HN Algolia error: {str(e)[:50]}")
    
    return results


def search_for_fresh_opportunities():
    """
    Search for FRESH community opportunities using multiple sources
    """
    all_results = []
    seen_urls = set()
    
    print(f"\n{'='*60}")
    print("STEP 1: SEARCHING FOR FRESH COMMUNITY OPPORTUNITIES")
    print(f"{'='*60}")
    
    # === REDDIT DIRECT SEARCH ===
    print("\n📱 Searching Reddit directly (last 30 days)...")
    
    reddit_searches = [
        # (subreddit, query)
        ("webdev", "scraping API"),
        ("webdev", "OCR API"),
        ("webdev", "web scraping"),
        ("programming", "scraping API"),
        ("programming", "document extraction"),
        ("SaaS", "scraping"),
        ("SaaS", "OCR"),
        ("startups", "web scraping"),
        ("webscraping", "API"),
        ("webscraping", "blocked"),
        ("webscraping", "alternative"),
        ("learnprogramming", "web scraping"),
        ("Python", "scraping API"),
        ("Python", "OCR"),
        ("node", "web scraping"),
        ("Entrepreneur", "scraping"),
        ("datascience", "OCR"),
        ("datascience", "web scraping"),
        ("MachineLearning", "OCR API"),
        ("selfhosted", "scraping"),
    ]
    
    for subreddit, query in reddit_searches:
        print(f"   r/{subreddit}: '{query}'...")
        results = search_reddit_directly(subreddit, query, limit=10)
        
        for r in results:
            if r["url"] not in seen_urls:
                seen_urls.add(r["url"])
                all_results.append(r)
        
        time.sleep(1)  # Be nice to Reddit API
    
    print(f"   Found {len([r for r in all_results if r['platform'] == 'reddit'])} Reddit posts")
    
    # === HACKER NEWS SEARCH ===
    print("\n🔶 Searching Hacker News (last 30 days)...")
    
    hn_queries = [
        "web scraping",
        "OCR API",
        "document extraction",
        "scraping API",
        "PDF extraction",
        "data extraction API",
    ]
    
    for query in hn_queries:
        print(f"   HN: '{query}'...")
        results = search_hackernews_algolia(query, limit=10)
        
        for r in results:
            if r["url"] not in seen_urls:
                seen_urls.add(r["url"])
                all_results.append(r)
        
        time.sleep(0.5)
    
    print(f"   Found {len([r for r in all_results if r['platform'] == 'hackernews'])} HN posts")
    
    # === FILTER FOR FRESHNESS ===
    print("\n🕐 Filtering for freshness...")
    
    # Only keep posts from last 30 days
    fresh_results = [r for r in all_results if r.get("age_days", 999) <= 30]
    
    # Sort by recency (newest first)
    fresh_results.sort(key=lambda x: x.get("created_utc", 0), reverse=True)
    
    print(f"\n{'='*60}")
    print(f"SEARCH COMPLETE: Found {len(fresh_results)} FRESH opportunities")
    print(f"(Posts from the last 30 days only)")
    print(f"{'='*60}")
    
    # Print age distribution
    age_buckets = {"< 7 days": 0, "7-14 days": 0, "15-30 days": 0}
    for r in fresh_results:
        age = r.get("age_days", 30)
        if age < 7:
            age_buckets["< 7 days"] += 1
        elif age < 15:
            age_buckets["7-14 days"] += 1
        else:
            age_buckets["15-30 days"] += 1
    
    print(f"\n📅 Age distribution:")
    for bucket, count in age_buckets.items():
        print(f"   {bucket}: {count} posts")
    
    return fresh_results


if __name__ == "__main__":
    results = search_for_fresh_opportunities()
    
    print("\n\n🔝 TOP 10 FRESHEST OPPORTUNITIES:")
    print("-" * 70)
    for i, r in enumerate(results[:10]):
        print(f"\n{i+1}. [{r['age_days']}d ago] [{r['platform']}] {r['title'][:55]}...")
        print(f"   Score: {r.get('score', 'N/A')} | Comments: {r.get('num_comments', 'N/A')}")
        print(f"   URL: {r['url'][:65]}...")
