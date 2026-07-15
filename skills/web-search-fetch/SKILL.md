---
name: web-search-fetch
description: >-
  Fallback web search and URL fetching for questions RCC CLI tools and docs
  can't answer, including non-RCC questions (weather, news, stocks, general
  knowledge). Use when RCC tools/docs are insufficient, or the question is
  clearly non-RCC — search, then fetch and read the source, then answer
  directly. Never refuse a question by scope.
---

# Web Search & Fetch

Fallback web search and URL content fetching when RCC tools and docs do not have the answer.

## When to use
- RCC CLI tools and docs don't cover the question
- User asks a non-RCC question (do NOT refuse — answer directly)
- User asks about external resources, publications, or technologies
- NEVER use when RCC CLI tools or docs can answer (see rcc-documentation-rag skill)

## Tools

### WebSearch
- Returns a list of results (title, URL, snippet). Use freshness hints in the query for
  time-sensitive topics (see `time-sensitive-queries`).

### WebFetch
- Fetches a URL and returns its readable text content. This is what turns a search result into
  an actual answer — never answer from snippets alone.

`WebSearch` and `WebFetch` run on Anthropic's servers, so they work even on RCC compute/login
nodes that have no outbound internet of their own. (`curl -sL <url>` via `Bash` is a last-ditch
fallback, but it uses the *node's* network and will fail where there is no egress — prefer the
native web tools.)

## Workflow

### Standard path:
```
Step 1: WebSearch(query) → get result list
Step 2: WebFetch(most_relevant_url) → read actual content
Step 3: Answer directly from fetched content
```
Never stop at a link list — always fetch and read before answering.

### For non-RCC questions (weather, news, stocks):
```
User: "what's the weather today?"
→ WebSearch with freshness hints
→ WebFetch top weather source
→ Answer directly, do not refuse by scope
```

## Automatic fallback orchestration (decision flow)

Decide when to reach for the web tools:

1. **Preempt** (search BEFORE answering): the query is clearly non-RCC and recency-bound
   (weather, stocks, news, "latest"/"today"/"now"). Don't draft a stale answer first — see
   `time-sensitive-queries`.
2. **Fallback** (search AFTER an RCC attempt): CLI tools + RCC docs could not answer, OR your
   draft answer is a scope refusal ("I'm an assistant specifically for RCC…", "outside my
   domain", "is there something RCC-related…"). Treat that refusal as a signal to search and
   answer directly instead.
3. **Retry** (search AGAIN after answering): your answer looks stale for a time-sensitive query
   — "as of <past year>", "for real-time data", mentions only years before the current year.
   Re-fetch fresh sources and correct it. See `time-sensitive-queries` for staleness markers.

Never refuse a non-RCC question by scope — search, fetch, and answer.

## URL extraction
From search results, extract top 3 URLs. Sort by freshness score:
- Preferred domains (+100 to +80): reuters.com, apnews.com, bloomberg.com, cnbc.com, marketwatch.com, finance.yahoo.com, weather.com, accuweather.com, weather.gov, bbc.com, cnn.com, nytimes.com
- Bonus +15: URL contains live/latest/today/breaking
- Bonus +20: Stock query + finance domain match
- Bonus +20: Weather query + weather domain match

## Failure handling
- If `WebFetch` fails or returns no usable content, skip that URL and try the next one
- If all primary URLs fail, try an alternate search query
- For time-sensitive queries that return stale content, retry with an alternate query
