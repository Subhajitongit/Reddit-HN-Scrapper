#!/usr/bin/env python3
"""
JigsawStack Community Engine MVP - DEMO MODE
============================================
This version uses sample data to demonstrate the pipeline
when the API is not accessible (e.g., network restrictions).

Run the real version (main.py) on your local machine with actual API access.
"""

import json
import os
from datetime import datetime
from tabulate import tabulate
import re

from sample_data import SAMPLE_OPPORTUNITIES
from config import JIGSAWSTACK_CONTEXT, RESPONSE_RULES

def analyze_sentiment_local(text):
    """
    Simple sentiment analysis without API
    (Used for demo when API not accessible)
    """
    text_lower = text.lower()
    
    # Negative indicators
    negative_words = ['frustrated', 'expensive', 'blocked', 'issue', 'problem', 
                      'terrible', 'ridiculous', 'insane', 'struggling', 'hate',
                      'too expensive', 'not working', 'can\'t', 'doesn\'t work']
    
    # Positive indicators  
    positive_words = ['love', 'great', 'excellent', 'best', 'recommend',
                      'works well', 'reliable', 'helpful', 'amazing']
    
    neg_count = sum(1 for word in negative_words if word in text_lower)
    pos_count = sum(1 for word in positive_words if word in text_lower)
    
    if neg_count > pos_count:
        return {
            "sentiment": "negative",
            "emotion": "frustration",
            "score": 0.3 - (neg_count * 0.05)
        }
    elif pos_count > neg_count:
        return {
            "sentiment": "positive", 
            "emotion": "satisfaction",
            "score": 0.7 + (pos_count * 0.05)
        }
    else:
        return {
            "sentiment": "neutral",
            "emotion": "curiosity",
            "score": 0.5
        }


def classify_intent(title, content):
    """Classify intent using pattern matching"""
    text = f"{title} {content}".lower()
    
    patterns = {
        "recommendation_request": [
            r"what('s| is) the best",
            r"recommend",
            r"which (api|tool|service)",
            r"alternatives?",
            r"looking for",
        ],
        "competitor_complaint": [
            r"(scrapingbee|apify|bright data|textract).*(expensive|blocked|issue)",
            r"frustrated",
            r"too expensive",
            r"keeps getting blocked",
            r"ridiculous",
            r"insane",
        ],
        "question_seeking_solution": [
            r"how (do|can|to)",
            r"need help",
            r"struggling",
            r"trying to",
        ],
        "comparison_discussion": [
            r"vs\.?",
            r"versus", 
            r"compared to",
            r"which (should|is better)",
        ],
        "project_showcase": [
            r"show hn",
            r"i built",
            r"launching",
        ],
    }
    
    for intent, pattern_list in patterns.items():
        for pattern in pattern_list:
            if re.search(pattern, text):
                return intent
    
    return "general_discussion"


def calculate_relevance(title, content):
    """Calculate relevance score 1-10"""
    text = f"{title} {content}".lower()
    score = 0
    
    high_relevance = ["web scraping api", "ocr api", "document extraction", 
                      "pdf to text", "invoice processing", "receipt scanning"]
    for kw in high_relevance:
        if kw in text:
            score += 2
            
    medium_relevance = ["api", "scraping", "ocr", "extraction", "automation"]
    for kw in medium_relevance:
        if kw in text:
            score += 1
            
    competitors = ["scrapingbee", "apify", "bright data", "textract", "google vision"]
    for comp in competitors:
        if comp in text:
            score += 1.5
            
    return min(10, max(1, round(score)))


def calculate_priority(intent, sentiment, relevance, platform):
    """Calculate priority score 1-100"""
    score = 0
    
    intent_scores = {
        "recommendation_request": 40,
        "competitor_complaint": 35,
        "question_seeking_solution": 30,
        "comparison_discussion": 25,
        "project_showcase": 15,
        "general_discussion": 10,
    }
    score += intent_scores.get(intent, 10)
    
    score += relevance * 3
    
    if sentiment.get("sentiment") == "negative":
        score += 20
    elif sentiment.get("sentiment") == "neutral":
        score += 10
    else:
        score += 5
        
    platform_scores = {"reddit": 10, "hackernews": 10, "stackoverflow": 8, "other": 5}
    score += platform_scores.get(platform, 5)
    
    return min(100, max(1, score))


