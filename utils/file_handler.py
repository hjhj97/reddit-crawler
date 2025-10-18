"""
File Save Handler
Save data in JSON and CSV formats
"""
import json
import csv
import os
from datetime import datetime
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class FileHandler:
    """File save handler class"""
    
    def __init__(self, base_path='data', include_timestamp=True):
        """
        Args:
            base_path (str): Base save path
            include_timestamp (bool): Whether to include timestamp in filename
        """
        self.base_path = base_path
        self.include_timestamp = include_timestamp
        self.json_path = os.path.join(base_path, 'json')
        self.csv_path = os.path.join(base_path, 'csv')
        
        # Create directories if they don't exist
        os.makedirs(self.json_path, exist_ok=True)
        os.makedirs(self.csv_path, exist_ok=True)
    
    def _get_filename(self, base_name, extension):
        """
        Generate filename with timestamp
        
        Args:
            base_name (str): Base filename
            extension (str): File extension (json, csv, etc.)
            
        Returns:
            str: Generated filename
        """
        if self.include_timestamp:
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            return f"{base_name}_{timestamp}.{extension}"
        return f"{base_name}.{extension}"
    
    def save_to_json(self, data, filename='reddit_data'):
        """
        Save data to JSON file
        
        Args:
            data (dict or list): Data to save
            filename (str): Filename (without extension)
            
        Returns:
            str: Path to saved file
        """
        try:
            file_path = os.path.join(
                self.json_path, 
                self._get_filename(filename, 'json')
            )
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"JSON file saved successfully: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Error occurred while saving JSON: {e}")
            raise
    
    def save_posts_to_csv(self, posts, filename='posts'):
        """
        Save post data to CSV file
        
        Args:
            posts (list): List of post data
            filename (str): Filename (without extension)
            
        Returns:
            str: Path to saved file
        """
        try:
            if not posts:
                logger.warning("No post data to save.")
                return None
            
            file_path = os.path.join(
                self.csv_path, 
                self._get_filename(filename, 'csv')
            )
            
            df = pd.DataFrame(posts)
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            
            logger.info(f"Posts CSV file saved successfully: {file_path} ({len(posts)} posts)")
            return file_path
        except Exception as e:
            logger.error(f"Error occurred while saving posts CSV: {e}")
            raise
    
    def save_comments_to_csv(self, comments, filename='comments'):
        """
        Save comment data to CSV file
        
        Args:
            comments (list): List of comment data
            filename (str): Filename (without extension)
            
        Returns:
            str: Path to saved file
        """
        try:
            if not comments:
                logger.warning("No comment data to save.")
                return None
            
            file_path = os.path.join(
                self.csv_path, 
                self._get_filename(filename, 'csv')
            )
            
            df = pd.DataFrame(comments)
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            
            logger.info(f"Comments CSV file saved successfully: {file_path} ({len(comments)} comments)")
            return file_path
        except Exception as e:
            logger.error(f"Error occurred while saving comments CSV: {e}")
            raise
    
    def save_complete_data(self, posts, comments, subreddit_name):
        """
        Save posts and comments as JSON and CSV
        
        Args:
            posts (list): List of post data
            comments (list): List of comment data
            subreddit_name (str): Subreddit name
            
        Returns:
            dict: Paths to saved files
        """
        saved_files = {}
        
        # Save in JSON format (hierarchical structure)
        json_data = {
            'subreddit': subreddit_name,
            'crawled_at': datetime.now().isoformat(),
            'posts': posts,
            'comments': comments,
            'summary': {
                'total_posts': len(posts),
                'total_comments': len(comments)
            }
        }
        saved_files['json'] = self.save_to_json(
            json_data, 
            f"{subreddit_name}_data"
        )
        
        # Save in CSV format (separate files)
        saved_files['posts_csv'] = self.save_posts_to_csv(
            posts, 
            f"{subreddit_name}_posts"
        )
        saved_files['comments_csv'] = self.save_comments_to_csv(
            comments, 
            f"{subreddit_name}_comments"
        )
        
        return saved_files
