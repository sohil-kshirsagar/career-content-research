# career-content-research

A personal, non-commercial tool for pulling career-related discussions from Reddit to inform content planning.

I'm an individual Instagram content creator who makes career-focused content — resume tips, interview prep, salary negotiation, job search strategy, and similar topics. This tool helps me stay on top of what people are actually talking about by pulling top posts from a small set of career-related subreddits once a week.

Posts are saved locally as markdown files with structured frontmatter so I can review them when planning my next batch of content.

## How it works

- Uses [PRAW](https://praw.readthedocs.io/) (Python Reddit API Wrapper) to authenticate via OAuth
- Pulls top and hot posts from the past week across these subreddits:
  - r/careerguidance
  - r/resumes
  - r/jobs
  - r/cscareerquestions
  - r/recruitinghell
  - r/interviews
  - r/careeradvice
  - r/experienceddevs
- For high-scoring posts, also pulls top-level comments for additional context
- Saves everything locally as markdown files with YAML frontmatter (subreddit, title, author, score, comment count, URL, date, flair)
- **Strictly read-only** — no posting, commenting, voting, messaging, or any write operations
- Total API usage is well under 500 calls per week

## What this does NOT do

- **No data redistribution** — pulled content stays on my local machine and is not published or shared
- **No AI/ML model training** — this data is not used to train any models
- **No commercial use** — this is a personal content planning tool, not a product or service
- **No user profile scraping** — I don't collect or analyze user profiles, post histories, or account metadata
- **No high-frequency polling** — this runs once a week, manually triggered

## Setup

1. Create a Reddit "script" application at https://www.reddit.com/prefs/apps/
2. Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

### Environment variables

| Variable | Description |
|---|---|
| `REDDIT_CLIENT_ID` | Your Reddit app client ID |
| `REDDIT_CLIENT_SECRET` | Your Reddit app client secret |
| `REDDIT_USER_AGENT` | A descriptive user agent string (e.g., `career-content-research/0.1 by u/yourname`) |

## Usage

Pull top posts from all configured subreddits:

```bash
python ingest.py
```

Customize the run:

```bash
# All subreddits, top 25 posts each, minimum 50 upvotes to save
python ingest.py --subreddits all --limit 25 --min-score 50

# Specific subreddits
python ingest.py --subreddits resumes,jobs --limit 10 --min-score 20

# Pull comments for posts above a score threshold
python ingest.py --limit 25 --min-score 50 --comment-threshold 100
```

### CLI options

| Flag | Default | Description |
|---|---|---|
| `--subreddits` | `all` | Comma-separated subreddit names, or `all` for the full list |
| `--limit` | `25` | Number of top posts to pull per subreddit |
| `--min-score` | `50` | Minimum upvote score to save a post |
| `--comment-threshold` | `100` | Minimum post score to also pull top-level comments |

## Project structure

```
career-content-research/
├── ingest.py                  # Main ingestion script
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── vault/
    └── signals/
        └── reddit/
            └── {subreddit}/
                └── {date}-{slug}/
                    └── post.md
```

Each `post.md` file contains YAML frontmatter and the post body, followed by top comments if available.
