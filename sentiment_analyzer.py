from typing import Dict, List
import re

class SentimentAnalyzer:
    """Analyze sentiment in customer reviews."""
    
    def __init__(self):
        # Positive keywords
        self.positive_words = {
            'excellent', 'amazing', 'great', 'fantastic', 'wonderful', 'perfect',
            'love', 'loved', 'awesome', 'outstanding', 'superb', 'brilliant',
            'best', 'good', 'nice', 'pleasant', 'quality', 'recommend',
            'happy', 'satisfied', 'impressive', 'beautiful', 'sturdy', 'durable',
            'worth', 'valuable', 'fast', 'quick', 'comfortable', 'easy'
        }
        
        # Negative keywords
        self.negative_words = {
            'terrible', 'awful', 'horrible', 'bad', 'poor', 'worst',
            'hate', 'disappointed', 'disappointing', 'useless', 'waste',
            'broken', 'defective', 'damaged', 'cheap', 'flimsy', 'weak',
            'slow', 'difficult', 'uncomfortable', 'overpriced', 'expensive',
            'never', 'not', 'don\'t', 'doesn\'t', 'won\'t', 'can\'t',
            'issue', 'problem', 'complaint', 'return', 'refund', 'fake'
        }
        
        # Aspect keywords
        self.aspect_keywords = {
            'quality': ['quality', 'build', 'material', 'construction', 'sturdy', 'durable'],
            'shipping': ['shipping', 'delivery', 'arrived', 'packaging', 'fast', 'slow'],
            'service': ['service', 'support', 'customer', 'help', 'response'],
            'value': ['price', 'value', 'worth', 'expensive', 'cheap', 'affordable']
        }
    
    def analyze_sentiment(self, review_text: str) -> Dict:
        """
        Analyze sentiment of a review.
        
        Args:
            review_text: Review text
        
        Returns:
            Sentiment analysis results
        """
        if not review_text:
            return {
                'sentiment_score': 0,
                'sentiment': 'Neutral',
                'positive_count': 0,
                'negative_count': 0
            }
        
        # Convert to lowercase
        text_lower = review_text.lower()
        
        # Count positive and negative words
        positive_count = sum(1 for word in self.positive_words if word in text_lower)
        negative_count = sum(1 for word in self.negative_words if word in text_lower)
        
        # Calculate sentiment score (-1 to +1)
        total_words = positive_count + negative_count
        if total_words == 0:
            sentiment_score = 0
        else:
            sentiment_score = (positive_count - negative_count) / total_words
        
        # Classify sentiment
        if sentiment_score >= 0.6:
            sentiment = 'Very Positive'
        elif sentiment_score >= 0.2:
            sentiment = 'Positive'
        elif sentiment_score >= -0.2:
            sentiment = 'Neutral'
        elif sentiment_score >= -0.6:
            sentiment = 'Negative'
        else:
            sentiment = 'Very Negative'
        
        return {
            'sentiment_score': round(sentiment_score, 2),
            'sentiment': sentiment,
            'positive_count': positive_count,
            'negative_count': negative_count,
            'confidence': 'high' if total_words >= 5 else 'medium' if total_words >= 2 else 'low'
        }
    
    def analyze_aspects(self, review_text: str) -> Dict:
        """Analyze sentiment for specific aspects."""
        text_lower = review_text.lower()
        
        aspect_sentiments = {}
        
        for aspect, keywords in self.aspect_keywords.items():
            # Check if aspect is mentioned
            mentioned = any(keyword in text_lower for keyword in keywords)
            
            if mentioned:
                # Get sentiment for this aspect (simplified)
                aspect_sentiments[aspect] = {
                    'mentioned': True,
                    'sentiment': 'Positive' if any(word in text_lower for word in self.positive_words) else 'Negative'
                }
            else:
                aspect_sentiments[aspect] = {'mentioned': False}
        
        return aspect_sentiments
    
    def extract_keywords(self, review_text: str, top_n: int = 5) -> List[str]:
        """Extract important keywords from review."""
        # Simple keyword extraction - get words longer than 4 characters
        words = re.findall(r'\b\w{5,}\b', review_text.lower())
        
        # Filter out common words
        common_words = {'about', 'their', 'would', 'there', 'which', 'these', 'really', 'product'}
        keywords = [w for w in words if w not in common_words]
        
        # Count frequency
        keyword_freq = {}
        for word in keywords:
            keyword_freq[word] = keyword_freq.get(word, 0) + 1
        
        # Get top keywords
        sorted_keywords = sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)
        
        return [k for k, v in sorted_keywords[:top_n]]

# Global sentiment analyzer
sentiment_analyzer = SentimentAnalyzer()
