"""
Module 2: Classify posts using JigsawStack Sentiment & custom analysis
"""

from jigsawstack import JigsawStack
from config import JIGSAWSTACK_API_KEY, INTENT_CATEGORIES
import json
import re

def init_client():
    """Initialize JigsawStack client"""
    return JigsawStack(api_key=JIGSAWSTACK_API_KEY)


def analyze_sentiment(client, text):
    """
    Use JigsawStack Sentiment API to analyze emotional tone
    
    Args:
        client: JigsawStack client
        text: Text to analyze
    
    Returns:
        Sentiment analysis result
    """
    try:
        # Truncate text if too long
        text = text[:2000] if len(text) > 2000 else text
        
        result = client.ai.sentiment({
            "text": text
        })
        
        return {
            "success": True,
            "sentiment": result.get("sentiment", {}).get("sentiment", "neutral"),
            "emotion": result.get("sentiment", {}).get("emotion", "unknown"),
            "score": result.get("sentiment", {}).get("score", 0.5),
            "sentences": result.get("sentiment", {}).get("sentences", [])
        }
        
    except Exception as e:
        return {
            "success": False,
            "sentiment": "neutral",
            "emotion": "unknown",
            "score": 0.5,
            "error": str(e)
        }


def classify_intent(title, content, snippet=""):
    """
    Classify the intent of a post using keyword analysis
    (Simpler approach that doesn't require additional API calls)
    
    Args:
        title: Post title
        content: Post content
        snippet: Search snippet
    
    Returns:
        Intent classification
    """
    text = f"{title} {content} {snippet}".lower()
    
    # Intent detection patterns
    patterns = {
        "recommendation_request": [
            r"what('s| is) the best",
            r"recommend",
            r"suggestion",
            r"looking for",
            r"any good",
            r"which (api|tool|service)",
            r"what do you use",
            r"alternatives? to",
        ],
        "question_seeking_solution": [
            r"how (do|can|to)",
            r"help me",
            r"struggling with",
            r"trying to",
            r"need to",
            r"want to",
            r"is there a way",
            r"anyone know",
        ],
        "competitor_complaint": [
            r"(scrapingbee|apify|bright data|textract|diffbot).*(not working|expensive|blocked|slow|issue|problem)",
            r"frustrated with",
            r"giving up on",
            r"switching from",
            r"alternative.*(because|since)",
            r"too expensive",
            r"keeps getting blocked",
        ],
        "comparison_discussion": [
            r"vs\.?",
            r"versus",
            r"compared to",
            r"difference between",
            r"better.*(than|or)",
            r"which one",
        ],
        "project_showcase": [
            r"i (built|made|created)",
            r"show hn",
            r"launching",
            r"my (project|tool|app)",
            r"just released",
            r"check out",
        ],
        "tutorial_or_guide": [
            r"guide",
            r"tutorial",
            r"how i",
            r"step by step",
            r"learn",
        ]
    }
    
    # Check each pattern
    scores = {intent: 0 for intent in patterns}
    
    for intent, pattern_list in patterns.items():
        for pattern in pattern_list:
            if re.search(pattern, text):
                scores[intent] += 1
    
    # Get highest scoring intent
    max_score = max(scores.values())
    if max_score == 0:
        return "general_discussion"
    
    # Return the intent with highest score
    for intent, score in scores.items():
        if score == max_score:
            return intent
    
    return "general_discussion"


def calculate_relevance(title, content, snippet=""):
    """
    Calculate relevance score (1-10) for JigsawStack
    
    Args:
        title: Post title
        content: Post content
        snippet: Search snippet
    
    Returns:
        Relevance score 1-10
    """
    text = f"{title} {content} {snippet}".lower()
    
    score = 0
    
    # High relevance keywords (+2 each)
    high_relevance = [
        "web scraping api", "ocr api", "document extraction",
        "pdf to text", "image to text", "scraping service",
        "vocr", "receipt scanning", "invoice processing"
    ]
    for keyword in high_relevance:
        if keyword in text:
            score += 2
    
    # Medium relevance keywords (+1 each)
    medium_relevance = [
        "api", "scraping", "ocr", "extraction", "automation",
        "developer", "sdk", "integration", "data extraction",
        "sentiment", "translation", "classification"
    ]
    for keyword in medium_relevance:
        if keyword in text:
            score += 1
    
    # Competitor mentions (+1.5 each - shows market awareness)
    competitors = [
        "scrapingbee", "apify", "bright data", "textract",
        "google vision", "azure", "diffbot", "parsehub"
    ]
    for comp in competitors:
        if comp in text:
            score += 1.5
    
    # Cap at 10
    return min(10, max(1, round(score)))


