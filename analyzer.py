"""
Reddit Data Topic Modeling Analysis
Extract and analyze topics using BERTopic
"""
import json
import sys
import argparse
from datetime import datetime
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer


class RedditTopicAnalyzer:
    """Reddit data topic analyzer"""
    
    def __init__(self, language="multilingual", min_topic_size=10):
        """
        Args:
            language: Language setting ("multilingual", "korean", "english")
            min_topic_size: Minimum topic size
        """
        self.min_topic_size = min_topic_size
        
        # Multilingual embedding model (supports both Korean/English)
        print("🔄 Loading embedding model...")
        if language == "multilingual":
            self.embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        elif language == "korean":
            self.embedding_model = SentenceTransformer('jhgan/ko-sroberta-multitask')
        else:
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize BERTopic model
        self.vectorizer_model = CountVectorizer(stop_words="english", min_df=2, ngram_range=(1, 2))
        self.topic_model = None
    
    def load_data(self, file_path):
        """
        Load data from JSON file
        
        Args:
            file_path: JSON file path
            
        Returns:
            tuple: (texts, posts) - List of texts and original post list
        """
        print(f"📂 Loading data: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        posts = data.get('posts', [])
        
        # Extract texts (title + body)
        texts = []
        valid_posts = []
        
        for post in posts:
            title = post.get('title', '')
            selftext = post.get('selftext', '')
            
            # Combine text
            text = f"{title} {selftext}".strip()
            
            # Filter by minimum length (exclude very short posts)
            if len(text) >= 50 and post.get('author') != '[deleted]':
                texts.append(text)
                valid_posts.append(post)
        
        print(f"✅ Loaded {len(valid_posts)} posts successfully")
        return texts, valid_posts
    
    def analyze(self, texts):
        """
        Perform topic modeling
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            tuple: (topics, probs) - Topic numbers and probabilities
        """
        print("🔍 Performing topic modeling...")
        
        self.topic_model = BERTopic(
            embedding_model=self.embedding_model,
            vectorizer_model=self.vectorizer_model,
            min_topic_size=self.min_topic_size,
            calculate_probabilities=True,
            verbose=False
        )
        
        topics, probs = self.topic_model.fit_transform(texts)
        
        print(f"✅ Analysis completed: {len(set(topics)) - 1} topics discovered")  # -1 excludes outliers
        return topics, probs
    
    def print_results(self, topics, posts, top_n=5):
        """
        Print analysis results to console
        
        Args:
            topics: List of topic numbers
            posts: List of original posts
            top_n: Number of representative posts to display per topic
        """
        print("\n" + "="*80)
        print("📊 Topic Analysis Results")
        print("="*80 + "\n")
        
        # Get topic information
        topic_info = self.topic_model.get_topic_info()
        
        # Exclude outlier topic (-1)
        topic_info = topic_info[topic_info['Topic'] != -1]
        
        # Print each topic
        for idx, row in topic_info.iterrows():
            topic_num = row['Topic']
            count = row['Count']
            
            print(f"📌 Topic {topic_num + 1} ({count} posts)")
            
            # Topic keywords (top 10)
            topic_words = self.topic_model.get_topic(topic_num)
            if topic_words:
                keywords = [word for word, score in topic_words[:10]]
                print(f"   Keywords: {', '.join(keywords)}")
            
            # Find posts for this topic
            topic_posts = [(i, post) for i, (post, topic) in enumerate(zip(posts, topics)) if topic == topic_num]
            
            # Display representative posts
            if topic_posts:
                print(f"   Representative posts:")
                for i, (idx, post) in enumerate(topic_posts[:top_n], 1):
                    title = post['title'][:80] + "..." if len(post['title']) > 80 else post['title']
                    score = post.get('score', 0)
                    comments = post.get('num_comments', 0)
                    print(f"     {i}. {title}")
                    print(f"        👍 {score} | 💬 {comments} | 👤 {post.get('author', 'Unknown')}")
            
            print()
        
        # Summary statistics
        print("="*80)
        print("📈 Summary")
        print("="*80)
        print(f"Total posts: {len(posts)}")
        print(f"Topics discovered: {len(topic_info)}")
        outlier_count = sum(1 for t in topics if t == -1)
        if outlier_count > 0:
            print(f"Unclassified posts: {outlier_count}")
    
    def visualize(self):
        """Generate interactive visualization (opens in browser)"""
        if self.topic_model is None:
            print("❌ Please run analysis first.")
            return
        
        print("\n🎨 Generating visualization...")
        
        # Check topic information
        topic_info = self.topic_model.get_topic_info()
        num_topics = len(topic_info[topic_info['Topic'] != -1])
        
        if num_topics < 2:
            print("⚠️ Too few topics to generate visualization.")
            print("   Try collecting more data or lowering --min-topic-size.")
            return
        
        # Bar chart per topic (most stable)
        try:
            print("📊 Generating keyword chart by topic...")
            fig_bar = self.topic_model.visualize_barchart(
                top_n_topics=min(num_topics, 10),
                n_words=10
            )
            fig_bar.show()
            print("✅ Keyword chart by topic opened in browser.")
        except Exception as e:
            print(f"⚠️ Failed to generate bar chart: {e}")
        
        # Topic relationship map (only if 3+ topics)
        if num_topics >= 3:
            try:
                print("🗺️  Generating topic relationship map...")
                fig_topics = self.topic_model.visualize_topics()
                fig_topics.show()
                print("✅ Topic relationship map opened in browser.")
            except Exception as e:
                print(f"⚠️ Failed to generate topic relationship map: {e}")
        else:
            print("💡 Topic relationship map not generated (fewer than 3 topics).")
        
        # Hierarchical topic structure (only if 5+ topics)
        if num_topics >= 5:
            try:
                print("🌳 Generating hierarchical topic structure...")
                fig_hierarchy = self.topic_model.visualize_hierarchy()
                fig_hierarchy.show()
                print("✅ Hierarchical topic structure opened in browser.")
            except Exception as e:
                print(f"⚠️ Failed to generate hierarchical structure: {e}")


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(description='Reddit data topic analysis')
    parser.add_argument('file', help='JSON file path to analyze')
    parser.add_argument('--visualize', '-v', action='store_true', help='Generate visualization')
    parser.add_argument('--min-topic-size', type=int, default=10, help='Minimum topic size')
    parser.add_argument('--language', default='multilingual', 
                       choices=['multilingual', 'korean', 'english'],
                       help='Language setting')
    parser.add_argument('--top-n', type=int, default=3, help='Number of representative posts per topic')
    
    args = parser.parse_args()
    
    try:
        # Initialize analyzer
        analyzer = RedditTopicAnalyzer(
            language=args.language,
            min_topic_size=args.min_topic_size
        )
        
        # Load data
        texts, posts = analyzer.load_data(args.file)
        
        if len(texts) < args.min_topic_size:
            print(f"❌ Too few posts ({len(texts)}). Minimum of {args.min_topic_size} required.")
            sys.exit(1)
        
        # Topic analysis
        topics, probs = analyzer.analyze(texts)
        
        # Print results
        analyzer.print_results(topics, posts, top_n=args.top_n)
        
        # Visualization (optional)
        if args.visualize:
            analyzer.visualize()
        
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
