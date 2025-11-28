import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    DATA_DIR: str = os.getenv("DATA_DIR", "../для сайта")
    MODEL_NAME: str = "paraphrase-multilingual-MiniLM-L12-v2"
    OPENAI_MODEL: str = "gpt-4o-mini"
    
settings = Settings()
