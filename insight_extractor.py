from typing import Dict, List
from collections import Counter
import re

class InsightExtractor:
    """Extract insights and themes from reviews."""
    
    def __init__(self):
        # Common product aspects
        self.aspect_categories = {
            'quality': ['quality', 'build', 'construction', 'material', 'made', 'sturdy', 'durable', 'solid'],
            'size': ['size', 'fit', 'large', 'small', 'big', 'tiny', 'dimensions'],
            'appearance': ['color', 'look', 'appearance', 'design', 'style', 'beautiful', 'ugly'],
            'performance': ['work', 'function', 'performance', 'speed', 'power', 'efficient'],
            'price': ['price', 'value', 'worth', 'expensive', 'cheap', 'affordable', 'cost'],
            'ease_of_use': ['easy', 'simple', 'complicated', 'difficult', 'user-friendly', 'intuitive']
        }
    
    def extract_insights(self, reviews: List[Dict]) -> Dict:
        """
        Extract key insights from multiple reviews.
        
        Args:
            reviews: List of reviews with 'text', 'rating'
        
        Returns:
            Extracted insights
        """
        if not reviews:
            return {'themes': {}, 'pros': [], 'cons': [], 'common_words': []}
        
        # Combine all review texts
        all_text = ' '.join([r.get('text', '') for r in reviews]).lower()
        
        # Extract themes
        themes = self._identify_themes(reviews)
        
        # Extract pros and cons
        pros = self._extract_pros(reviews)
        cons = self._extract_cons(reviews)
        
        # Get most common words
        common_words = self._get_common_words(all_text)
        
        # Analyze rating distribution
        ratings = [r.get('rating', 3) for r in reviews]
        rating_dist = self._analyze_rating_distribution(ratings)
        
        return {
            'total_reviews': len(reviews),
            'themes': themes,
            'pros': pros[:5],  # Top 5
            'cons': cons[:5],  # Top 5
            'common_words': common_words[:10],
            'rating_distribution': rating_dist
        }
    
    def _identify_themes(self, reviews: List[Dict]) -> Dict:
        """Identify common themes in reviews."""
        theme_counts = {theme: 0 for theme in self.aspect_categories.keys()}
        theme_sentiments = {theme: {'positive': 0, 'negative': 0} for theme in self.aspect_categories.keys()}
        
        for review in reviews:
            text = review.get('text', '').lower()
            rating = review.get('rating', 3)
            is_positive = rating >= 4
            
            for theme, keywords in self.aspect_categories.items():
                if any(keyword in text for keyword in keywords):
                    theme_counts[theme] += 1
                    if is_positive:
                        theme_sentiments[theme]['positive'] += 1
                    else:
                        theme_sentiments[theme]['negative'] += 1
        
        # Build theme insights
        themes = {}
        for theme, count in theme_counts.items():
            if count > 0:
                pos = theme_sentiments[theme]['positive']
                neg = theme_sentiments[theme]['negative']
                sentiment = 'Positive' if pos > neg else ('Negative' if neg > pos else 'Mixed')
                
                themes[theme] = {
                    'mention_count': count,
                    'sentiment': sentiment,
                    'positive_mentions': pos,
                    'negative_mentions': neg
                }
        
        return themes
    
    def _extract_pros(self, reviews: List[Dict]) -> List[str]:
        """Extract common positive points."""
        pros_keywords = []
        
        for review in reviews:
            if review.get('rating', 3) >= 4:
                text = review.get('text', '').lower()
                # Simple extraction - look for positive keywords
                if 'quality' in text:
                    pros_keywords.append('Good quality')
                if 'fast' in text or 'quick' in text:
                    pros_keywords.append('Fast delivery')
                if 'easy' in text:
                    pros_keywords.append('Easy to use')
                if 'value' in text or 'worth' in text:
                    pros_keywords.append('Good value')
                if 'love' in text or 'perfect' in text:
                    pros_keywords.append('Customer satisfaction')
        
        # Count frequency
        pros_counter = Counter(pros_keywords)
        return [pro for pro, count in pros_counter.most_common(5)]
    
    def _extract_cons(self, reviews: List[Dict]) -> List[str]:
        """Extract common negative points."""
        cons_keywords = []
        
        for review in reviews:
            if review.get('rating', 3) <= 2:
                text = review.get('text', '').lower()
                # Simple extraction - look for negative keywords
                if 'broke' in text or 'broken' in text or 'defective' in text:
                    cons_keywords.append('Quality issues')
                if 'small' in text or 'size' in text:
                    cons_keywords.append('Size concerns')
                if 'slow' in text or 'late' in text:
                    cons_keywords.append('Slow delivery')
                if 'expensive' in text or 'overpriced' in text:
                    cons_keywords.append('Too expensive')
                if 'difficult' in text or 'complicated' in text:
                    cons_keywords.append('Hard to use')
        
        # Count frequency
        cons_counter = Counter(cons_keywords)
        return [con for con, count in cons_counter.most_common(5)]
    
    def _get_common_words(self, text: str) -> List[str]:
        """Get most common meaningful words."""
        # Extract words (5+ characters)
        words = re.findall(r'\b\w{5,}\b', text.lower())
        
        # Filter out very common words
        stopwords = {
            'product', 'items', 'purchased', 'ordered', 'received', 'buying',
            'would', 'could', 'should', 'really', 'about', 'their', 'these',
            'there', 'which', 'where', 'other', 'after', 'before'
        }
        
        filtered_words = [w for w in words if w not in stopwords]
        
        # Count frequency
        word_counter = Counter(filtered_words)
        
        return [word for word, count in word_counter.most_common(10)]
    
    def _analyze_rating_distribution(self, ratings: List[int]) -> Dict:
        """Analyze rating distribution."""
        rating_counts = Counter(ratings)
        total = len(ratings)
        
        distribution = {}
        for rating in [1, 2, 3, 4, 5]:
            count = rating_counts.get(rating, 0)
            distribution[f'{rating}_star'] = {
                'count': count,
                'percentage': round((count / total * 100) if total > 0 else 0, 1)
            }
        
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        
        return {
            'average_rating': round(avg_rating, 2),
            'distribution': distribution,
            'total_reviews': total
        }

# Global insight extractor
insight_extractor = InsightExtractor()
