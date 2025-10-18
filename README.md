# Reddit Crawler

A program that crawls posts and comments from specific subreddits on Reddit using the PRAW library and saves them in JSON/CSV format.

## Key Features

- Collect latest posts from specific subreddits
- Recursively collect comments and replies from each post
- Save data in JSON and CSV formats
- Automatically run daily at specified time
- Detailed logging system

## Project Structure

```
reddit-crawler/
├── config.yaml              # Configuration file
├── requirements.txt         # Required packages
├── crawler.py              # Main crawler
├── scheduler.py            # Scheduler
├── utils/
│   ├── reddit_client.py    # Reddit API client
│   ├── file_handler.py     # File save handler
│   └── logger.py           # Logging configuration
├── data/                   # Crawling results
│   ├── json/
│   └── csv/
└── logs/                   # Log files
```

## Installation

### 1. Install Required Packages

```bash
pip install -r requirements.txt
```

### 2. Obtain Reddit API Credentials

1. Visit [Reddit Apps page](https://www.reddit.com/prefs/apps)
2. Click "create another app..." at the bottom of the page
3. Enter app information:
   - **name**: App name (e.g., my-reddit-crawler)
   - **App type**: Select "script"
   - **description**: Optional
   - **about url**: Optional
   - **redirect uri**: http://localhost:8080 (required)
4. Click "create app"
5. Note the following information from the created app:
   - **client_id**: Random string below the app name
   - **client_secret**: String next to "secret"

### 3. Set Environment Variables

Create a `.env` file in the project root:

```bash
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USER_AGENT=MyRedditCrawler/1.0 by YourUsername
```

**Important**: Never upload the `.env` file to public repositories!

### 4. Modify Configuration File

Open the `config.yaml` file and modify it to your desired configuration:

```yaml
# Target subreddits to crawl
subreddits:
  - python
  - learnprogramming

# Number of latest posts to collect
posts_limit: 100

# Comment collection depth (-1 for unlimited)
comment_depth_limit: -1

# Schedule settings
schedule:
  time: "09:00" # Daily execution time (24-hour format)

# File save settings
output:
  save_json: true
  save_csv: true
  include_timestamp: true
```

## Usage

### Method 1: Immediate Crawling

To run crawling immediately:

```bash
python crawler.py
```

### Method 2: Run Scheduler (Auto-run)

To automatically crawl at the specified time daily:

```bash
python scheduler.py
```

The scheduler runs continuously in the background and automatically starts crawling at the time set in `config.yaml`.

Press `Ctrl+C` to stop.

## Collected Data

### Posts

- ID (unique identifier)
- Title
- Body (selftext)
- Author
- Created time (created_utc)
- Score
- Upvote ratio (upvote_ratio)
- Number of comments (num_comments)
- URL
- Permalink
- Flair (link_flair_text)
- Subreddit name

### Comments

- ID (unique identifier)
- Post ID (post_id)
- Parent comment ID (parent_id)
- Body
- Author
- Created time (created_utc)
- Score
- Depth

## Save Formats

### JSON Format

Saved in the `data/json/` directory in a hierarchical structure:

```json
{
  "subreddit": "python",
  "crawled_at": "2025-10-18T09:00:00",
  "posts": [...],
  "comments": [...],
  "summary": {
    "total_posts": 100,
    "total_comments": 1500
  }
}
```

### CSV Format

Saved as two files in the `data/csv/` directory:

- `{subreddit}_posts_{timestamp}.csv`: Post data
- `{subreddit}_comments_{timestamp}.csv`: Comment data

Comments can be linked to posts via `post_id`.

## Logs

Log files are saved daily in the `logs/` directory:

- Filename: `crawler_YYYY-MM-DD.log`
- Crawling start/end times
- Collected data statistics
- Errors and warnings

## Data Analysis

### 1. Topic Modeling Analysis

Automatically identify main topics in crawled data.

**Installation:**

```bash
pip install -r requirements_analysis.txt
```

**Basic usage:**

```bash
python3 analyzer.py data/json/kpopthoughts_data_2025-10-19.json
```

**With visualization:**

```bash
python3 analyzer.py data/json/your_data.json --visualize
```

**Options:**

- `--visualize`, `-v`: Generate interactive visualization (opens in browser)
- `--min-topic-size N`: Set minimum topic size (default: 10)
- `--language LANG`: Language setting (multilingual, korean, english)
- `--top-n N`: Number of representative posts to display per topic (default: 3)

**Example Results:**

```
📊 Topic Analysis Results

📌 Topic 1 (47 posts)
   Keywords: groups, kpop, fans, performance, idol
   Representative posts:
     1. Who genuinely surprised you with improvements...
        👍 2 | 💬 4 | 👤 OkCauliflower7443
```

---

### 2. Controversy Analysis

Identify controversial topics where opinions are sharply divided - perfect for finding debates, conflicts, and polarizing discussions.

**What makes a post "controversial"?**

- **Low upvote ratio** (~50% = most controversial, indicating divided votes)
- **High discussion intensity** (many comments relative to score)
- **Active engagement** (high total participation despite mixed reactions)

**Installation:**

```bash
pip install -r requirements_analysis.txt
```

**Basic usage:**

```bash
python3 controversy_analyzer.py data/json/kpopthoughts_data_2025-10-19.json
```

**Advanced options:**

```bash
# Adjust controversy threshold (0-100, lower = more posts included)
python3 controversy_analyzer.py data.json --min-controversy 40

# Export controversial posts to CSV for further analysis
python3 controversy_analyzer.py data.json --export controversial_topics.csv

# Fine-tune display
python3 controversy_analyzer.py data.json --min-controversy 50 --top-n 5
```

**Options:**

- `--min-controversy N`: Minimum controversy score threshold (default: 30)
- `--min-topic-size N`: Minimum number of posts per topic (default: 5)
- `--language LANG`: Language setting (multilingual, korean, english)
- `--top-n N`: Number of posts to display per topic (default: 3)
- `--export FILE`: Export results to CSV file

**Example Results:**

```
🔥 CONTROVERSIAL TOPICS ANALYSIS

🔥 CONTROVERSY #1: Topic 8 (6 posts)
   Average Controversy Score: 77.9/100
   Keywords: nugu, feel, stan, groups, understand, hate, riize

   📌 Most Controversial Posts:
     1. is riize overhated or am i on the wrong side of the internet
        🔥 Controversy: 84.8/100
        👍 1 (↑51%) | 💬 68 comments
        👤 u/ktor_7

🔥 CONTROVERSY #2: Topic 5 (8 posts)
   Average Controversy Score: 71.0/100
   Keywords: gen, 4th, 5th, boy, groups, planet

📊 SUMMARY
Total controversial posts analyzed: 195
Controversial topics discovered: 9
Average controversy score: 63.2/100

🏆 TOP 5 MOST CONTROVERSIAL POSTS (Overall):
1. What it takes for a group to be seen as 'the top' group?
   🔥 85.6/100 | 👍 0 (↑49%) | 💬 95
2. Gnarly is a good song that does exactly what it's suppose to do.
   🔥 85.1/100 | 👍 0 (↑48%) | 💬 107
```

**Key Features:**

- Automatically detects posts with sharply divided opinions
- Ranks topics by average controversy level
- Shows upvote ratios and discussion metrics
- Identifies heated debates and conflicts
- Export functionality for deeper analysis

## Troubleshooting

### API Credentials Error

```
ValueError: Reddit API credentials are not configured.
```

**Solution**: Verify that the `.env` file is properly created and credentials are correct.

### Rate Limit Error

Reddit API has limits on requests per minute. Errors may occur when trying to collect too much data at once.

**Solution**: Lower `posts_limit` in `config.yaml` or increase the crawling interval.

### Subreddit Access Error

Errors occur when accessing private or non-existent subreddits.

**Solution**: Verify that the subreddit name is correct and that it's a public subreddit.

## Important Notes

1. **Reddit API Rules Compliance**: Always review and comply with Reddit's API Terms of Service.
2. **Rate Limit**: Avoid excessive requests. You may hit API limits.
3. **Privacy**: Be cautious about privacy when publishing collected data.
4. **Copyright**: Copyright of collected data belongs to the original authors.

## License

This project is provided for personal use purposes.

## References

- [PRAW Official Documentation](https://praw.readthedocs.io/)
- [Reddit API Documentation](https://www.reddit.com/dev/api/)
- [Reddit API Rules](https://github.com/reddit-archive/reddit/wiki/API)
