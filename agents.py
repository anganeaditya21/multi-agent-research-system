from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
from dotenv import load_dotenv
load_dotenv()

###model setup
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)

###1st agent: Web Search Agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools= [web_search]
    )

###2nd agent: Web Scraper Agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools= [scrape_url]
    )




##writer chain
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:

- Executive Summary
- Introduction
- Key Findings (minimum 5 detailed findings)
- Analysis
- Conclusion
- Sources

Use evidence from the provided research.
Reference source URLs whenever possible.

Be detailed, factual and professional."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()




###critic_chain 
critic_prompt = ChatPromptTemplate.from_messages([
     ("system",
"""
You are a professional research evaluator.

Evaluate ONLY based on:
- Accuracy relative to the provided report
- Structure
- Depth
- Clarity
- Evidence usage
- Source usage

Do NOT penalize a report for discussing future dates if those dates
appear in the supplied research sources.

Assume the report may contain current information from retrieved sources.

Score fairly from 1-10.
"""),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])

critic_chain = critic_prompt | llm | StrOutputParser()

