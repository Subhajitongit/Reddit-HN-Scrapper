#!/usr/bin/env python3
"""
JigsawStack Community Engine MVP
================================
A working GTM system that monitors community discussions and generates
response drafts - powered entirely by JigsawStack APIs.

Built for the JigsawStack GTM Engineer interview.
Author: Subhajit Gorai
"""

import json
import os
from datetime import datetime
from tabulate import tabulate

from jigsawstack import JigsawStack
from config import JIGSAWSTACK_API_KEY, SEARCH_QUERIES
from search_opportunities import search_for_opportunities, scrape_post_details
from classify_posts import classify_post, analyze_sentiment
from generate_responses import generate_response

def init_client():
    """Initialize JigsawStack client"""
    return JigsawStack(api_key=JIGSAWSTACK_API_KEY)


def run_pipeline(client, num_queries=None, scrape_details=False):
    """
    Run the full community monitoring pipeline
    
    Args:
        client: JigsawStack client
        num_queries: Number of search queries to run (None = all)
        scrape_details: Whether to scrape full post details (slower but more data)
    
    Returns:
        List of processed opportunities
    """
    
    print("\n" + "="*70)
    print("  JIGSAWSTACK COMMUNITY ENGINE MVP")
    print("  Powered by JigsawStack APIs 🧩")
    print("="*70)
    print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Step 1: Search for opportunities
    queries = SEARCH_QUERIES[:num_queries] if num_queries else SEARCH_QUERIES
    opportunities = search_for_opportunities(client, queries=queries)
    
    if not opportunities:
        print("\nNo opportunities found. Try different search queries.")
        return []
    
    # Step 2: Optionally scrape full details
    if scrape_details:
        print(f"\n{'='*60}")
        print("STEP 2: SCRAPING POST DETAILS")
        print(f"{'='*60}")
        print("Scraping full content for top opportunities...")
        
        for i, opp in enumerate(opportunities[:10]):  # Limit to first 10
            print(f"  [{i+1}/10] Scraping: {opp['url'][:50]}...")
            details = scrape_post_details(client, opp['url'])
            if details.get("success"):
                opp["content"] = details.get("content", opp.get("snippet", ""))
                opp["scraped_details"] = details
    
    # Step 3: Classify each opportunity
    print(f"\n{'='*60}")
    print("STEP 3: CLASSIFYING OPPORTUNITIES")
    print(f"{'='*60}")
    print("Using JigsawStack Sentiment API + intent analysis...")
    
    classified = []
    for i, opp in enumerate(opportunities):
        print(f"  [{i+1}/{len(opportunities)}] Classifying: {opp['title'][:45]}...")
        try:
            result = classify_post(client, opp)
            classified.append(result)
        except Exception as e:
            print(f"    Error: {str(e)[:40]}")
            opp["classification"] = {
                "intent": "unknown",
                "relevance_score": 1,
                "priority_score": 1,
                "should_respond": False,
                "error": str(e)
            }
            classified.append(opp)
    
    # Sort by priority
    classified.sort(key=lambda x: x.get("classification", {}).get("priority_score", 0), reverse=True)
    
    # Step 4: Generate responses for high-priority posts
    print(f"\n{'='*60}")
    print("STEP 4: GENERATING RESPONSE DRAFTS")
    print(f"{'='*60}")
    
    high_priority = [c for c in classified if c.get("classification", {}).get("priority_score", 0) >= 50]
    print(f"Generating responses for {len(high_priority)} high-priority opportunities...")
    
    for i, opp in enumerate(high_priority[:15]):  # Limit to top 15
        print(f"  [{i+1}/{min(15, len(high_priority))}] Drafting response for: {opp['title'][:40]}...")
        try:
            response = generate_response(client, opp, opp.get("classification", {}))
            opp["draft_response"] = response
        except Exception as e:
            print(f"    Error: {str(e)[:40]}")
            opp["draft_response"] = None
    
    # Add timestamp
    for opp in classified:
        opp["processed_at"] = datetime.now().isoformat()
    
    return classified


