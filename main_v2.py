#!/usr/bin/env python3
"""
JigsawStack Community Engine MVP - V2
=====================================
Now with FRESH posts from Reddit & HN direct APIs!

Built for the JigsawStack GTM Engineer interview.
"""

import json
import os
from datetime import datetime
from tabulate import tabulate

from jigsawstack import JigsawStack
from config import JIGSAWSTACK_API_KEY
from search_opportunities_v2 import search_for_fresh_opportunities
from classify_posts import classify_post, analyze_sentiment
from generate_responses import generate_response

def init_client():
    """Initialize JigsawStack client"""
    return JigsawStack(api_key=JIGSAWSTACK_API_KEY)


def run_pipeline(client):
    """
    Run the full community monitoring pipeline with FRESH posts
    """
    
    print("\n" + "="*70)
    print("  JIGSAWSTACK COMMUNITY ENGINE MVP v2")
    print("  Now with FRESH posts! 🔥")
    print("="*70)
    print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Step 1: Search for FRESH opportunities (Reddit + HN direct)
    opportunities = search_for_fresh_opportunities()
    
    if not opportunities:
        print("\nNo opportunities found.")
        return []
    
    # Step 2: Classify each opportunity using JigsawStack Sentiment API
    print(f"\n{'='*60}")
    print("STEP 2: CLASSIFYING OPPORTUNITIES")
    print(f"{'='*60}")
    print("Using JigsawStack Sentiment API + intent analysis...")
    
    classified = []
    for i, opp in enumerate(opportunities):
        print(f"  [{i+1}/{len(opportunities)}] {opp['title'][:45]}...")
        try:
            result = classify_post(client, opp)
            classified.append(result)
        except Exception as e:
            print(f"    Error: {str(e)[:40]}")
            # Fallback classification
            opp["classification"] = {
                "intent": "unknown",
                "relevance_score": 5,
                "priority_score": 50,
                "should_respond": True,
                "sentiment": "neutral"
            }
            classified.append(opp)
    
    # Sort by priority (but also factor in recency)
    for c in classified:
        # Boost priority for very fresh posts
        age_days = c.get("age_days", 30)
        if age_days <= 3:
            c["classification"]["priority_score"] += 15  # Big boost for < 3 days
        elif age_days <= 7:
            c["classification"]["priority_score"] += 10  # Boost for < 1 week
        elif age_days <= 14:
            c["classification"]["priority_score"] += 5   # Small boost for < 2 weeks
        
        # Cap at 100
        c["classification"]["priority_score"] = min(100, c["classification"]["priority_score"])
    
    classified.sort(key=lambda x: x.get("classification", {}).get("priority_score", 0), reverse=True)
    
    # Step 3: Generate responses for high-priority posts
    print(f"\n{'='*60}")
    print("STEP 3: GENERATING RESPONSE DRAFTS")
    print(f"{'='*60}")
    
    high_priority = [c for c in classified if c.get("classification", {}).get("priority_score", 0) >= 50]
    print(f"Generating responses for {len(high_priority)} high-priority opportunities...")
    
    for i, opp in enumerate(high_priority[:20]):  # Top 20
        print(f"  [{i+1}/{min(20, len(high_priority))}] {opp['title'][:40]}...")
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
    
    # Freshness breakdown
    fresh_7d = len([r for r in results if r.get("age_days", 99) <= 7])
    fresh_14d = len([r for r in results if 7 < r.get("age_days", 99) <= 14])
    fresh_30d = len([r for r in results if 14 < r.get("age_days", 99) <= 30])
    
    print(f"\n📅 FRESHNESS BREAKDOWN:")
    print(f"   Last 7 days:    {fresh_7d}")
    print(f"   8-14 days ago:  {fresh_14d}")
    print(f"   15-30 days ago: {fresh_30d}")
    
    # Platform breakdown
    platforms = {}
    for r in results:
        p = r.get("platform", "other")
        platforms[p] = platforms.get(p, 0) + 1
    
    print(f"\n📱 PLATFORM BREAKDOWN:")
    for platform, count in sorted(platforms.items(), key=lambda x: -x[1]):
        print(f"   {platform}: {count}")
    
    # Subreddit breakdown (if Reddit)
    subreddits = {}
    for r in results:
        if r.get("platform") == "reddit":
            sr = r.get("subreddit", "unknown")
            subreddits[sr] = subreddits.get(sr, 0) + 1
    
    if subreddits:
        print(f"\n🔴 TOP SUBREDDITS:")
        for sr, count in sorted(subreddits.items(), key=lambda x: -x[1])[:10]:
            print(f"   r/{sr}: {count}")
    
    # Intent breakdown
    intents = {}
    for r in results:
        intent = r.get("classification", {}).get("intent", "unknown")
        intents[intent] = intents.get(intent, 0) + 1
    
    print(f"\n🎯 INTENT BREAKDOWN:")
    for intent, count in sorted(intents.items(), key=lambda x: -x[1]):
        print(f"   {intent}: {count}")
    
    # Top opportunities table
    print(f"\n🔝 TOP 15 OPPORTUNITIES (sorted by priority + freshness):")
    print("-" * 80)
    
    table_data = []
    for i, r in enumerate(results[:15]):
        c = r.get("classification", {})
        age = r.get("age_days", "?")
        table_data.append([
            i + 1,
            c.get("priority_score", 0),
            f"{age}d",
            r.get("platform", "?")[:6],
            c.get("intent", "?")[:15],
            r.get("title", "")[:38] + "..."
        ])
    
    print(tabulate(table_data, headers=["#", "Priority", "Age", "Platform", "Intent", "Title"], tablefmt="simple"))
    
    # Sample response
    if has_response:
        print(f"\n📝 SAMPLE RESPONSE DRAFT (for freshest high-priority post):")
        print("-" * 70)
        
        # Find freshest post with response
        fresh_with_response = sorted(
            [r for r in results if r.get("draft_response")],
            key=lambda x: x.get("age_days", 99)
        )
        
        if fresh_with_response:
            sample = fresh_with_response[0]
            print(f"Post: {sample.get('title', '')[:60]}...")
            print(f"Platform: {sample.get('platform', '')} | r/{sample.get('subreddit', 'N/A')}")
            print(f"Age: {sample.get('age_days', '?')} days | Priority: {sample.get('classification', {}).get('priority_score', 0)}")
            print(f"URL: {sample.get('url', '')[:70]}")
            print(f"\nDraft Response:")
            print("-" * 40)
            print(sample.get("draft_response", "No response generated")[:600])
            if len(sample.get("draft_response", "")) > 600:
                print("...")