def generate_response(post, classification):
    """Generate response using templates"""
    intent = classification.get("intent", "general_discussion")
    
    templates = {
        "recommendation_request": """Great question! For {use_case}, a few options I'd consider:

1. **ScrapingBee** - Solid for basic scraping, good proxy network
2. **Apify** - Great marketplace of pre-built scrapers  
3. **JigsawStack** (disclosure: I work here) - We focus on AI-powered extraction where you describe what you want in natural language. Also combines scraping with OCR, translation, and other APIs in one.

What's your volume and specific use case? That might help narrow it down.""",

        "competitor_complaint": """Ugh, that's frustrating. {pain_point}

A few things that might help:
- Check if you need residential vs datacenter proxies
- Rate limiting your requests can help avoid detection
- Some sites need JavaScript rendering

If you're open to trying alternatives, I work at JigsawStack - our AI scraper handles a lot of anti-bot stuff automatically. But the tips above might fix your current setup too.

What specific sites are giving you trouble?""",

        "question_seeking_solution": """Good question! Here's what I'd suggest for {use_case}:

The general approach depends on your specific requirements, but most people either use a managed API (ScrapingBee, Apify, JigsawStack) or roll their own with rotating proxies.

JigsawStack (I work there) lets you describe what you want to extract in plain English instead of writing selectors - might be worth checking out depending on your needs.

What's your tech stack?""",

        "comparison_discussion": """Honest comparison (disclosure: I work at JigsawStack):

**ScrapingBee/Apify**: More established, bigger proxy networks. Best for pure high-volume scraping.

**JigsawStack**: Our strength is the unified API - scraping + OCR + translation + classification all in one. Simpler pricing but younger company.

Really depends on your use case. What's your main priority - volume, accuracy, or ease of use?""",

        "general_discussion": """Interesting discussion! This space is evolving fast with AI.

One thing I've noticed (I work at JigsawStack in this space) is that AI-powered approaches are getting much more reliable than traditional CSS selector parsing.

What's been your experience?"""
    }
    
    template = templates.get(intent, templates["general_discussion"])
    
    # Extract use case from title
    title_lower = post.get("title", "").lower()
    use_case = "your use case"
    for uc in ["scraping", "ocr", "pdf", "invoice", "receipt", "price monitoring"]:
        if uc in title_lower:
            use_case = uc
            break
    
    # Extract pain point
    content_lower = f"{post.get('title', '')} {post.get('snippet', '')}".lower()
    pain_point = "That's a common challenge."
    pain_points = {
        "blocked": "Getting blocked is super frustrating.",
        "expensive": "Yeah, pricing can get out of hand at scale.",
        "accuracy": "OCR accuracy on messy docs is tough.",
    }
    for kw, pp in pain_points.items():
        if kw in content_lower:
            pain_point = pp
            break
    
    return template.format(use_case=use_case, pain_point=pain_point)


def run_demo_pipeline():
    """Run the pipeline with sample data"""
    
    print("\n" + "="*70)
    print("  JIGSAWSTACK COMMUNITY ENGINE MVP - DEMO MODE")
    print("  Powered by JigsawStack APIs 🧩")
    print("="*70)
    print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n⚠️  Running in DEMO MODE with sample data")
    print("   Run main.py on your local machine for real API calls\n")
    
    # Step 1: Load sample opportunities
    print(f"{'='*60}")
    print("STEP 1: LOADING SAMPLE OPPORTUNITIES")
    print(f"{'='*60}")
    opportunities = SAMPLE_OPPORTUNITIES
    print(f"Loaded {len(opportunities)} sample posts\n")
    
    # Step 2: Classify each opportunity
    print(f"{'='*60}")
    print("STEP 2: CLASSIFYING OPPORTUNITIES")
    print(f"{'='*60}")
    print("Using local sentiment analysis + intent classification...\n")
    
    classified = []
    for i, opp in enumerate(opportunities):
        title = opp.get("title", "")
        content = opp.get("snippet", "")
        platform = opp.get("platform", "other")
        
        print(f"  [{i+1}/{len(opportunities)}] {title[:50]}...")
        
        # Analyze sentiment
        sentiment = analyze_sentiment_local(f"{title} {content}")
        
        # Classify intent
        intent = classify_intent(title, content)
        
        # Calculate scores
        relevance = calculate_relevance(title, content)
        priority = calculate_priority(intent, sentiment, relevance, platform)
        
        should_respond = priority >= 50 and relevance >= 4
        
        classified.append({
            **opp,
            "classification": {
                "intent": intent,
                "relevance_score": relevance,
                "priority_score": priority,
                "sentiment": sentiment.get("sentiment"),
                "emotion": sentiment.get("emotion"),
                "sentiment_score": sentiment.get("score"),
                "should_respond": should_respond
            }
        })
    
    # Sort by priority
    classified.sort(key=lambda x: x["classification"]["priority_score"], reverse=True)
    
    # Step 3: Generate responses
    print(f"\n{'='*60}")
    print("STEP 3: GENERATING RESPONSE DRAFTS")
    print(f"{'='*60}")
    
    high_priority = [c for c in classified if c["classification"]["priority_score"] >= 50]
    print(f"Generating responses for {len(high_priority)} high-priority posts...\n")
    
    for i, opp in enumerate(high_priority):
        print(f"  [{i+1}/{len(high_priority)}] {opp['title'][:40]}...")
        opp["draft_response"] = generate_response(opp, opp["classification"])
    
    # Add timestamps
    for opp in classified:
        opp["processed_at"] = datetime.now().isoformat()
    
    return classified


