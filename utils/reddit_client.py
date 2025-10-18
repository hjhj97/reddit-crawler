"""
Reddit API Client
Communicates with Reddit API using PRAW library
"""
import os
import praw
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)


class RedditClient:
    """Reddit API Client class"""
    
    def __init__(self):
        """Load credentials from environment variables and initialize Reddit instance"""
        load_dotenv()
        
        self.client_id = os.getenv('REDDIT_CLIENT_ID')
        self.client_secret = os.getenv('REDDIT_CLIENT_SECRET')
        self.user_agent = os.getenv('REDDIT_USER_AGENT')
        
        if not all([self.client_id, self.client_secret, self.user_agent]):
            raise ValueError(
                "Reddit API credentials are not configured. "
                "Please set REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, "
                "and REDDIT_USER_AGENT in the .env file."
            )
        
        self.reddit = praw.Reddit(
            client_id=self.client_id,
            client_secret=self.client_secret,
            user_agent=self.user_agent
        )
        
        logger.info("Reddit client initialized successfully")
    
    def get_subreddit(self, subreddit_name):
        """
        Get subreddit object
        
        Args:
            subreddit_name (str): Subreddit name
            
        Returns:
            praw.models.Subreddit: Subreddit object
        """
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            # Verify subreddit exists
            _ = subreddit.id
            logger.info(f"Subreddit '{subreddit_name}' loaded successfully")
            return subreddit
        except Exception as e:
            logger.error(f"Failed to load subreddit '{subreddit_name}': {e}")
            raise
    
    def get_posts(self, subreddit_name, limit=100):
        """
        Fetch latest posts from subreddit
        
        Args:
            subreddit_name (str): Subreddit name
            limit (int): Number of posts to fetch
            
        Returns:
            list: List of post dictionaries
        """
        subreddit = self.get_subreddit(subreddit_name)
        posts = []
        
        try:
            for submission in subreddit.new(limit=limit):
                post_data = {
                    'id': submission.id,
                    'title': submission.title,
                    'author': str(submission.author) if submission.author else '[deleted]',
                    'created_utc': submission.created_utc,
                    'score': submission.score,
                    'upvote_ratio': submission.upvote_ratio,
                    'num_comments': submission.num_comments,
                    'url': submission.url,
                    'permalink': f"https://reddit.com{submission.permalink}",
                    'selftext': submission.selftext,
                    'link_flair_text': submission.link_flair_text,
                    'is_self': submission.is_self,
                    'subreddit': subreddit_name
                }
                posts.append(post_data)
            
            logger.info(f"Collected {len(posts)} posts from '{subreddit_name}'")
            return posts
        except Exception as e:
            logger.error(f"Error occurred while collecting posts: {e}")
            raise
    
    def get_comments(self, submission_id, depth_limit=-1):
        """
        Fetch all comments from a post (including nested replies)
        
        Args:
            submission_id (str): Post ID
            depth_limit (int): Comment depth limit (-1 for unlimited)
            
        Returns:
            list: List of comment dictionaries
        """
        try:
            submission = self.reddit.submission(id=submission_id)
            submission.comments.replace_more(limit=None)
            comments = []
            
            def extract_comments(comment_list, parent_id=None, depth=0):
                """Recursively extract comments and replies"""
                if depth_limit != -1 and depth > depth_limit:
                    return
                
                for comment in comment_list:
                    if hasattr(comment, 'body'):
                        comment_data = {
                            'id': comment.id,
                            'post_id': submission_id,
                            'parent_id': parent_id,
                            'author': str(comment.author) if comment.author else '[deleted]',
                            'body': comment.body,
                            'created_utc': comment.created_utc,
                            'score': comment.score,
                            'depth': depth
                        }
                        comments.append(comment_data)
                        
                        # Recursively process replies if present
                        if hasattr(comment, 'replies') and len(comment.replies) > 0:
                            extract_comments(comment.replies, comment.id, depth + 1)
            
            extract_comments(submission.comments)
            logger.info(f"Collected {len(comments)} comments from post {submission_id}")
            return comments
        except Exception as e:
            logger.error(f"Error occurred while collecting comments (post {submission_id}): {e}")
            return []

