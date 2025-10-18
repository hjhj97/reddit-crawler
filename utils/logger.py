"""
Logging System Configuration
"""
import logging
import os
from datetime import datetime


def setup_logger(name='reddit_crawler', log_dir='logs'):
    """
    Configure and return logger
    
    Args:
        name (str): Logger name
        log_dir (str): Log file save directory
        
    Returns:
        logging.Logger: Configured logger
    """
    # Create log directory
    os.makedirs(log_dir, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Remove existing handlers if present (prevent duplicates)
    if logger.handlers:
        logger.handlers.clear()
    
    # Set format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # File handler (daily log file)
    log_filename = os.path.join(
        log_dir, 
        f"crawler_{datetime.now().strftime('%Y-%m-%d')}.log"
    )
    file_handler = logging.FileHandler(log_filename, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger
