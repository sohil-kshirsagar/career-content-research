#!/usr/bin/env python3
"""Pull top career-related posts from Reddit and save as local markdown files."""

import argparse
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import praw
from dotenv import load_dotenv

load_dotenv()

DEFAULT_SUBREDDITS = [
    "careerguidance",
    "resumes",
    "jobs",
    "cscareerquestions",
    "recruitinghell",
    "interviews",
    "careeradvice",
    "experienceddevs",
]

VAULT_DIR = Path("vault/signals/reddit")


def get_reddit() -> praw.Reddit:
    return praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        user_agent=os.environ["REDDIT_USER_AGENT"],
    )


def slugify(text: str, max_len: int = 60) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text[:max_len].rstrip("-")


def post_dir(subreddit: str, created_utc: float, title: str) -> Path:
    date_str = datetime.fromtimestamp(created_utc, tz=timezone.utc).strftime("%Y-%m-%d")
    slug = slugify(title)
    return VAULT_DIR / subreddit.lower() / f"{date_str}-{slug}"


def format_post(submission, include_comments: bool) -> str:
    created = datetime.fromtimestamp(submission.created_utc, tz=timezone.utc)
    flair = submission.link_flair_text or ""

    frontmatter = (
        f"---\n"
        f"subreddit: {submission.subreddit.display_name}\n"
        f"title: \"{submission.title.replace(chr(34), chr(39))}\"\n"
        f"author: {submission.author.name if submission.author else '[deleted]'}\n"
        f"score: {submission.score}\n"
        f"upvote_ratio: {submission.upvote_ratio}\n"
        f"num_comments: {submission.num_comments}\n"
        f"url: https://reddit.com{submission.permalink}\n"
        f"created_date: {created.strftime('%Y-%m-%d %H:%M:%S UTC')}\n"
        f"flair: \"{flair}\"\n"
        f"---\n"
    )

    body = submission.selftext or ""
    sections = [frontmatter, f"# {submission.title}\n", body]

    if include_comments:
        submission.comment_sort = "top"
        submission.comments.replace_more(limit=0)
        comments = submission.comments.list()[:20]  # top-level, capped at 20

        if comments:
            sections.append("\n## Top Comments\n")
            for comment in comments:
                if not hasattr(comment, "body"):
                    continue
                author = comment.author.name if comment.author else "[deleted]"
                sections.append(
                    f"### u/{author} (score: {comment.score})\n\n"
                    f"{comment.body}\n\n---\n"
                )

    return "\n".join(sections)


def ingest(subreddits: list[str], limit: int, min_score: int, comment_threshold: int):
    reddit = get_reddit()
    print(f"Authenticated as read-only: {reddit.read_only}")

    for sub_name in subreddits:
        print(f"\n--- r/{sub_name} ---")
        subreddit = reddit.subreddit(sub_name)
        saved = 0

        for submission in subreddit.top(time_filter="week", limit=limit):
            if submission.score < min_score:
                continue

            dest = post_dir(sub_name, submission.created_utc, submission.title)

            if dest.exists():
                print(f"  skip (exists): {submission.title[:60]}")
                continue

            include_comments = submission.score >= comment_threshold
            content = format_post(submission, include_comments)

            dest.mkdir(parents=True, exist_ok=True)
            (dest / "post.md").write_text(content, encoding="utf-8")
            saved += 1
            tag = "+comments" if include_comments else ""
            print(f"  saved {tag}: {submission.title[:60]}")

        print(f"  {saved} new posts saved from r/{sub_name}")


def main():
    parser = argparse.ArgumentParser(description="Pull top Reddit posts for content research.")
    parser.add_argument(
        "--subreddits",
        default="all",
        help="Comma-separated subreddit names, or 'all' for the default list",
    )
    parser.add_argument("--limit", type=int, default=25, help="Posts to pull per subreddit")
    parser.add_argument("--min-score", type=int, default=50, help="Minimum score to save a post")
    parser.add_argument(
        "--comment-threshold",
        type=int,
        default=100,
        help="Minimum post score to also pull top-level comments",
    )
    args = parser.parse_args()

    if args.subreddits == "all":
        subreddits = DEFAULT_SUBREDDITS
    else:
        subreddits = [s.strip() for s in args.subreddits.split(",")]

    ingest(subreddits, args.limit, args.min_score, args.comment_threshold)


if __name__ == "__main__":
    main()
