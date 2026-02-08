"""
Sample data for testing the pipeline when API is not accessible
This simulates what the Web Search API would return
"""

SAMPLE_OPPORTUNITIES = [
    {
        "title": "What's the best web scraping API that doesn't get blocked?",
        "url": "https://www.reddit.com/r/webdev/comments/abc123/whats_the_best_web_scraping_api",
        "snippet": "I've been using ScrapingBee but keep getting blocked on Cloudflare sites. Looking for alternatives that can handle anti-bot protection better.",
        "platform": "reddit",
        "source_query": "best web scraping API reddit"
    },
    {
        "title": "OCR API recommendation for invoice processing",
        "url": "https://www.reddit.com/r/SaaS/comments/def456/ocr_api_recommendation",
        "snippet": "Building an invoice processing tool and need a reliable OCR API. AWS Textract is too expensive for my volume. Any alternatives?",
        "platform": "reddit",
        "source_query": "OCR API recommendation reddit"
    },
    {
        "title": "ScrapingBee keeps getting blocked - frustrated",
        "url": "https://www.reddit.com/r/webscraping/comments/ghi789/scrapingbee_keeps_getting_blocked",
        "snippet": "I'm paying $50/month for ScrapingBee and it still can't handle basic Cloudflare sites. This is ridiculous. What else can I try?",
        "platform": "reddit",
        "source_query": "ScrapingBee alternative reddit"
    },
    {
        "title": "Show HN: I built an AI-powered document extraction tool",
        "url": "https://news.ycombinator.com/item?id=12345",
        "snippet": "After struggling with traditional OCR, I built a tool that uses vision models to extract data from any document format.",
        "platform": "hackernews",
        "source_query": "document extraction API developer"
    },
    {
        "title": "Apify vs Bright Data vs ScrapingBee - which should I use?",
        "url": "https://www.reddit.com/r/startups/comments/jkl012/apify_vs_bright_data",
        "snippet": "Starting a price monitoring SaaS and need to decide on a scraping provider. Looking for reliability and reasonable pricing.",
        "platform": "reddit",
        "source_query": "Apify alternative web scraping"
    },
    {
        "title": "How do you handle scraping sites with Cloudflare protection?",
        "url": "https://news.ycombinator.com/item?id=23456",
        "snippet": "Every scraping solution I've tried gets blocked eventually. Is there a reliable way to scrape protected sites?",
        "platform": "hackernews",
        "source_query": "web scraping without getting blocked"
    },
    {
        "title": "Best PDF to text extraction API?",
        "url": "https://www.reddit.com/r/programming/comments/mno345/best_pdf_to_text_api",
        "snippet": "Need to extract text and tables from PDFs programmatically. Tried PyPDF but it's not handling complex layouts well.",
        "platform": "reddit",
        "source_query": "PDF to text API comparison"
    },
    {
        "title": "AWS Textract pricing is insane - alternatives?",
        "url": "https://www.reddit.com/r/aws/comments/pqr678/textract_pricing_alternatives",
        "snippet": "Processing 10k documents/month and Textract is costing us $500+. There has to be a cheaper option that's still accurate.",
        "platform": "reddit",
        "source_query": "AWS Textract alternative OCR"
    },
    {
        "title": "Receipt scanning for expense tracking - API recommendations",
        "url": "https://www.reddit.com/r/SaaS/comments/stu901/receipt_scanning_api",
        "snippet": "Building an expense tracking app. Need OCR that handles crumpled receipts, different formats, and can extract key fields.",
        "platform": "reddit",
        "source_query": "OCR API recommendation reddit"
    },
    {
        "title": "The state of web scraping APIs in 2025",
        "url": "https://news.ycombinator.com/item?id=34567",
        "snippet": "With AI getting better, how are scraping APIs evolving? Curious about the latest approaches to handle anti-bot protection.",
        "platform": "hackernews",
        "source_query": "best web scraping API reddit"
    },
    {
        "title": "Google Vision vs Azure vs AWS for OCR - which is most accurate?",
        "url": "https://www.reddit.com/r/MachineLearning/comments/vwx234/google_vision_vs_azure_ocr",
        "snippet": "Running a benchmark on OCR services for handwritten documents. Anyone have experience with accuracy comparisons?",
        "platform": "reddit",
        "source_query": "OCR API recommendation reddit"
    },
    {
        "title": "Need help with lead generation scraping",
        "url": "https://www.reddit.com/r/Entrepreneur/comments/yza567/lead_generation_scraping",
        "snippet": "Want to scrape company directories for B2B leads. What's the best approach that won't get my IP banned?",
        "platform": "reddit",
        "source_query": "best API for scraping websites"
    },
    {
        "title": "Bright Data is great but expensive - cheaper alternatives?",
        "url": "https://www.reddit.com/r/webscraping/comments/bcd890/bright_data_alternatives",
        "snippet": "Love Bright Data's proxy network but it's eating into our margins. Anyone found something comparable at lower cost?",
        "platform": "reddit",
        "source_query": "ScrapingBee alternative reddit"
    },
    {
        "title": "How to extract tables from images accurately?",
        "url": "https://stackoverflow.com/questions/12345678/extract-tables-from-images",
        "snippet": "Using OpenCV and Tesseract but accuracy is terrible on complex tables. Any better approaches?",
        "platform": "stackoverflow",
        "source_query": "image to text OCR API"
    },
    {
        "title": "Building a price monitoring tool - architecture advice",
        "url": "https://www.reddit.com/r/SideProject/comments/efg123/price_monitoring_architecture",
        "snippet": "Starting a competitor price tracking SaaS. Need to scrape 1000s of product pages daily. What stack should I use?",
        "platform": "reddit",
        "source_query": "best API for scraping websites"
    },
]

# Sample sentiment analysis results (simulating JigsawStack API responses)
SAMPLE_SENTIMENTS = {
    "frustrated": {
        "sentiment": "negative",
        "emotion": "frustration",
        "score": 0.85
    },
    "curious": {
        "sentiment": "neutral",
        "emotion": "curiosity",
        "score": 0.6
    },
    "positive": {
        "sentiment": "positive",
        "emotion": "satisfaction",
        "score": 0.75
    }
}
