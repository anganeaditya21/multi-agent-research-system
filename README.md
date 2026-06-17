# Multi-Agent Research System

## Project Overview

This project is a stateful AI-powered research pipeline that automates the process of researching a topic, generating a report, and evaluating the quality of that report.

The system combines web search, web scraping, large language models, and state management to create an end-to-end research workflow.

---

## Workflow Architecture

```text
User Topic
    ↓
Search Agent
    ↓
Tavily Search API
    ↓
Relevant URLs & Search Snippets
    ↓
Reader Agent
    ↓
BeautifulSoup Web Scraping
    ↓
Research Corpus
    ↓
Writer Agent
    ↓
Research Report
    ↓
Critic Agent
    ↓
Score & Feedback
```

---

## Step 1: User Input

The user provides a research topic.

Example:

* GPT-6
* Quantum Computing
* Lionel Messi Career Statistics

This topic acts as the starting point for the research workflow.

---

## Step 2: Search Agent

The Search Agent is responsible for gathering relevant information from the internet.

### Tool Used

* Tavily Search API

### Process

1. Receives the user topic.
2. Searches the web for relevant information.
3. Retrieves:

   * Titles
   * URLs
   * Search snippets

### Output

Example:

Title: GPT-6: What We Already Know

URL: https://example.com

Snippet: GPT-6 is expected to introduce...

The search results are stored in the shared state for later use.

---

## Step 3: Reader Agent

The Reader Agent performs deeper research by visiting the URLs discovered during the search stage.

### Tools Used

* Requests
* BeautifulSoup

### Process

1. Receives URLs from the search stage.
2. Sends HTTP requests to each URL.
3. Downloads the HTML content.
4. Removes unnecessary elements such as:

   * Scripts
   * Styles
   * Navigation menus
   * Footers
5. Extracts clean readable text.

### Output

The extracted content from multiple sources is combined into a research corpus.

Example:

Article 1 Content...

Article 2 Content...

Article 3 Content...

This corpus becomes the knowledge base for report generation.

---

## Step 4: Writer Agent

The Writer Agent converts the gathered research into a structured report.

### Model Used

Gemini 2.5 Flash

### Responsibilities

* Analyze collected research
* Summarize findings
* Organize information logically
* Generate a professional report

### Report Structure

* Introduction
* Key Findings
* Conclusion
* Sources

The report is stored in the workflow state.

---

## Step 5: Critic Agent

The Critic Agent evaluates the quality of the generated report.

### Responsibilities

* Check clarity
* Check structure
* Evaluate completeness
* Assess evidence usage
* Identify weaknesses

### Output

Example:

Score: 7/10

Strengths:

* Good structure
* Clear explanations

Areas to Improve:

* More evidence needed
* Better source coverage

Verdict:
Well-written but could use deeper analysis.

The feedback is stored in the workflow state.

---

## State Management

The project uses a shared state dictionary to pass information between stages.

```python
state = {
    "search_results": ...,
    "scraped_content": ...,
    "report": ...,
    "feedback": ...
}
```

Each stage updates the state and provides information for the next stage.

---

## Technologies Used

* Python
* LangChain
* Gemini 2.5 Flash
* Tavily Search API
* BeautifulSoup
* Requests
* dotenv

---

## Current Features

* Automated web research
* Multi-source information gathering
* Web scraping
* AI-generated research reports
* AI-based report evaluation
* Stateful workflow

---

## Future Improvements

1. Multi-agent feedback loops
2. Automatic report revision based on critic feedback
3. Source quality ranking
4. Structured scoring rubrics
5. LangGraph-based orchestration
6. Retrieval-Augmented Generation (RAG)
7. Long-term memory support

---

## Conclusion

This project demonstrates a complete AI research workflow that combines information retrieval, web scraping, report generation, and quality evaluation. By integrating Tavily, BeautifulSoup, and Gemini, the system can automatically research a topic, synthesize findings, and critique its own output, making it a strong foundation for more advanced multi-agent systems in the future.