def print_summary(results):
    """Print a summary of the results"""
    
    print("\n" + "="*70)
    print("  PIPELINE RESULTS SUMMARY")
    print("="*70)
    
    total = len(results)
    high_priority = [r for r in results if r.get("classification", {}).get("priority_score", 0) >= 70]
    medium_priority = [r for r in results if 50 <= r.get("classification", {}).get("priority_score", 0) < 70]
    should_respond = [r for r in results if r.get("classification", {}).get("should_respond", False)]
    has_response = [r for r in results if r.get("draft_response")]
    
    # Overall stats
    print(f"\n📊 OVERALL STATISTICS:")
    print(f"   Total opportunities found: {total}")
    print(f"   High priority (70+):       {len(high_priority)}")
    print(f"   Medium priority (50-69):   {len(medium_priority)}")
    print(f"   Should respond:            {len(should_respond)}")
    print(f"   Responses drafted:         {len(has_response)}")
    
    # Platform breakdown
    platforms = {}
    for r in results:
        p = r.get("platform", "other")
        platforms[p] = platforms.get(p, 0) + 1
    
    print(f"\n📱 PLATFORM BREAKDOWN:")
    for platform, count in sorted(platforms.items(), key=lambda x: -x[1]):
        print(f"   {platform}: {count}")
    
    # Intent breakdown
    intents = {}
    for r in results:
        intent = r.get("classification", {}).get("intent", "unknown")
        intents[intent] = intents.get(intent, 0) + 1
    
    print(f"\n🎯 INTENT BREAKDOWN:")
    for intent, count in sorted(intents.items(), key=lambda x: -x[1]):
        print(f"   {intent}: {count}")
    
    # Sentiment breakdown
    sentiments = {}
    for r in results:
        sentiment = r.get("classification", {}).get("sentiment", "unknown")
        sentiments[sentiment] = sentiments.get(sentiment, 0) + 1
    
    print(f"\n😀 SENTIMENT BREAKDOWN:")
    for sentiment, count in sorted(sentiments.items(), key=lambda x: -x[1]):
        emoji = {"positive": "😊", "negative": "😤", "neutral": "😐"}.get(sentiment, "❓")
        print(f"   {emoji} {sentiment}: {count}")
    
    # Top opportunities table
    print(f"\n🔝 TOP 10 OPPORTUNITIES:")
    print("-" * 70)
    
    table_data = []
    for i, r in enumerate(results[:10]):
        c = r.get("classification", {})
        table_data.append([
            i + 1,
            c.get("priority_score", 0),
            r.get("platform", "?")[:6],
            c.get("intent", "?")[:15],
            r.get("title", "")[:40] + "..."
        ])
    
    print(tabulate(table_data, headers=["#", "Priority", "Platform", "Intent", "Title"], tablefmt="simple"))
    
    # Sample response
    if has_response:
        print(f"\n📝 SAMPLE RESPONSE DRAFT:")
        print("-" * 70)
        sample = has_response[0]
        print(f"Post: {sample.get('title', '')[:60]}...")
        print(f"Platform: {sample.get('platform', '')}")
        print(f"Priority: {sample.get('classification', {}).get('priority_score', 0)}")
        print(f"\nDraft Response:")
        print("-" * 40)
        print(sample.get("draft_response", "No response generated")[:500])
        if len(sample.get("draft_response", "")) > 500:
            print("...")


def save_results(results, filename="community_queue.json"):
    """Save results to JSON file"""
    
    output_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to: {filepath}")
    return filepath


def export_to_csv(results, filename="community_queue.csv"):
    """Export results to CSV for easy viewing"""
    
    import csv
    
    output_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Priority", "Platform", "Intent", "Relevance", "Sentiment",
            "Title", "URL", "Should Respond", "Has Draft"
        ])
        
        for r in results:
            c = r.get("classification", {})
            writer.writerow([
                c.get("priority_score", 0),
                r.get("platform", ""),
                c.get("intent", ""),
                c.get("relevance_score", 0),
                c.get("sentiment", ""),
                r.get("title", "")[:100],
                r.get("url", ""),
                c.get("should_respond", False),
                bool(r.get("draft_response"))
            ])
    
    print(f"📊 CSV exported to: {filepath}")
    return filepath


def main():
    """Main entry point"""
    
    print("\n" + "🧩"*35)
    print("\n  JIGSAWSTACK COMMUNITY ENGINE MVP")
    print("  ================================")
    print("  Built for JigsawStack GTM Engineer Interview")
    print("  Powered 100% by JigsawStack APIs")
    print("\n" + "🧩"*35)
    
    # Initialize client
    print("\n🔑 Initializing JigsawStack client...")
    client = init_client()
    print("   ✓ Client initialized successfully")
    
    # Run the pipeline
    # Using 10 queries for demo (adjust for full run)
    results = run_pipeline(
        client, 
        num_queries=10,      # Use 10 queries for demo
        scrape_details=False  # Skip detailed scraping for speed
    )
    
    if results:
        # Print summary
        print_summary(results)
        
        # Save results
        save_results(results)
        export_to_csv(results)
        
        # Final message
        print("\n" + "="*70)
        print("  PIPELINE COMPLETE!")
        print("="*70)
        print(f"\n✅ Processed {len(results)} opportunities")
        print(f"✅ Found {len([r for r in results if r.get('classification', {}).get('priority_score', 0) >= 70])} high-priority posts")
        print(f"✅ Generated {len([r for r in results if r.get('draft_response')])} response drafts")
        print(f"\n📂 Check community_queue.json for full data")
        print(f"📂 Check community_queue.csv for spreadsheet view")
        
    else:
        print("\n❌ No results to process")
    
    print("\n" + "🧩"*35 + "\n")


if __name__ == "__main__":
    main()
