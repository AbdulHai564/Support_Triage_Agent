from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from pydantic import SecretStr
from langchain_groq import ChatGroq

from config import *

groq_key = SecretStr(GROQ_API_KEY)

primary = ChatGroq(
    model=PRIMARY_MODEL,
    api_key=groq_key,
    max_retries=1,
    temperature=0,
)
fallback=ChatGoogleGenerativeAI(model=FALLBACK_MODEL,google_api_key=GEMINI_API_KEY,temperature=0)

llm=primary.with_fallbacks([fallback])
