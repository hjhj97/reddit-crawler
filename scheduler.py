"""
Scheduler
Automatically run crawler at specified time daily
"""
import schedule
import time
import yaml
from datetime import datetime
from crawler import RedditCrawler
from utils.logger import setup_logger

# Setup logger
logger = setup_logger('scheduler')


class CrawlerScheduler:
    """Crawler scheduler class"""
    
    def __init__(self, config_path='config.yaml'):
        """
        Args:
            config_path (str): Configuration file path
        """
        self.config_path = config_path
        self.config = self._load_config()
        self.schedule_time = self.config['schedule'].get('time', '09:00')
        logger.info(f"Scheduler initialized successfully - Execution time: {self.schedule_time}")
    
    def _load_config(self):
        """Load configuration file"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return config
        except Exception as e:
            logger.error(f"Failed to load configuration file: {e}")
            raise
    
    def run_crawler(self):
        """Run crawler task"""
        logger.info("Starting scheduled crawling task")
        try:
            crawler = RedditCrawler(self.config_path)
            crawler.crawl_all()
            logger.info("Scheduled crawling task completed")
        except Exception as e:
            logger.error(f"Error occurred during scheduled crawling task: {e}", exc_info=True)
    
    def start(self):
        """Start scheduler"""
        logger.info(f"Scheduler started - Crawling will run daily at {self.schedule_time}")
        
        # Register schedule
        schedule.every().day.at(self.schedule_time).do(self.run_crawler)
        
        # Display next run time
        next_run = schedule.next_run()
        logger.info(f"Next run scheduled: {next_run}")
        
        # Run schedule in infinite loop
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Scheduler interrupted by user.")
        except Exception as e:
            logger.error(f"Error occurred while running scheduler: {e}", exc_info=True)


def main():
    """Main execution function"""
    try:
        scheduler = CrawlerScheduler()
        scheduler.start()
    except Exception as e:
        logger.error(f"Failed to start scheduler: {e}", exc_info=True)


if __name__ == "__main__":
    main()
