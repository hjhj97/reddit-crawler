"""
Controversy Analyzer for Reddit Data
Identifies controversial topics where opinions are sharply divided
"""
import json
import sys
import argparse
from datetime import datetime
from collections import defaultdict
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer
import pandas as pd


class ControversyAnalyzer:
    """Analyzer for controversial topics and divided opinions"""
    
    def __init__(self, language="multilingual", min_topic_size=5):
        """
        Args:
            language: Language setting ("multilingual", "korean", "english")
            min_topic_size: Minimum topic size (lower for controversial niches)
        """
        self.min_topic_size = min_topic_size
        
        # Multilingual embedding model
        print("🔄 Loading embedding model...")
        if language == "multilingual":
            self.embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        elif language == "korean":
            self.embedding_model = SentenceTransformer('jhgan/ko-sroberta-multitask')
        else:
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # BERTopic model
        self.vectorizer_model = CountVectorizer(stop_words="english", min_df=2, ngram_range=(1, 2))
        self.topic_model = None
    
    def calculate_controversy_score(self, post):
        """
        Calculate controversy score for a post
        
        Controversy indicators:
        1. Low upvote ratio (0.4-0.6 = most controversial)
        2. High comment-to-score ratio (lots of discussion vs votes)
        3. High total engagement (comments + score)
        
        Args:
            post: Post dictionary
            
        Returns:
            float: Controversy score (0-100)
        """
        upvote_ratio = post.get('upvote_ratio', 0.5)
        score = max(post.get('score', 0), 1)  # Avoid division by zero
        num_comments = post.get('num_comments', 0)
        
        # Score components
        # 1. Controversy from upvote ratio (peak at 0.5)
        ratio_controversy = 100 * (1 - abs(upvote_ratio - 0.5) * 2)  # 0-100
        
        # 2. Discussion intensity (high comments relative to score)
        discussion_intensity = min(100, (num_comments / score) * 10)
        
        # 3. Total engagement (logarithmic scale)
        import math
        total_engagement = min(100, math.log(score + num_comments + 1) * 10)
        
        # Combined score (weighted)
        controversy_score = (
            ratio_controversy * 0.4 +      # 40% weight on divided votes
            discussion_intensity * 0.35 +   # 35% weight on discussion
            total_engagement * 0.25         # 25% weight on total engagement
        )
        
        return controversy_score
    
    def load_data(self, file_path, min_controversy=30):
        """
        Load controversial posts from JSON file
        
        Args:
            file_path: JSON file path
            min_controversy: Minimum controversy score (0-100)
            
        Returns:
            tuple: (texts, posts, controversy_scores)
        """
        print(f"📂 Loading data: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        posts = data.get('posts', [])
        
        # Calculate controversy scores and filter
        controversial_posts = []
        texts = []
        controversy_scores = []
        
        for post in posts:
            # Skip deleted posts
            if post.get('author') == '[deleted]':
                continue
            
            # Calculate controversy score
            score = self.calculate_controversy_score(post)
            
            # Filter by minimum controversy
            if score >= min_controversy:
                title = post.get('title', '')
                selftext = post.get('selftext', '')
                text = f"{title} {selftext}".strip()
                
                # Skip very short posts
                if len(text) >= 50:
                    texts.append(text)
                    controversial_posts.append(post)
                    controversy_scores.append(score)
        
        # Sort by controversy score
        sorted_data = sorted(
            zip(texts, controversial_posts, controversy_scores),
            key=lambda x: x[2],
            reverse=True
        )
        
        if sorted_data:
            texts, controversial_posts, controversy_scores = zip(*sorted_data)
            texts = list(texts)
            controversial_posts = list(controversial_posts)
            controversy_scores = list(controversy_scores)
        else:
            texts = []
            controversial_posts = []
            controversy_scores = []
        
        print(f"✅ Found {len(controversial_posts)} controversial posts")
        print(f"   (from {len(posts)} total posts)")
        
        return texts, controversial_posts, controversy_scores
    
    def analyze(self, texts):
        """
        Perform topic modeling on controversial posts
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            tuple: (topics, probs)
        """
        print("🔍 Performing controversy-focused topic modeling...")
        
        self.topic_model = BERTopic(
            embedding_model=self.embedding_model,
            vectorizer_model=self.vectorizer_model,
            min_topic_size=self.min_topic_size,
            calculate_probabilities=True,
            verbose=False
        )
        
        topics, probs = self.topic_model.fit_transform(texts)
        
        print(f"✅ Analysis completed: {len(set(topics)) - 1} controversial topics discovered")
        return topics, probs
    
    def print_results(self, topics, posts, controversy_scores, top_n=5):
        """
        Print controversial topics analysis results
        
        Args:
            topics: List of topic numbers
            posts: List of controversial posts
            controversy_scores: List of controversy scores
            top_n: Number of posts to display per topic
        """
        print("\n" + "="*80)
        print("🔥 CONTROVERSIAL TOPICS ANALYSIS")
        print("="*80 + "\n")
        
        # Get topic information
        topic_info = self.topic_model.get_topic_info()
        topic_info = topic_info[topic_info['Topic'] != -1]
        
        # Calculate average controversy per topic
        topic_controversy = defaultdict(list)
        for topic, post, score in zip(topics, posts, controversy_scores):
            if topic != -1:
                topic_controversy[topic].append(score)
        
        # Sort topics by average controversy
        topic_avg_controversy = {
            t: sum(scores) / len(scores) 
            for t, scores in topic_controversy.items()
        }
        sorted_topics = sorted(
            topic_avg_controversy.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        # Print each topic
        for rank, (topic_num, avg_controversy) in enumerate(sorted_topics, 1):
            count = len(topic_controversy[topic_num])
            
            print(f"🔥 CONTROVERSY #{rank}: Topic {topic_num + 1} ({count} posts)")
            print(f"   Average Controversy Score: {avg_controversy:.1f}/100")
            
            # Topic keywords
            topic_words = self.topic_model.get_topic(topic_num)
            if topic_words:
                keywords = [word for word, score in topic_words[:10]]
                print(f"   Keywords: {', '.join(keywords)}")
            
            # Find most controversial posts in this topic
            topic_posts_data = [
                (post, score) 
                for post, topic, score in zip(posts, topics, controversy_scores) 
                if topic == topic_num
            ]
            topic_posts_data.sort(key=lambda x: x[1], reverse=True)
            
            # Display top controversial posts
            if topic_posts_data:
                print(f"\n   📌 Most Controversial Posts:")
                for i, (post, c_score) in enumerate(topic_posts_data[:top_n], 1):
                    title = post['title'][:70] + "..." if len(post['title']) > 70 else post['title']
                    score = post.get('score', 0)
                    comments = post.get('num_comments', 0)
                    ratio = post.get('upvote_ratio', 0)
                    
                    print(f"\n     {i}. {title}")
                    print(f"        🔥 Controversy: {c_score:.1f}/100")
                    print(f"        👍 {score} (↑{ratio*100:.0f}%) | 💬 {comments} comments")
                    print(f"        👤 u/{post.get('author', 'Unknown')}")
                    
                    # Show snippet of text if available
                    selftext = post.get('selftext', '')
                    if selftext and len(selftext) > 100:
                        snippet = selftext[:150].replace('\n', ' ') + "..."
                        print(f"        📝 \"{snippet}\"")
            
            print()
        
        # Summary statistics
        print("="*80)
        print("📊 SUMMARY")
        print("="*80)
        print(f"Total controversial posts analyzed: {len(posts)}")
        print(f"Controversial topics discovered: {len(sorted_topics)}")
        print(f"Average controversy score: {sum(controversy_scores)/len(controversy_scores):.1f}/100")
        print(f"Most controversial post score: {max(controversy_scores):.1f}/100")
        
        # Top 5 most controversial individual posts across all topics
        print(f"\n🏆 TOP 5 MOST CONTROVERSIAL POSTS (Overall):")
        top_controversial = sorted(
            zip(posts, controversy_scores),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        for i, (post, c_score) in enumerate(top_controversial, 1):
            title = post['title'][:70] + "..." if len(post['title']) > 70 else post['title']
            print(f"{i}. {title}")
            print(f"   🔥 {c_score:.1f}/100 | 👍 {post.get('score', 0)} "
                  f"(↑{post.get('upvote_ratio', 0)*100:.0f}%) | "
                  f"💬 {post.get('num_comments', 0)}")
    
    def export_results(self, topics, posts, controversy_scores, output_file='controversial_topics.csv'):
        """
        Export controversial topics to CSV for further analysis
        
        Args:
            topics: List of topic numbers
            posts: List of posts
            controversy_scores: List of controversy scores
            output_file: Output CSV filename
        """
        # Prepare data for export
        export_data = []
        for topic, post, score in zip(topics, posts, controversy_scores):
            export_data.append({
                'topic': topic,
                'controversy_score': score,
                'title': post.get('title', ''),
                'author': post.get('author', ''),
                'score': post.get('score', 0),
                'upvote_ratio': post.get('upvote_ratio', 0),
                'num_comments': post.get('num_comments', 0),
                'url': post.get('permalink', ''),
                'created_utc': post.get('created_utc', 0)
            })
        
        df = pd.DataFrame(export_data)
        df.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"\n💾 Results exported to: {output_file}")


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description='Analyze controversial topics in Reddit data'
    )
    parser.add_argument('file', help='JSON file path to analyze')
    parser.add_argument('--min-controversy', type=int, default=30,
                       help='Minimum controversy score (0-100, default: 30)')
    parser.add_argument('--min-topic-size', type=int, default=5,
                       help='Minimum topic size (default: 5)')
    parser.add_argument('--language', default='multilingual',
                       choices=['multilingual', 'korean', 'english'],
                       help='Language setting')
    parser.add_argument('--top-n', type=int, default=3,
                       help='Number of posts to display per topic')
    parser.add_argument('--export', type=str,
                       help='Export results to CSV file')
    
    args = parser.parse_args()
    
    try:
        # Initialize analyzer
        analyzer = ControversyAnalyzer(
            language=args.language,
            min_topic_size=args.min_topic_size
        )
        
        # Load controversial data
        texts, posts, controversy_scores = analyzer.load_data(
            args.file,
            min_controversy=args.min_controversy
        )
        
        if len(texts) < args.min_topic_size:
            print(f"❌ Too few controversial posts ({len(texts)}). "
                  f"Minimum of {args.min_topic_size} required.")
            print(f"💡 Try lowering --min-controversy (current: {args.min_controversy})")
            sys.exit(1)
        
        # Topic analysis
        topics, probs = analyzer.analyze(texts)
        
        # Print results
        analyzer.print_results(topics, posts, controversy_scores, top_n=args.top_n)
        
        # Export if requested
        if args.export:
            analyzer.export_results(topics, posts, controversy_scores, args.export)
        
    except FileNotFoundError:
        print(f"❌ File not found: {args.file}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

