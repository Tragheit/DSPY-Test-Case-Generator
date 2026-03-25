import os
import dspy
import logging
from dotenv import load_dotenv

def setup_dspy():
    load_dotenv()
    
    # Konfiguracja logowania
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger("QA-Architect")

    # Inicjalizacja modelu z .env
    model = os.getenv("DSPY_MODEL", "openai/gpt-3.5-turbo")
    max_tokens = int(os.getenv("DSPY_MAX_TOKENS", "1500"))
    
    logger.info(f"Inicjalizacja modelu: {model} (max_tokens: {max_tokens})")
    
    try:
        llm = dspy.LM(model, max_tokens=max_tokens)
        dspy.configure(lm=llm)
        return llm
    except Exception as e:
        logger.error(f"Błąd inicjalizacji DSPy: {e}")
        raise
