# Iowa City Case Study

Authors: @kwis7 and @leesflores

Historical study context; the current explorer is at `01_site_html/interface.html`.

**Evidence status:** The aggregate figures below are carried forward from the existing project write-up. They were not recomputed or independently verified for release 0.2.0. The source corpus, original run receipt and historical notebook bodies are outside this public candidate. These are historical reported results, not results of the synthetic demo. The documented collection window is 2025-08-23 to 2025-11-13; its underlying source timestamps were not rechecked in this release. Original code revision, exact model parameters and run date are unavailable in the public evidence record.

## Project Question

How can people quickly learn what is happening in a city, which places are being discussed, and who is active in those conversations?

This project uses `r/IowaCity` as an example and treats a city subreddit as a local knowledge network. The method combines topic modeling, location extraction, sentiment ranking, and user reply networks.

The deeper challenge is that local knowledge is often tacit. New residents may not know which questions to ask, which places are socially important, which local complaints are recurring, or which topics cluster around a neighborhood or business. Reddit is useful because it contains informal local traces that are difficult to find in official guides.

## Motivation

Local knowledge is hard to collect when someone is new to a city or not deeply connected to local communities. A city subreddit can reveal:

- recurring questions from newcomers;
- venues, businesses, neighborhoods, and institutions people mention;
- topic clusters such as food, politics, housing, events, and traffic;
- users who repeatedly contribute to particular topics or locations.

The same workflow can be reused for other city subreddits if the input data follows the expected schema.

## Historically reported dataset

The full working data is not included in the public candidate because it contains Reddit usernames and post/comment text. Aggregate metrics from the local working copy:

| Metric | Value |
|---|---:|
| Top-level posts | 993 |
| Flattened interactions | 13,398 |
| Replies | 12,405 |
| Non-deleted active authors | 3,516 |
| Time window | 2025-08-23 to 2025-11-13 |
| Rows with location annotations | 3,262 |
| Location coverage | 24.3% |
| Unique extracted locations | 697 |
| Reply edges built by package interface | 10,739 |

Top extracted locations in the local working copy:

| Location | Mentions |
|---|---:|
| coralville | 365 |
| downtown | 272 |
| cedar rapid | 219 |
| north liberty | 162 |
| hyvee | 109 |
| university iowa hospitals clinic | 87 |
| iowa city pedestrian mall | 54 |
| tiffin | 53 |
| east side | 40 |

## Method

### 1. Data Preparation

The raw subreddit records are flattened into post/comment rows with:

- `text_id`;
- `author`;
- `target_id`;
- `timestamp`;
- `interaction_type`;
- `full_post_text`.

### 2. Location Extraction

The original workflow used named-entity detection plus a location dictionary to validate and normalize physical places. The package interface expects these annotations as a separate `location` or `locations` column that can be merged by `text_id`.

### 3. Topic Modeling

The historical workflow description reports text cleaning, n-grams, topic-count screening and LDA assignments. Those training steps are not included in the public package. Reported output fields were:

- `dominant_topic`;
- `topic_contribution`.

Topic labels used in the Iowa City example:

| Topic ID | Label | Rows |
|---:|---|---:|
| 0 | Local Politics & Voting | 1,287 |
| 1 | Community Life & Work | 1,640 |
| 2 | Crime & Incidents | 915 |
| 3 | Local Events & Meetups | 946 |
| 4 | Social Issues & Rights | 815 |
| 5 | Nostalgia & City History | 1,015 |
| 6 | Policing, Rants & Controversies | 1,519 |
| 7 | Food & Recommendations | 1,717 |
| 8 | Traffic Complaints & Rants | 1,154 |
| 9 | Newcomers & Moving | 1,003 |
| 10 | Housing & Services Help | 1,387 |

### 4. Network Analysis

The reply network connects users when one user replies to another. The package returns a weighted edge table, which can be loaded into `networkx` for centrality, reciprocity, community detection, or visualization.

The location-topic network connects extracted places to discussion topics. This supports questions such as:

- Which locations are linked to food recommendations?
- Which venues bridge multiple topics?
- Which places attract positive or negative sentiment?

### 5. Smart Guide Interface

The original notebook included an interactive Smart Guide. The current release includes callable Python functions and a static browser explorer. The interface can open with synthetic sample data or load matching topic/location CSVs from the workflow.

- search by topic;
- search by location or keyword;
- rank by sentiment or topic-specific user activity;
- summarize businesses, venues, or neighborhoods.

## Example Target Summary

The prior write-up reports the following aggregate target summary from the historical corpus. It has not been recalculated for this release; lexical scores are not business-quality judgments. User identifiers are omitted.

| Target | Mentions | Primary Topic | Avg. Sentiment |
|---|---:|---|---:|
| Gabes | 36 | 5: Nostalgia & City History | 0.259 |
| Hy-Vee | 115 | 5: Nostalgia & City History | 0.191 |
| New Pi | 32 | 7: Food & Recommendations | 0.375 |
| Walmart | 28 | 7: Food & Recommendations | 0.250 |
| Deadwood | 21 | 1: Community Life & Work | 0.238 |

## Reuse Beyond Iowa City

To apply the workflow to another city subreddit:

1. collect or prepare flattened subreddit rows;
2. add topic labels and topic contribution scores;
3. add location annotations;
4. load the data with `load_city_data()`;
5. run guide search, target summaries, and reply-edge construction.

The Iowa City data functions as the example case. The reusable contribution is the analysis pattern and package interface.
