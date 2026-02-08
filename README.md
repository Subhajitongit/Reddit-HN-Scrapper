# Community Engine MVP

A working GTM system that monitors community discussions and generates response drafts 

## 🎯 What This Does

1. **Searches** for relevant community discussions using JigsawStack Web Search API
2. **Classifies** posts by intent and priority using JigsawStack Sentiment API
3. **Generates** response drafts for high-priority opportunities
4. **Outputs** a prioritized queue ready for human review

##  APIs Used

| API | Purpose |
|-----|---------|
| **Web Search** | Find Reddit/HN/Dev community discussions |
| **AI Scraper** | Extract full post content |
| **Sentiment Analysis** | Detect frustrated users and emotional tone |
