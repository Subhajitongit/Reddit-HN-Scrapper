"""
Configuration for JigsawStack Community Engine MVP
"""

# JigsawStack API Key
JIGSAWSTACK_API_KEY = "sk_e0c7a9d8f8badf269d7123e23db11f0c0f55639c3c2d5fe10c0b5af40cc8fde6f8a4feb82acb14c401f63411e245e67144b170d31f9832016fcb540e972a3a4b024DPy6UpwJB3Wedql55x"

# Search queries to find relevant community discussions
SEARCH_QUERIES = [
    # Direct intent - people looking for solutions
    "best web scraping API reddit",
    "OCR API recommendation reddit",
    "document extraction API developer",
    "web scraping without getting blocked",
    "PDF to text API comparison",
    "image to text OCR API",
    "best API for scraping websites",
    
    # Competitor mentions - potential switchers
    "ScrapingBee alternative reddit",
    "Apify alternative web scraping",
    "AWS Textract alternative OCR",
    "Bright Data alternative",
    "Google Vision API alternative",
    
    # Pain points - frustrated users
    "web scraping blocked cloudflare",
    "OCR accuracy problems",
    "scraping API too expensive",
    "rate limited web scraping",
    
    # Use cases - people building things
    "invoice processing API automation",
    "receipt scanning OCR developer",
    "lead generation web scraping",
    "price monitoring scraping API",
    
    # Hacker News specific
    "web scraping API site:news.ycombinator.com",
    "OCR API site:news.ycombinator.com",
]

# Intent categories for classification
INTENT_CATEGORIES = [
    "question_seeking_solution",      # How do I do X?
    "recommendation_request",         # What's the best tool for X?
    "competitor_complaint",           # X tool isn't working / too expensive
    "comparison_discussion",          # X vs Y vs Z
    "project_showcase",              # I built X using...
    "general_discussion",            # The state of X...
    "tutorial_or_guide",             # Here's how to do X
    "irrelevant"                     # Not related to our space
]

# JigsawStack product context for response generation
JIGSAWSTACK_CONTEXT = """
JigsawStack is a unified AI infrastructure platform offering 20+ APIs under one integration:

KEY PRODUCTS:
- AI Web Scraper: Describe what you want in natural language, no CSS selectors needed
- vOCR: Vision + OCR hybrid for ultra-high accuracy on messy documents (receipts, invoices, IDs)
- Web Search: AI-powered web search API
- Translation: 100+ languages
- Sentiment Analysis: Emotion detection with sentence-level breakdown
- Classification: Zero-shot classification for any category
- Text Summarization, Speech-to-Text, and more

DIFFERENTIATORS:
- Unified API: One integration for 20+ capabilities (vs juggling multiple vendors)
- Simple pricing: Token-based, no complex credit systems
- AI-native: Models trained for real-world messy data
- Developer-first: SDKs for Python, JS, Go, Ruby, PHP

PRICING:
- Free: 1M tokens/month
- Pro: $27/month for 8M tokens
- Enterprise: Custom pricing with SLAs

HONEST LIMITATIONS:
- Smaller than Bright Data for proxy network
- Newer company (less enterprise track record than AWS/Google)
"""

# Response generation rules
RESPONSE_RULES = """
RULES FOR COMMUNITY RESPONSES:
1. Be genuinely helpful FIRST - if JigsawStack isn't the best answer, don't force it
2. Include 2-3 options, with JigsawStack as ONE of them (not the only one)
3. ALWAYS disclose affiliation: "I work at JigsawStack" or "disclosure: I work there"
4. Never trash competitors - be respectful and balanced
5. Keep it concise - under 150 words ideally
6. End with an offer to help or a clarifying question
7. Match platform tone (Reddit is casual, HN is technical)
8. Include specific technical details when relevant
"""
