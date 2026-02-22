from pydantic_settings import BaseSettings , SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    app_name:str = "Quick Market Research Agent"
    app_env:str = "dev"
    app_host:str = "0.0.0.0"
    app_port:int =8000

    database_url:str = "postgresql+psycopg://postgres:postgres@localhost:5432/qcom_research"

    groq_api_key:str = Field(..., alias="GROQ_API_KEY")
    groq_model:str = "llama-3.3-70b-versatile"

    vector_backend:str = "faiss"
    opensearch_url:str = "http://localhost:9200"
    opensearch_index:str = "qcomresearch"
    opensearch_username:str = ""
    opensearch_password:str = ""

    aws_region:str = "us-east-1"
    aws_s3_report_bucket:str = ""

    news_feeds:str = "https://www.thehindubusinessline.com/topic/quick-commerce/,https://retail.economictimes.indiatimes.com/tag/quick+commerce,https://www.moneycontrol.com/news/tags/quick-commerce.html,https://inc42.com/features/quick-commerce-turns-on-the-ad-tap/"

    model_config = SettingsConfigDict(env_file=".env",env_file_encoding="utf-8",extra="ignore")

settings = Settings()    

