# stavrobot-plugin-linkedin-posts

Fetches recent posts from any LinkedIn profile using the [Apify](https://apify.com) `apimaestro/linkedin-profile-posts` actor.

## What it does

- Launches an Apify actor run to scrape LinkedIn posts
- Polls asynchronously until the run completes
- Returns posts with text, date, likes, comments, reposts, and URL

## Installation

Tell Stavrobot:

> Install the plugin from https://github.com/stavrobot/plugin-linkedin-posts

Then configure your Apify API token:

> Configure the linkedin-posts plugin with apify_api_key = YOUR_TOKEN

Get your token from: https://console.apify.com/settings/integrations

## Usage

Ask Stavrobot:

> Get the last 20 posts from https://www.linkedin.com/in/someprofile/

## Tool

### `get_linkedin_posts`

| Parameter  | Type    | Description                                              |
|------------|---------|----------------------------------------------------------|
| `username` | string  | LinkedIn profile URL                                     |
| `limit`    | integer | Max posts to fetch (default: 10)                         |

Returns `{ "posts": [...], "count": N }` where each post has `text`, `date`, `likes`, `comments`, `reposts`, `url`.
