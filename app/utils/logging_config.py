import logging
from app.utils.config import LOG_DIR

def configure_logging() -> None:
    log_path = LOG_DIR / "app.log"
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s", handlers=[logging.FileHandler(log_path, encoding="utf-8"), logging.StreamHandler()])
