---
name: time-sensitive-queries
description: >-
  Detect and handle recency-sensitive questions — stocks, weather, news,
  current events, or anything phrased with "latest/now/today/current". Use to
  recognize when an answer would be stale and must come from fresh web sources
  (via the web-search-fetch skill), and to avoid scope-refusing non-RCC
  questions.
---

# Time-Sensitive Query Handling

Detect and handle recency-sensitive questions (stocks, weather, news, current events) to avoid stale or refused responses.

## When to use

Apply this skill's logic whenever the user asks about:
- **Markets/stocks**: "what's the dow at?", "stock price", "market today", "S&P 500"
- **Weather**: "weather in Chicago", "temperature", "forecast", "will it rain"
- **News**: "latest news", "headlines", "what's happening", "breaking"
- **Current events**: "who won the election", "latest AI developments"
- Any query with: `latest, now, current, today, right now, breaking`

## Detection keywords

### Time-sensitive triggers
```
latest, now, current, today, right now, breaking, market, stock, stocks,
dow, nasdaq, s&p, sp500, weather, news, headlines, price, crypto, bitcoin,
eth, ethereum, oil, gold, exchange rate, inflation
```

### Stock-specific
```
stock, stocks, market, dow, nasdaq, s&p, sp500, index, indices
```

### Weather-specific
```
weather, temperature, forecast, rain, snow, humidity, wind, storm
```

### News-specific
```
news, headlines, breaking, global news, latest news
```

## Handling non-RCC time-sensitive queries

RCC tools cannot answer weather/news/stock questions. Use the web-search-fetch skill.

1. Build an enhanced search query with freshness hints:
   - Append today's date: `{query} latest {YYYY-MM-DD} {Month DD, YYYY}`
   - Append domain hints for stocks/weather/news

2. Fetch from preferred fresh domains (reuters, apnews, bloomberg, weather.com, etc.)

3. If the initial response is stale or refuses by scope, retry with the fetched content as context.

## Handling RCC + time-sensitive overlap

For RCC-related queries that are also time-sensitive (e.g., "what's the latest on the new RCC cluster"), still prefer RCC CLI tools and docs first. Only fall back to web search if those don't cover it.

## Staleness detection

Detect when a stale answer was produced:
- Response contains markers: "may be slightly dated", "for real-time data", "for the latest quotes"
- Response only mentions years prior to current year
- Response says "as of 2025" (or earlier) when current year is 2026

When stale → retry with web context as corrective context.

## Scope refusal detection

Detect when a non-RCC question is improperly refused:
- "I'm an AI assistant specifically for..."
- "I don't have access to weather/news/..."
- "outside my domain"
- "is there something RCC-related I can help you with"

When refused → retry with web context and answer directly.

## Recency filtering of fetched content

When multiple sources are fetched, prefer:
1. **Strong recent**: Contains current year mentions
2. **Weak recent**: Has month names but no current year
3. **Stale**: No recent signals

For time-sensitive queries, filter aggressively for strong-recent content.