def calculate_priority(intent, sentiment, relevance, platform):
    """
    Calculate overall priority score (1-100)
    
    Args:
        intent: Classified intent
        sentiment: Sentiment analysis result
        relevance: Relevance score
        platform: Platform (reddit, hackernews, etc)
    
    Returns:
        Priority score 1-100
    """
    score = 0
    
    # Intent scoring (0-40 points)
    intent_scores = {
        "recommendation_request": 40,
        "competitor_complaint": 35,
        "question_seeking_solution": 30,
        "comparison_discussion": 25,
        "project_showcase": 15,
        "tutorial_or_guide": 10,
        "general_discussion": 5,
        "irrelevant": 0
    }
    score += intent_scores.get(intent, 5)
    
    # Relevance scoring (0-30 points)
    score += relevance * 3
    
    # Sentiment bonus (0-20 points)
    # Negative sentiment = frustrated users more likely to switch
    if sentiment.get("sentiment") == "negative":
        score += 20
    elif sentiment.get("sentiment") == "neutral":
        score += 10
    else:
        score += 5
    
    # Platform bonus (0-10 points)
    platform_scores = {
        "reddit": 10,
        "hackernews": 10,
        "stackoverflow": 8,
        "devto": 6,
        "other": 4
    }
    score += platform_scores.get(platform, 4)
    
    return min(100, max(1, score))


def classify_post(client, post):
    """
    Full classification pipeline for a single post
    
    Args:
        client: JigsawStack client
        post: Post dictionary from search
    
    Returns:
        Post with classification data added
    """
    title = post.get("title", "")
    content = post.get("content", post.get("snippet", ""))
    snippet = post.get("snippet", "")
    platform = post.get("platform", "other")
    
    # Analyze sentiment using JigsawStack
    text_to_analyze = f"{title}. {content}" if content else title
    sentiment = analyze_sentiment(client, text_to_analyze)
    
    # Classify intent using pattern matching
    intent = classify_intent(title, content, snippet)
    
    # Calculate relevance
    relevance = calculate_relevance(title, content, snippet)
    
    # Calculate priority
    priority = calculate_priority(intent, sentiment, relevance, platform)
    
    # Determine if we should respond
    should_respond = (
        priority >= 40 and 
        intent != "irrelevant" and
        relevance >= 4
    )
    
    return {
        **post,
        "classification": {
            "intent": intent,
            "relevance_score": relevance,
            "priority_score": priority,
            "sentiment": sentiment.get("sentiment", "neutral"),
            "emotion": sentiment.get("emotion", "unknown"),
            "sentiment_score": sentiment.get("score", 0.5),
            "should_respond": should_respond,
            "response_approach": get_response_approach(intent, sentiment)
        }
    }


def get_response_approach(intent, sentiment):
    """
    Generate approach notes based on intent and sentiment
    """
    approaches = {
        "recommendation_request": "Provide balanced comparison with 2-3 options. Mention JigsawStack's unified API advantage.",
        "competitor_complaint": "Empathize first, don't trash competitor. Offer JigsawStack as alternative if relevant.",
        "question_seeking_solution": "Give helpful answer first. Mention JigsawStack only if naturally fits.",
        "comparison_discussion": "Be balanced and honest. Acknowledge where competitors are stronger.",
        "project_showcase": "Show genuine interest. Ask follow-up questions. Only mention JigsawStack if relevant.",
        "tutorial_or_guide": "Add value with additional tips. Mention JigsawStack only if directly applicable.",
        "general_discussion": "Contribute thoughtfully. Light touch on JigsawStack if any."
    }
    
    approach = approaches.get(intent, "Be helpful and genuine.")
    
    # Add sentiment-specific notes
    if sentiment.get("sentiment") == "negative":
        approach += " User seems frustrated - be extra empathetic."
    
    return approach


if __name__ == "__main__":
    # Test classification
    client = init_client()
    
    test_post = {
        "title": "What's the best web scraping API that doesn't get blocked?",
        "content": "I've been using ScrapingBee but keep getting blocked on Cloudflare sites. Looking for alternatives.",
        "snippet": "Looking for alternatives to ScrapingBee for web scraping",
        "platform": "reddit",
        "url": "https://reddit.com/test"
    }
    
    result = classify_post(client, test_post)
    
    print("\nClassification Result:")
    print(f"Intent: {result['classification']['intent']}")
    print(f"Relevance: {result['classification']['relevance_score']}/10")
    print(f"Priority: {result['classification']['priority_score']}/100")
    print(f"Sentiment: {result['classification']['sentiment']}")
    print(f"Should Respond: {result['classification']['should_respond']}")
    print(f"Approach: {result['classification']['response_approach']}")
