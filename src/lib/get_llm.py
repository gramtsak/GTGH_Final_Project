import os
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv

load_dotenv()

# Initialize the Azure-hosted LLM
def get_llm(temp):
    llm = AzureChatOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
            azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            temperature=temp,
        )
    return llm