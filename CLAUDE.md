# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This repository analyzes historical botanical texts from Project Gutenberg using natural language processing and visualization:

1. **Plant Lore Legends and Lyrics Text File.txt** - "Plant Lore, Legends, and Lyrics" by Richard Folkard (eBook #44638). Myths, traditions, and folklore of the plant kingdom.

2. **Plant Lore and Garden Craft of Shakespeare.txt** - "The Plant-Lore & Garden-Craft of Shakespeare" by Henry Nicholson Ellacombe (eBook #28407). Botanical references in Shakespeare's works.

## Project Structure

```
Plant-Lore/
├── analyze_texts.py              # Python analysis script
├── requirements.txt              # Python dependencies
├── index.html                    # Victorian-styled web interface
├── analysis_results.json         # Generated analysis data (created by script)
└── [source texts]                # Original Project Gutenberg texts
```

## Setup and Build Commands

### Initial Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Download required NLTK data (done automatically on first run)
python -c "import nltk; nltk.download('punkt_tab'); nltk.download('stopwords')"
```

### Running Analysis
```bash
# Run the complete text analysis
python analyze_texts.py

# This generates analysis_results.json with:
# - Sentiment analysis (VADER)
# - Flower name extraction
# - Word co-occurrence near witch/women keywords
# - Overall word frequencies
# - Text statistics
```

### Viewing Results

The web interface requires the HTML and JSON files to be served together. There are several ways to view it:

**Option 1: View Locally (Recommended)**
```bash
# Clone the repository
git clone https://github.com/MWinickUCF/Plant-Lore.git
cd Plant-Lore

# Open index.html in a browser
open index.html           # macOS
xdg-open index.html      # Linux
start index.html         # Windows
```

**Option 2: GitHub Pages**
If GitHub Pages is enabled for this repository, the interface will be available at:
`https://MWinickUCF.github.io/Plant-Lore/`

**Option 3: HTML Preview Service**
Use a service like htmlpreview to view directly from GitHub:
`https://htmlpreview.github.io/?https://github.com/MWinickUCF/Plant-Lore/blob/claude/init-project-01QXvffgUcW3szMbvgQFKHjx/index.html`

(Update the branch name in the URL to match your current branch)

**Note**: Clicking on `index.html` in the GitHub web interface will only show the source code, not the rendered page. You must use one of the methods above to view the interactive visualization.

## Architecture

### Text Analysis Pipeline (`analyze_texts.py`)

The `TextAnalyzer` class processes both texts through several stages:

1. **Text Cleaning**: Strips Project Gutenberg headers/footers using regex pattern matching
2. **Sentiment Analysis**: Uses VADER to calculate positive/negative/neutral scores for sentences
3. **Flower Extraction**: Pattern matches against 100+ flower names (single and multi-word)
4. **Co-occurrence Analysis**: Finds words within a 50-word window of witch/women-related keywords
5. **Statistics Generation**: Calculates word counts, unique words, and lexical diversity

Key analysis parameters:
- Context window: 50 words for co-occurrence
- Stopwords: Standard English (NLTK)
- Sentiment: VADER compound scores range from -1 (negative) to +1 (positive)

### Web Interface (`index.html`)

Single-file HTML application with embedded CSS and JavaScript:

- **Styling**: Victorian-themed with serif fonts, burgundy/gold/cream color scheme
- **Visualizations**: D3.js word clouds for frequency, flowers, and co-occurrences
- **Interactivity**:
  - Text selector to switch between the two books
  - Tab navigation for different analysis views
  - Real-time search with highlighted results
  - Comparative statistics table

The interface loads `analysis_results.json` client-side and renders all visualizations dynamically.

## Text Analysis Specifications

### Flower Name Detection
The analyzer recognizes 100+ flower species including:
- Common flowers (rose, lily, violet, daisy)
- Shakespeare-era flowers (eglantine, gillyflower, heartsease)
- Multi-word names (sweet pea, forget-me-not, ragged robin)

### Witch/Women Context Analysis
Tracks words co-occurring with:
- **Witch keywords**: witch, witches, witchcraft, enchantress, sorceress, hag, crone
- **Women keywords**: Common female names, gendered terms (woman, lady, maiden, mother, bride)
- **Purpose**: Analyze how botanical folklore intersects with feminine and supernatural themes

### Output Format (`analysis_results.json`)
```json
{
  "Text Title": {
    "statistics": { "word_count", "unique_words", "lexical_diversity" },
    "sentiment": { "average_scores", "sentence_count" },
    "flower_mentions": { "flower_name": count },
    "witch_women_cooccurrences": { "word": count },
    "word_frequencies": { "word": count }
  }
}
```

## Licensing

Source texts are provided under the Project Gutenberg License. Analysis code and visualizations are part of this repository.
