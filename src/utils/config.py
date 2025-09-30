import os
import logging
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Carregar variáveis de ambiente
load_dotenv()

try:
    os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
    if not os.environ["OPENAI_API_KEY"]:
        raise ValueError("OPENAI_API_KEY não encontrada")
    bucket = os.getenv("S3_BUCKET")
    if not bucket:
        raise ValueError("S3_BUCKET não encontrado")
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    if not AWS_ACCESS_KEY_ID or not AWS_SECRET_ACCESS_KEY:
        raise ValueError("Credenciais AWS não encontradas")
    REDSHIFT_HOST = os.getenv("REDSHIFT_HOST")
    if not REDSHIFT_HOST:
        raise ValueError("REDSHIFT_HOST não encontrado")
    REDSHIFT_DB = os.getenv("REDSHIFT_DB")
    if not REDSHIFT_DB:
        raise ValueError("REDSHIFT_DB não encontrado")
    REDSHIFT_USER = os.getenv("REDSHIFT_USER")
    if not REDSHIFT_USER:
        raise ValueError("REDSHIFT_USER não encontrado")
    REDSHIFT_PASSWORD = os.getenv("REDSHIFT_PASSWORD")
    if not REDSHIFT_PASSWORD:
        raise ValueError("REDSHIFT_PASSWORD não encontrado")
    AWS_DEFAULT_REGION = os.getenv("AWS_DEFAULT_REGION")
    if not AWS_DEFAULT_REGION:
        raise ValueError("AWS_DEFAULT_REGION não encontrado")
except Exception as e:
    logging.error(f"Erro ao carregar variáveis de ambiente: {e}")
    raise

# Inicializar LLM
llm = ChatOpenAI(model="gpt-4o", temperature=0)