def save_results(results, filename="community_queue_fresh.json"):
    """Save results to JSON file"""
    
    output_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to: {filepath}")
    return filepath


def export_to_csv(results, filename="community_queue_fresh.csv"):
    """Export results to CSV"""
    
    import csv
    
    output_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Priority", "Age (days)", "Platform", "Subreddit", "Intent", 
            "Relevance", "Sentiment", "Score", "Comments",
            "Title", "URL", "Has Draft"
        ])
        
        for r in results:
            c = r.get("classification", {})
            writer.writerow([
                c.get("priority_score", 0),
                r.get("age_days", ""),
                r.get("platform", ""),
                r.get("subreddit", ""),
                c.get("intent", ""),
                c.get("relevance_score", 0),
                c.get("sentiment", ""),
                r.get("score", 0),
                r.get("num_comments", 0),
                r.get("title", "")[:100],
                r.get("url", ""),
                bool(r.get("draft_response"))
            ])
    
    print(f"📊 CSV exported to: {filepath}")
    return filepath


def main():
    """Main entry point"""
    
    print("\n" + "🧩"*35)
    print("\n  JIGSAWSTACK COMMUNITY ENGINE MVP v2")
    print("  ===================================")
    print("  Now with FRESH posts from Reddit & HN!")
    print("  Powered by JigsawStack APIs")
    print("\n" + "🧩"*35)
    
    # Initialize client
    print("\n🔑 Initializing JigsawStack client...")
    client = init_client()
    print("   ✓ Client initialized")
    
    # Run the pipeline
    results = run_pipeline(client)
    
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
        print(f"\n✅ Processed {len(results)} FRESH opportunities")
        print(f"✅ Found {len([r for r in results if r.get('classification', {}).get('priority_score', 0) >= 70])} high-priority posts")
        print(f"✅ Generated {len([r for r in results if r.get('draft_response')])} response drafts")
        print(f"\n📂 Check community_queue_fresh.json for full data")
        print(f"📂 Check community_queue_fresh.csv for spreadsheet view")
        
    else:
        print("\n❌ No results to process")
    
    print("\n" + "🧩"*35 + "\n")


if __name__ == "__main__":
    main()
