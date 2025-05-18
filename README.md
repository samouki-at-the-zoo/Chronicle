# Chronicle

US-Mexico Border Migration Coverage Analysis

This project analyses newspaper coverage of migrant deaths along the US-Mexico border, scraping and classifying articles from three regional newspapers:
- The Texas Tribune
- Arizona Daily (Tucson.com)
- The San Diego Union-Tribune

## Project Overview

The pipeline collects articles from these sources, processes them, and uses AI to classify how each article explains or attributes migrant deaths according to 10 pre-defined categories.

### Classification Categories

<!-- @swik43 - add your categories here -->

## How the Pipeline Works

The project is organised in a sequential pipeline with four main stages:

### 1. Web Scraping
Articles are scraped from each newspaper's website and stored locally.

### 2. Data Processing
Raw HTML is processed to extract article headlines, content, and publication dates, which are then standardised into a consistent JSON format.

### 3. AI Classification
Articles are sent in batches to OpenAI's GPT-4 model, which analyses each article and classifies it according to the 10 categories above.

### 4. Results Compilation
Classification results are matched with the original articles and compiled into CSV files for analysis.

## Prerequisites

- Python 3.8 or higher
- OpenAI API key (for article classification)
- UV package manager (https://github.com/astral-sh/uv)
- Required Python packages (listed in pyproject.toml)

## Installation

1. Clone this repository
2. Install dependencies using UV:
```bash
uv pip install -e .
```
or to create a virtual environment:
```bash
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .
```
3. Create a `.env` file in the project root with your OpenAI API key:
```
OPEN_AI_KEY=your_openai_api_key_here
```

## Running the Pipeline


### Complete Pipeline

To run the entire pipeline from scraping to classification:

```bash
python src/main.py
```

This script coordinates the entire process. When run:
- It will check if there's existing data and prompt you for confirmation (y/n)
- You can skip this confirmation by using the `--continue` flag: `python src/main.py --continue`
- It won't reset data by default, allowing you to resume processing from where it left off

The pipeline includes:
- Processing articles from all three newspapers
- Classifying articles using the OpenAI API
- Compiling results into CSV files

### Resetting Data

If you need to restart from scratch, you can reset all data:

```bash
python src/reset.py
```

>[!Warning]
>This will prompt for confirmation since it's a destructive action that deletes all processed data and classifications.

### Running Individual Components

If you've already completed some stages or want to run parts separately:

#### Article Scraping

```bash
# For Texas Tribune articles
python src/texas_article_processing.py

# For Arizona Daily articles
python src/arizona_article_processing.py
```

#### Classification Only

If you already have the article data and just want to run classification:

```bash
python src/classify.py
```

#### Export Classification Results Only

If you have already classified articles and just want to compile results:

```bash
python  src/export.py
```

## Output Structure

The results are organised as follows:

```
out/
├── arizona/
│   ├── article_content.json       # Raw article data
│   ├── classifications/           # Individual classification batches
│   │   └── output.csv             # Final compiled results
│   ├── failed_articles.txt        # IDs of articles that failed processing
│   └── processed_articles.txt     # IDs of successfully processed articles
├── sandiego/
│   └── [same structure as above]
└── texas/
    └── [same structure as above]
```

## Key Files for Analysis

For analysing the results, the most important files are:

- `out/texas/classifications/output.csv`
- `out/arizona/classifications/output.csv`
- `out/sandiego/classifications/output.csv`

These CSV files contain:
- Article ID (unique identifier with newspaper prefix)
- Newspaper name
- Headline
- Publication date
- Binary indicators for each of the classification categories

## Notes for Analysts

- The classification is performed using GPT-4, following the prompt in `src/prompt.py`
- Multiple categories can apply to a single article
- Categories are represented as binary values (0/1) in the output CSV
- Articles that do not mention migrant deaths are excluded from classification

## Troubleshooting

- If OpenAI API rate limits are hit, the script will automatically retry with exponential backoff
- Check `failed_articles.txt` files to see which articles couldn't be processed
- If you need to restart the classification process, run `python src/reset.py` first to clear previous outputs
