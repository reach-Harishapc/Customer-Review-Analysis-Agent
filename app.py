from flask import Flask, render_template, jsonify
from database import review_db
from sentiment_analyzer import sentiment_analyzer
from fake_review_detector import fake_review_detector
from insight_extractor import insight_extractor

app = Flask(__name__)

@app.route('/')
def index():
    """Review dashboard."""
    products = review_db.get_all_products()
    
    # Calculate metrics for each product
    for product in products:
        reviews = review_db.get_product_reviews(product['id'])
        
        # Analyze sentiment
        for review in reviews:
            sentiment = sentiment_analyzer.analyze_sentiment(review['text'])
            review['sentiment'] = sentiment['sentiment']
            review['sentiment_score'] = sentiment['sentiment_score']
            
            # Check authenticity
            fake_check = fake_review_detector.detect_fake_review(review)
            review['credibility'] = fake_check['credibility']
        
        product['reviews'] = reviews
    
    return render_template('dashboard.html', products=products)

@app.route('/product/<int:product_id>')
def product_analysis(product_id):
    """Detailed product review analysis."""
    products = review_db.get_all_products()
    product = next((p for p in products if p['id'] == product_id), None)
    
    if not product:
        return "Product not found", 404
    
    reviews = review_db.get_product_reviews(product_id)
    
    # Analyze all reviews
    for review in reviews:
        sentiment = sentiment_analyzer.analyze_sentiment(review['text'])
        review['sentiment'] = sentiment['sentiment']
        review['sentiment_score'] = sentiment['sentiment_score']
        
        fake_check = fake_review_detector.detect_fake_review(review)
        review['credibility'] = fake_check['credibility']
        review['red_flags'] = fake_check.get('red_flags', [])
    
    # Get insights
    insights = insight_extractor.extract_insights(reviews)
    
    # Count suspicious reviews
    suspicious_count = len([r for r in reviews if r.get('credibility') in ['Low', 'Very Low']])
    
    return render_template('product_reviews.html',
                         product=product,
                         reviews=reviews,
                         insights=insights,
                         suspicious_count=suspicious_count)

if __name__ == '__main__':
    # Generate sample data if database is empty
    try:
        if len(review_db.get_all_products()) == 0:
            review_db.generate_sample_data()
            print("Generated sample review data")
    except:
        pass
    
    app.run(debug=True, port=5023)
