# JigsawStack Community Engine MVP

A working GTM system that monitors community discussions and generates response drafts — **powered 100% by JigsawStack APIs**.

Built for the JigsawStack GTM Engineer Interview.

## 🎯 What This Does

1. **Searches** for relevant community discussions using JigsawStack Web Search API
2. **Classifies** posts by intent and priority using JigsawStack Sentiment API
3. **Generates** response drafts for high-priority opportunities
4. **Outputs** a prioritized queue ready for human review

## 🧩 JigsawStack APIs Used

| API | Purpose |
|-----|---------|
| **Web Search** | Find Reddit/HN/Dev community discussions |
| **AI Scraper** | Extract full post content |
| **Sentiment Analysis** | Detect frustrated users and emotional tone |

## 📁 Project Structure

```
jigsawstack-gtm-mvp/
├── main.py                 # Main orchestration script
├── config.py               # Configuration and API key
├── search_opportunities.py # Web search module
├── classify_posts.py       # Classification module
├── generate_responses.py   # Response generation module
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the pipeline

```bash
python main.py
```

### 3. Check outputs

- `community_queue.json` - Full data with classifications and drafts
- `community_queue.csv` - Spreadsheet view for easy review

## 📊 Sample Output

```
📊 OVERALL STATISTICS:
   Total opportunities found: 45
   High priority (70+):       8
   Medium priority (50-69):   12
   Should respond:            15
   Responses drafted:         10

🎯 INTENT BREAKDOWN:
   recommendation_request: 12
   competitor_complaint: 8
   question_seeking_solution: 15
   comparison_discussion: 5
   general_discussion: 5

🔝 TOP 10 OPPORTUNITIES:
#  Priority  Platform  Intent               Title
1  85        reddit    competitor_complaint ScrapingBee keeps getting blocked...
2  78        reddit    recommendation       What's the best OCR API for...
3  72        hackernews question            How to scrape without getting...
```

## 🎤 Interview Demo Script

1. **Open with the insight:**
   > "I built this using JigsawStack's own APIs — eating your own dogfood."

2. **Show the architecture:**
   - Web Search → Find opportunities
   - Sentiment API → Classify and prioritize
   - Template + AI → Generate responses

3. **Run the demo:**
   ```bash
   python main.py
   ```

4. **Walk through results:**
   - Show high-priority posts
   - Explain classification logic
   - Review draft responses

5. **Key metrics to highlight:**
   - Number of opportunities found
   - Classification accuracy
   - Response quality

## 🔧 Configuration

Edit `config.py` to customize:

- `SEARCH_QUERIES` - What to search for
- `INTENT_CATEGORIES` - Classification categories
- `JIGSAWSTACK_CONTEXT` - Product info for responses
- `RESPONSE_RULES` - Guidelines for drafting

## 📝 Notes for Improvement

This is an MVP. Production enhancements would include:

- [ ] Real-time monitoring (scheduled runs)
- [ ] Slack alerts for high-priority posts
- [ ] n8n workflow integration
- [ ] HubSpot CRM sync
- [ ] A/B testing response templates
- [ ] Conversion tracking

---

**Built by Subhajit Gorai for JigsawStack GTM Engineer Interview**
