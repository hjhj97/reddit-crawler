"""
Reddit Crawler Main Logic
Collect and save posts and comments from subreddits
"""
import yaml
import sys
from datetime import datetime
from utils.reddit_client import RedditClient
from utils.file_handler import FileHandler
from utils.logger import setup_logger

# Setup logger
logger = setup_logger()


class RedditCrawler:
    """Reddit Crawler class"""
    
    def __init__(self, config_path='config.yaml'):
        """
        Args:
            config_path (str): Configuration file path
        """
        self.config = self._load_config(config_path)
        self.client = RedditClient()
        self.file_handler = FileHandler(
            base_path='data',
            include_timestamp=self.config['output'].get('include_timestamp', True)
        )
        logger.info("Reddit crawler initialized successfully")
    
    def _load_config(self, config_path):
        """
        Load configuration file
        
        Args:
            config_path (str): Configuration file path
            
        Returns:
            dict: Configuration data
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration file loaded successfully: {config_path}")
            return config
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {config_path}")
            sys.exit(1)
        except yaml.YAMLError as e:
            logger.error(f"Configuration file parsing error: {e}")
            sys.exit(1)
    
    def crawl_subreddit(self, subreddit_name):
        """
        Crawl a specific subreddit
        
        Args:
            subreddit_name (str): Subreddit name
            
        Returns:
            dict: Crawling result statistics
        """
        logger.info(f"Starting to crawl subreddit '{subreddit_name}'")
        start_time = datetime.now()
        
        try:
            # Collect posts
            posts_limit = self.config.get('posts_limit', 100)
            posts = self.client.get_posts(subreddit_name, limit=posts_limit)
            
            if not posts:
                logger.warning(f"No posts collected from '{subreddit_name}'.")
                return {'success': False, 'posts': 0, 'comments': 0}
            
            # Collect comments
            all_comments = []
            comment_depth_limit = self.config.get('comment_depth_limit', -1)
            
            for i, post in enumerate(posts, 1):
                logger.info(f"Collecting comments from post {i}/{len(posts)}...")
                comments = self.client.get_comments(
                    post['id'], 
                    depth_limit=comment_depth_limit
                )
                all_comments.extend(comments)
            
            # Save data
            save_json = self.config['output'].get('save_json', True)
            save_csv = self.config['output'].get('save_csv', True)
            
            saved_files = {}
            
            if save_json or save_csv:
                if save_json and save_csv:
                    saved_files = self.file_handler.save_complete_data(
                        posts, all_comments, subreddit_name
                    )
                elif save_json:
                    json_data = {
                        'subreddit': subreddit_name,
                        'crawled_at': datetime.now().isoformat(),
                        'posts': posts,
                        'comments': all_comments,
                        'summary': {
                            'total_posts': len(posts),
                            'total_comments': len(all_comments)
                        }
                    }
                    saved_files['json'] = self.file_handler.save_to_json(
                        json_data, f"{subreddit_name}_data"
                    )
                elif save_csv:
                    saved_files['posts_csv'] = self.file_handler.save_posts_to_csv(
                        posts, f"{subreddit_name}_posts"
                    )
                    saved_files['comments_csv'] = self.file_handler.save_comments_to_csv(
                        all_comments, f"{subreddit_name}_comments"
                    )
            
            # Result statistics
            elapsed_time = (datetime.now() - start_time).total_seconds()
            result = {
                'success': True,
                'subreddit': subreddit_name,
                'posts': len(posts),
                'comments': len(all_comments),
                'elapsed_time': elapsed_time,
                'saved_files': saved_files
            }
            
            logger.info(
                f"Subreddit '{subreddit_name}' crawling completed - "
                f"Posts: {len(posts)}, Comments: {len(all_comments)}, "
                f"Elapsed time: {elapsed_time:.2f}s"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error occurred while crawling subreddit '{subreddit_name}': {e}")
            return {'success': False, 'error': str(e)}
    
    def crawl_all(self):
        """
        Crawl all subreddits from configuration file
        
        Returns:
            list: List of crawling results for each subreddit
        """
        logger.info("=== Reddit crawling task started ===")
        overall_start = datetime.now()
        
        subreddits = self.config.get('subreddits', [])
        
        if not subreddits:
            logger.warning("No subreddits configured for crawling.")
            return []
        
        results = []
        
        for subreddit in subreddits:
            result = self.crawl_subreddit(subreddit)
            results.append(result)
        
        # Overall statistics
        total_posts = sum(r.get('posts', 0) for r in results if r.get('success'))
        total_comments = sum(r.get('comments', 0) for r in results if r.get('success'))
        overall_elapsed = (datetime.now() - overall_start).total_seconds()
        
        logger.info(
            f"=== Crawling task completed ===\n"
            f"  - Subreddits processed: {len(subreddits)}\n"
            f"  - Total posts: {total_posts}\n"
            f"  - Total comments: {total_comments}\n"
            f"  - Total elapsed time: {overall_elapsed:.2f}s"
        )
        
        return results


def main():
    """Main execution function"""
    try:
        crawler = RedditCrawler()
        crawler.crawl_all()
    except KeyboardInterrupt:
        logger.info("Crawling interrupted by user.")
    except Exception as e:
        logger.error(f"Error occurred while running crawler: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
