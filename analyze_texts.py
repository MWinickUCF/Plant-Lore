#!/usr/bin/env python3
"""
Plant Lore Text Analysis Script
Analyzes historical botanical texts for sentiment, flower names, and word co-occurrences.
"""

import re
import json
from collections import Counter, defaultdict
from pathlib import Path
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')


class TextAnalyzer:
    """Analyzes botanical texts for various literary patterns."""

    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()
        self.stop_words = set(stopwords.words('english'))

        # Common flower names to extract
        self.flower_names = {
            'rose', 'roses', 'lily', 'lilies', 'violet', 'violets', 'daisy', 'daisies',
            'iris', 'orchid', 'orchids', 'tulip', 'tulips', 'carnation', 'carnations',
            'daffodil', 'daffodils', 'sunflower', 'sunflowers', 'poppy', 'poppies',
            'lavender', 'jasmine', 'marigold', 'marigolds', 'peony', 'peonies',
            'hyacinth', 'hyacinths', 'primrose', 'primroses', 'pansy', 'pansies',
            'bluebell', 'bluebells', 'snowdrop', 'snowdrops', 'crocus', 'crocuses',
            'anemone', 'anemones', 'aster', 'asters', 'chrysanthemum', 'chrysanthemums',
            'dahlia', 'dahlias', 'geranium', 'geraniums', 'honeysuckle', 'magnolia',
            'petunia', 'petunias', 'zinnia', 'zinnias', 'azalea', 'azaleas',
            'begonia', 'begonias', 'camellia', 'camellias', 'clematis', 'fuchsia',
            'gardenia', 'gardenias', 'gladiolus', 'hibiscus', 'hollyhock', 'hollyhocks',
            'impatiens', 'larkspur', 'lupin', 'lupins', 'nasturtium', 'nasturtiums',
            'ranunculus', 'snapdragon', 'snapdragons', 'sweet pea', 'sweet peas',
            'wallflower', 'wallflowers', 'wisteria', 'amaryllis', 'arum', 'asphodel',
            'buttercup', 'buttercups', 'clover', 'columbine', 'cowslip', 'cowslips',
            'eglantine', 'forget-me-not', 'forget-me-nots', 'foxglove', 'foxgloves',
            'harebell', 'harebells', 'heartsease', 'hellebore', 'mallow', 'mallows',
            'meadowsweet', 'periwinkle', 'ragged robin', 'rue', 'tansy', 'thistle',
            'thistles', 'woodbine', 'yarrow', 'eglantine', 'gillyflower', 'gillyflowers'
        }

        # Keywords for women/witches context
        self.witch_keywords = {
            'witch', 'witches', 'witchcraft', 'enchantress', 'sorceress', 'hag', 'crone'
        }

        # Common women's names in historical texts
        self.womens_names = {
            'mary', 'elizabeth', 'anne', 'margaret', 'catherine', 'jane', 'alice',
            'helen', 'agnes', 'diana', 'eve', 'flora', 'venus', 'ceres', 'proserpine',
            'persephone', 'aphrodite', 'artemis', 'athena', 'hera', 'demeter',
            'maiden', 'lady', 'ladies', 'woman', 'women', 'wife', 'wives',
            'daughter', 'daughters', 'mother', 'mothers', 'bride', 'brides'
        }

    def strip_gutenberg_header_footer(self, text):
        """Remove Project Gutenberg license headers and footers."""
        # Find start marker
        start_pattern = r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK .+ \*\*\*'
        start_match = re.search(start_pattern, text)

        # Find end marker
        end_pattern = r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK .+ \*\*\*'
        end_match = re.search(end_pattern, text)

        if start_match and end_match:
            return text[start_match.end():end_match.start()].strip()
        return text

    def analyze_sentiment(self, text):
        """Analyze sentiment using VADER."""
        sentences = sent_tokenize(text)
        sentiment_scores = []

        for sentence in sentences:
            scores = self.analyzer.polarity_scores(sentence)
            sentiment_scores.append(scores)

        # Calculate average scores
        if sentiment_scores:
            avg_scores = {
                'positive': sum(s['pos'] for s in sentiment_scores) / len(sentiment_scores),
                'negative': sum(s['neg'] for s in sentiment_scores) / len(sentiment_scores),
                'neutral': sum(s['neu'] for s in sentiment_scores) / len(sentiment_scores),
                'compound': sum(s['compound'] for s in sentiment_scores) / len(sentiment_scores)
            }
        else:
            avg_scores = {'positive': 0, 'negative': 0, 'neutral': 0, 'compound': 0}

        return {
            'average_scores': avg_scores,
            'sentence_count': len(sentences),
            'sentiment_distribution': sentiment_scores[:100]  # Sample for analysis
        }

    def extract_flower_mentions(self, text):
        """Extract and count flower name mentions."""
        text_lower = text.lower()
        words = word_tokenize(text_lower)

        flower_counts = Counter()

        # Check for single-word flower names
        for word in words:
            word_clean = re.sub(r'[^\w\s]', '', word)
            if word_clean in self.flower_names:
                flower_counts[word_clean] += 1

        # Check for multi-word flower names
        for flower in self.flower_names:
            if ' ' in flower:
                count = len(re.findall(r'\b' + re.escape(flower) + r'\b', text_lower))
                if count > 0:
                    flower_counts[flower] = count

        return dict(flower_counts.most_common(50))

    def find_word_cooccurrences(self, text, context_keywords, window_size=50):
        """Find words that co-occur near context keywords."""
        text_lower = text.lower()
        words = word_tokenize(text_lower)
        words_clean = [re.sub(r'[^\w\s]', '', w) for w in words]

        cooccurrences = Counter()

        for i, word in enumerate(words_clean):
            if word in context_keywords:
                # Get context window
                start = max(0, i - window_size)
                end = min(len(words_clean), i + window_size + 1)
                context = words_clean[start:end]

                # Count words in context (excluding stopwords and the keyword itself)
                for context_word in context:
                    if (len(context_word) > 2 and
                        context_word not in self.stop_words and
                        context_word not in context_keywords and
                        context_word.isalpha()):
                        cooccurrences[context_word] += 1

        return dict(cooccurrences.most_common(100))

    def get_word_frequencies(self, text, top_n=100):
        """Get overall word frequencies (excluding stopwords)."""
        text_lower = text.lower()
        words = word_tokenize(text_lower)
        words_clean = [re.sub(r'[^\w\s]', '', w) for w in words
                       if len(w) > 2 and w.isalpha()]

        # Filter out stopwords
        words_filtered = [w for w in words_clean if w not in self.stop_words]

        return dict(Counter(words_filtered).most_common(top_n))

    def analyze_text_file(self, filepath, title):
        """Perform complete analysis on a text file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            raw_text = f.read()

        # Strip Gutenberg metadata
        clean_text = self.strip_gutenberg_header_footer(raw_text)

        print(f"Analyzing {title}...")

        # Perform analyses
        sentiment = self.analyze_sentiment(clean_text)
        flower_mentions = self.extract_flower_mentions(clean_text)

        # Combine witch and women keywords for co-occurrence analysis
        gender_keywords = self.witch_keywords | self.womens_names
        cooccurrences = self.find_word_cooccurrences(clean_text, gender_keywords)

        word_frequencies = self.get_word_frequencies(clean_text)

        # Basic statistics
        words = word_tokenize(clean_text)
        word_count = len(words)
        unique_words = len(set(w.lower() for w in words if w.isalpha()))

        return {
            'title': title,
            'statistics': {
                'word_count': word_count,
                'unique_words': unique_words,
                'lexical_diversity': round(unique_words / word_count, 4) if word_count > 0 else 0
            },
            'sentiment': sentiment,
            'flower_mentions': flower_mentions,
            'flower_count': len(flower_mentions),
            'total_flower_mentions': sum(flower_mentions.values()),
            'witch_women_cooccurrences': cooccurrences,
            'word_frequencies': word_frequencies,
            'clean_text': clean_text[:10000]  # First 10k chars for display
        }


def main():
    """Main analysis pipeline."""
    analyzer = TextAnalyzer()

    # Define texts to analyze
    texts = [
        {
            'filepath': 'Plant Lore Legends and Lyrics Text File.txt',
            'title': 'Plant Lore, Legends, and Lyrics'
        },
        {
            'filepath': 'Plant Lore and Garden Craft of Shakespeare.txt',
            'title': 'The Plant-Lore & Garden-Craft of Shakespeare'
        }
    ]

    results = {}

    for text_info in texts:
        filepath = Path(text_info['filepath'])
        if filepath.exists():
            analysis = analyzer.analyze_text_file(filepath, text_info['title'])
            results[text_info['title']] = analysis
        else:
            print(f"Warning: {filepath} not found")

    # Save results to JSON
    output_file = 'analysis_results.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)

    print(f"\nAnalysis complete! Results saved to {output_file}")

    # Print summary
    print("\n" + "="*60)
    print("ANALYSIS SUMMARY")
    print("="*60)

    for title, data in results.items():
        print(f"\n{title}")
        print("-" * 60)
        print(f"Word Count: {data['statistics']['word_count']:,}")
        print(f"Unique Words: {data['statistics']['unique_words']:,}")
        print(f"Lexical Diversity: {data['statistics']['lexical_diversity']}")
        print(f"Flower Species Mentioned: {data['flower_count']}")
        print(f"Total Flower Mentions: {data['total_flower_mentions']}")
        print(f"Average Sentiment (Compound): {data['sentiment']['average_scores']['compound']:.3f}")
        print(f"\nTop 5 Flowers:")
        for flower, count in list(data['flower_mentions'].items())[:5]:
            print(f"  {flower}: {count}")


if __name__ == '__main__':
    main()
