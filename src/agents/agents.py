from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.tools.tools import web_search, scrape_url
from dotenv import load_dotenv
import os

load_dotenv() 

#model initialization
llm = ChatOpenAI(
    model_name="gpt-4o",
    temperature=0,
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

#Agent creation

def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
    

    )

def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
        

    )


# writer chain 

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant that writes clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below"
     
     Topic: {topic}
     Research Gathered: {research}

     Structure the report as: 
     - Introduction
     - Key Findings (minimum 3 well-explained points)
     - Conclusion
     - Sources (list all URLs used in the research)
     
     Be detailed, factual and professional."""
     ),
])

writer_chain = writer_prompt | llm | StrOutputParser()

#critic chain 

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.
     
Report: {report}
Respond in this exact format: 
Score: x/10
Strengths: 
     - ...
     - ...
Areas to Improve: 
- ...
- ...

One Line Verdict: 
... """), 
])

critic_chain = critic_prompt | llm | StrOutputParser()