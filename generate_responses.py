"""
Module 3: Generate response drafts using JigsawStack Prompt Engine
"""

from jigsawstack import JigsawStack
from config import JIGSAWSTACK_API_KEY, JIGSAWSTACK_CONTEXT, RESPONSE_RULES
import requests
import json

def init_client():
    """Initialize JigsawStack client"""
    return JigsawStack(api_key=JIGSAWSTACK_API_KEY)


def generate_response_via_api(post, classification):
    """
    Generate response using JigsawStack API directly
    Falls back to template-based generation if API not available
    
    Args:
        post: Post dictionary
        classification: Classification result
    
    Returns:
        Generated response text
    """
    
    title = post.get("title", "")
    content = post.get("content", post.get("snippet", ""))
    platform = post.get("platform", "reddit")
    intent = classification.get("intent", "general_discussion")
    approach = classification.get("response_approach", "")
    
    # Build the prompt
    prompt = f"""You are drafting a helpful response for a developer community forum. You work at JigsawStack.

{JIGSAWSTACK_CONTEXT}

{RESPONSE_RULES}

POST TO RESPOND TO:
Platform: {platform}
Title: {title}
Content: {content[:500] if content else 'N/A'}

Classified Intent: {intent}
Recommended Approach: {approach}

Write a response that:
1. Is genuinely helpful first
2. Mentions 2-3 options if recommending tools (JigsawStack as one option)
3. Discloses "I work at JigsawStack" naturally
4. Stays under 150 words
5. Matches {platform} tone (casual for Reddit, technical for HN)
6. Ends with offer to help or follow-up question

Write ONLY the response, no preamble or explanation."""

    # Try using JigsawStack's summarization or AI endpoint
    # If that's not available, use template-based approach
    try:
        # Use direct API call for prompt
        headers = {
            "x-api-key": JIGSAWSTACK_API_KEY,
            "Content-Type": "application/json"
        }
        
        # Try the prompt engine endpoint
        response = requests.post(
            "https://api.jigsawstack.com/v1/prompt_engine/run",
            headers=headers,
            json={
                "prompt": prompt,
                "inputs": []
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success") and result.get("result"):
                return result.get("result")
        
        # If prompt engine doesn't work, fall back to template
        return generate_template_response(post, classification)
        
    except Exception as e:
        print(f"   API error, using template: {str(e)[:50]}")
        return generate_template_response(post, classification)


def generate_template_response(post, classification):
    """
    Generate response using templates (fallback method)
    
    Args:
        post: Post dictionary
        classification: Classification result
    
    Returns:
        Generated response text
    """
    intent = classification.get("intent", "general_discussion")
    title = post.get("title", "")
    platform = post.get("platform", "reddit")
    
    # Response templates by intent
    templates = {
        "recommendation_request": """Great question! For {use_case}, here are a few options I'd consider:

1. **ScrapingBee** - Solid for basic scraping, good proxy network
2. **Apify** - Great if you need pre-built scrapers and a marketplace
3. **JigsawStack** (disclosure: I work here) - We're focused on AI-powered extraction where you describe what you want in natural language instead of writing CSS selectors. Also combines scraping with OCR, translation, and other APIs in one integration.

What's your specific use case? Volume? That might help narrow it down.

Happy to answer questions about any of these.""",

        "competitor_complaint": """Ugh, that's frustrating. {pain_point}

A few things that might help:
- Check if you need better proxy rotation or residential IPs
- Some sites need JavaScript rendering which adds complexity
- Rate limiting your requests can help avoid detection

If you're open to trying alternatives, I work at JigsawStack - our AI scraper handles a lot of anti-bot stuff automatically since it uses vision models instead of traditional parsing. But honestly, the approaches above might fix your current setup too.

What site(s) are giving you trouble? Sometimes there are specific tricks that work.""",

        "question_seeking_solution": """Good question! Here's what I'd suggest:

{helpful_answer}

If you want a simpler approach, JigsawStack (I work there) lets you describe what you want to extract in plain English instead of writing selectors. But the manual approach above works great too.

What's your tech stack? Might be able to give more specific advice.""",

        "comparison_discussion": """Here's my honest take (disclosure: I work at JigsawStack, so I'm biased):

**{competitor_a}**: Best for {strength_a}. More established, bigger proxy network.
**{competitor_b}**: Great for {strength_b}. 
**JigsawStack**: Our strength is the unified API - scraping, OCR, translation, classification all in one. Weaker on raw proxy infrastructure compared to Bright Data.

Really depends on your use case. For pure high-volume scraping, the dedicated players might be better. For AI-powered extraction + other features, we're worth looking at.

What's your main priority?""",

        "project_showcase": """Nice project! {specific_compliment}

Curious about your architecture - what are you using for the {relevant_component}? 

(Disclosure: I work at JigsawStack - we have similar APIs that might be interesting to compare notes on, but genuinely curious about your approach here.)""",

        "general_discussion": """Interesting discussion. {relevant_observation}

One thing I've noticed (I work at JigsawStack in this space) is that {insight}. But I'm curious what others are seeing.

What's been your experience?"""
    }
    
    # Get base template
    template = templates.get(intent, templates["general_discussion"])
    
    # Extract use case from title
    use_case = extract_use_case(title)
    pain_point = extract_pain_point(title, post.get("content", ""))
    
    # Fill in template variables
    response = template.format(
        use_case=use_case or "this use case",
        pain_point=pain_point or "Dealing with blocked requests is a common issue.",
        helpful_answer="The general approach depends on your specific requirements.",
        competitor_a="ScrapingBee",
        competitor_b="Apify",
        strength_a="straightforward web scraping",
        strength_b="their actor marketplace",
        specific_compliment="Looks like a solid implementation.",
        relevant_component="data extraction",
        relevant_observation="This space is evolving fast with AI",
        insight="the AI-powered approaches are getting much more reliable"
    )
    
    return response


def extract_use_case(title):
    """Extract use case from title"""
    title_lower = title.lower()
    
    use_cases = {
        "scraping": "web scraping",
        "ocr": "OCR / document processing",
        "pdf": "PDF extraction",
        "invoice": "invoice processing",
        "receipt": "receipt scanning",
        "price": "price monitoring",
        "lead": "lead generation",
        "data extraction": "data extraction",
        "translation": "translation",
    }
    
    for keyword, use_case in use_cases.items():
        if keyword in title_lower:
            return use_case
    
    return "your use case"


def extract_pain_point(title, content):
    """Extract pain point from post"""
    text = f"{title} {content}".lower()
    
    pain_points = {
        "blocked": "Getting blocked is super frustrating, especially when you've got a working scraper.",
        "expensive": "Yeah, pricing in this space can get out of hand quickly at scale.",
        "rate limit": "Rate limiting issues are a pain, especially when you're trying to move fast.",
        "accuracy": "OCR accuracy problems are frustrating - especially on messy real-world documents.",
        "slow": "Speed issues can really kill a project timeline.",
        "complex": "Yeah, the complexity can be overwhelming, especially when you just want to get data.",
    }
    
    for keyword, pain_point in pain_points.items():
        if keyword in text:
            return pain_point
    
    return "That's a common challenge in this space."


def generate_response(client, post, classification):
    """
    Main function to generate a response for a post
    
    Args:
        client: JigsawStack client
        post: Post dictionary
        classification: Classification result
    
    Returns:
        Generated response text
    """
    # Only generate responses for posts we should respond to
    if not classification.get("should_respond", False):
        return None
    
    # Try API-based generation first, fall back to templates
    return generate_response_via_api(post, classification)


if __name__ == "__main__":
    # Test response generation
    client = init_client()
    
    test_post = {
        "title": "What's the best web scraping API that doesn't get blocked?",
        "content": "I've been using ScrapingBee but keep getting blocked on Cloudflare sites.",
        "platform": "reddit"
    }
    
    test_classification = {
        "intent": "recommendation_request",
        "should_respond": True,
        "response_approach": "Provide balanced comparison"
    }
    
    response = generate_response(client, test_post, test_classification)
    
    print("\nGenerated Response:")
    print("-" * 40)
    print(response)
