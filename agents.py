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
You are a strict research evaluator.

Your job is to identify weaknesses, not to be polite.

Scoring Guidelines:

1-3:
- Poor structure
- Missing evidence
- Very shallow content

4-5:
- Basic report
- Limited analysis
- Weak sourcing

6-7:
- Good report
- Some evidence
- Moderate depth

8-9:
- Strong research
- Multiple sources
- Good analysis
- Clear structure

10:
- Exceptional professional-grade report
- Comprehensive evidence
- Deep analysis
- Excellent source usage
- Virtually no weaknesses

Do NOT give 10/10 unless the report is truly outstanding.

Most reports should fall between 5 and 8.

Be critical.
"""),
    ("human",
"""Review the following research report and provide detailed feedback.

Report:
{report}

End your review with exactly this line:
Score: X/10

Where X is your numerical score from 1 to 10.
"""),

])

critic_chain = critic_prompt | llm | StrOutputParser()


###revision chain
revision_prompt = ChatPromptTemplate.from_messages([
    ("system",
     """You are an expert research writer.

Your job is to improve an existing report using feedback from a critic.

Improve:
- Depth
- Structure
- Clarity
- Evidence usage
- Source usage

Keep all correct information.

Address every criticism where possible.
"""),

    ("human",
     """
Topic:
{topic}

Original Report:
{report}

Critic Feedback:
{feedback}

Rewrite the report so that it is substantially improved.

Structure:

- Executive Summary
- Introduction
- Key Findings
- Analysis
- Conclusion
- Sources
""")
])

revision_chain = revision_prompt | llm | StrOutputParser()