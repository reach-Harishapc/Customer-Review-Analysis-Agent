from typing import Dict, List
from datetime import datetime
from collections import Counter

class FakeReviewDetector:
    """Detect potentially fake or suspicious reviews."""
    
    def __init__(self):
        # Generic phrases often used in fake reviews
        self.generic_phrases = [
            'highly recommend',
            'best product ever',
            'five stars',
            'must buy',
            'great product',
            'very good',
            'nice product'
        ]
    
    def detect_fake_review(self, review: Dict, user_reviews: List[Dict] = None) -> Dict:
        """
        Detect if a review might be fake.
        
        Args:
            review: Review with 'text', 'rating', 'date', 'user_id'
            user_reviews: Other reviews from same user
        
        Returns:
            Fake detection results
        """
        red_flags = []
        suspicion_score = 0
        
        review_text = review.get('text', '')
        rating = review.get('rating', 3)
        
        # Check 1: Very short review with extreme rating
        if len(review_text) < 20:
            if rating == 5 or rating == 1:
                red_flags.append('Very short review with extreme rating')
                suspicion_score += 25
        
        # Check 2: Generic language
        generic_count = sum(1 for phrase in self.generic_phrases if phrase in review_text.lower())
        if generic_count >= 2:
            red_flags.append('Uses generic phrases')
            suspicion_score += 20
        
        # Check 3: Lack of specific details
        has_specifics = any(word in review_text.lower() for word in ['size', 'color', 'material', 'feature', 'day', 'week', 'month'])
        if not has_specifics and len(review_text) > 50:
            red_flags.append('Lacks specific product details')
            suspicion_score += 15
        
        # Check 4: All caps or excessive punctuation
        if review_text.isupper() or review_text.count('!') > 3:
            red_flags.append('Excessive caps or punctuation')
            suspicion_score += 10
        
        # Check 5: User posting multiple reviews quickly
        if user_reviews and len(user_reviews) > 1:
            # Check if multiple reviews posted same day
            review_dates = [r.get('date', '') for r in user_reviews]
            date_counts = Counter(review_dates)
            if max(date_counts.values()) >= 3:
                red_flags.append('Multiple reviews posted same day')
                suspicion_score += 30
        
        # Calculate authenticity score (inverse of suspicion)
        authenticity_score = max(0, 100 - suspicion_score)
        
        # Determine credibility
        if authenticity_score >= 80:
            credibility = 'High'
        elif authenticity_score >= 60:
            credibility = 'Medium'
        elif authenticity_score >= 40:
            credibility = 'Low'
        else:
            credibility = 'Very Low'
        
        return {
            'authenticity_score': authenticity_score,
            'credibility': credibility,
            'red_flags': red_flags,
            'is_suspicious': authenticity_score < 60,
            'recommendation': 'Review flagged for manual verification' if authenticity_score < 60 else 'Appears authentic'
        }
    
    def detect_duplicate_reviews(self, reviews: List[Dict], similarity_threshold: float = 0.8) -> List[Dict]:
        """
        Find potentially duplicate or very similar reviews.
        
        Args:
            reviews: List of reviews
            similarity_threshold: Threshold for similarity (0-1)
        
        Returns:
            List of duplicate pairs
        """
        duplicates = []
        
        for i, review1 in enumerate(reviews):
            for j, review2 in enumerate(reviews[i+1:], i+1):
                text1 = review1.get('text', '').lower()
                text2 = review2.get('text', '').lower()
                
                # Simple similarity check - exact match or very similar
                if text1 == text2:
                    duplicates.append({
                        'review1_id': review1.get('id'),
                        'review2_id': review2.get('id'),
                        'similarity': 1.0,
                        'reason': 'Exact duplicate'
                    })
                elif len(text1) > 20 and len(text2) > 20:
                    # Check if one contains the other
                    if text1 in text2 or text2 in text1:
                        duplicates.append({
                            'review1_id': review1.get('id'),
                            'review2_id': review2.get('id'),
                            'similarity': 0.9,
                            'reason': 'Very similar content'
                        })
        
        return duplicates

# Global fake review detector
fake_review_detector = FakeReviewDetector()