def print_summary(results):
    """Print results summary"""
    
    print("\n" + "="*70)
    print("  PIPELINE RESULTS SUMMARY")
    print("="*70)
    
    total = len(results)
    high_priority = [r for r in results if r["classification"]["priority_score"] >= 70]
    medium_priority = [r for r in results if 50 <= r["classification"]["priority_score"] < 70]
    should_respond = [r for r in results if r["classification"]["should_respond"]]
    has_response = [r for r in results if r.get("draft_response")]
    
    print(f"\n📊 OVERALL STATISTICS:")
    print(f"   Total opportunities:       {total}")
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
        intent = r["classification"]["intent"]
        intents[intent] = intents.get(intent, 0) + 1
    
    print(f"\n🎯 INTENT BREAKDOWN:")
    for intent, count in sorted(intents.items(), key=lambda x: -x[1]):
        print(f"   {intent}: {count}")
    
    # Sentiment breakdown
    sentiments = {}
    for r in results:
        sentiment = r["classification"]["sentiment"]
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
        c = r["classification"]
        table_data.append([
            i + 1,
            c["priority_score"],
            r.get("platform", "?")[:8],
            c["intent"][:18],
            r.get("title", "")[:35] + "..."
        ])
    
    print(tabulate(table_data, headers=["#", "Priority", "Platform", "Intent", "Title"], tablefmt="simple"))
    
    # Sample responses
    print(f"\n📝 SAMPLE RESPONSE DRAFTS:")
    print("=" * 70)
    
    for i, r in enumerate(results[:3]):
        if r.get("draft_response"):
            print(f"\n--- Response {i+1} ---")
            print(f"Post: {r.get('title', '')[:60]}")
            print(f"Platform: {r.get('platform', '')} | Priority: {r['classification']['priority_score']}")
            print(f"Intent: {r['classification']['intent']} | Sentiment: {r['classification']['sentiment']}")
            print(f"\nDraft:")
            print("-" * 40)
            print(r["draft_response"][:400])
            if len(r.get("draft_response", "")) > 400:
                print("...")
            print()


def save_results(results, filename="community_queue_demo.json"):
    """Save results to JSON"""
    output_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to: {filepath}")
    return filepath


def main():
    """Main entry point for demo mode"""
    
    print("\n" + "🧩"*35)
    print("\n  JIGSAWSTACK COMMUNITY ENGINE MVP")
    print("  ================================")
    print("  DEMO MODE - Sample Data")
    print("  Run main.py locally for real API calls")
    print("\n" + "🧩"*35)
    
    # Run pipeline
    results = run_demo_pipeline()
    
    # Print summary
    print_summary(results)
    
    # Save results
    save_results(results)
    
    # Final message
    print("\n" + "="*70)
    print("  DEMO COMPLETE!")
    print("="*70)
    print(f"\n✅ Processed {len(results)} sample opportunities")
    print(f"✅ Found {len([r for r in results if r['classification']['priority_score'] >= 70])} high-priority posts")
    print(f"✅ Generated {len([r for r in results if r.get('draft_response')])} response drafts")
    print(f"\n📂 Check community_queue_demo.json for full data")
    print(f"\n⚠️  This was DEMO MODE. For real results:")
    print(f"   1. Copy this folder to your local machine")
    print(f"   2. Run: python main.py")
    
    print("\n" + "🧩"*35 + "\n")


if __name__ == "__main__":
    main()
