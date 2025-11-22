import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import random

class ReviewDatabase:
    def __init__(self, db_path: str = "reviews.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                category TEXT,
                avg_rating REAL DEFAULT 0,
                total_reviews INTEGER DEFAULT 0
            )
        ''')
        
        # Create reviews table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                user_id TEXT,
                rating INTEGER,
                text TEXT,
                date TEXT,
                sentiment_score REAL DEFAULT 0,
                authenticity_score INTEGER DEFAULT 100,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_product(self, name: str, category: str) -> int:
        """Add a product."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('INSERT INTO products (name, category) VALUES (?, ?)', (name, category))
        
        product_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return product_id
    
    def add_review(self, review: Dict) -> int:
        """Add a review."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO reviews (product_id, user_id, rating, text, date, sentiment_score, authenticity_score)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            review['product_id'],
            review.get('user_id', 'user_001'),
            review['rating'],
            review['text'],
            review.get('date', datetime.now().isoformat()),
            review.get('sentiment_score', 0),
            review.get('authenticity_score', 100)
        ))
        
        review_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Update product stats
        self._update_product_stats(review['product_id'])
        
        return review_id
    
    def get_product_reviews(self, product_id: int) -> List[Dict]:
        """Get all reviews for a product."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM reviews WHERE product_id = ? ORDER BY date DESC', (product_id,))
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_all_products(self) -> List[Dict]:
        """Get all products."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM products')
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def _update_product_stats(self, product_id: int):
        """Update product rating statistics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Calculate average rating
        cursor.execute('SELECT AVG(rating), COUNT(*) FROM reviews WHERE product_id = ?', (product_id,))
        avg_rating, total_reviews = cursor.fetchone()
        
        # Update product
        cursor.execute('''
            UPDATE products 
            SET avg_rating = ?, total_reviews = ?
            WHERE id = ?
        ''', (avg_rating or 0, total_reviews or 0, product_id))
        
        conn.commit()
        conn.close()
    
    def generate_sample_data(self):
        """Generate sample products and reviews for demo."""
        # Sample product
        product_id = self.add_product('Wireless Bluetooth Headphones', 'Electronics')
        
        # Sample reviews
        sample_reviews = [
            {'rating': 5, 'text': 'Excellent sound quality and very comfortable! Love these headphones. Highly recommend.'},
            {'rating': 4, 'text': 'Great product for the price. Battery life is impressive and easy to pair with my phone.'},
            {'rating': 5, 'text': 'Perfect! Best headphones I have ever owned. The noise cancellation works amazingly well.'},
            {'rating': 2, 'text': 'Disappointed with the build quality. Broke after 2 weeks of normal use. Not worth the price.'},
            {'rating': 3, 'text': 'Decent headphones but a bit uncomfortable for long wear. Sound is good though.'},
            {'rating': 5, 'text': 'Amazing product! Fast shipping, great quality, perfect fit. Could not be happier!'},
            {'rating': 1, 'text': 'Terrible. Stopped working after 3 days. Complete waste of money. Do not buy.'},
            {'rating': 4, 'text': 'Good value for money. Minor issues with the microphone but overall satisfied with purchase.'},
            {'rating': 5, 'text': 'Love them! Comfortable, stylish, and the sound quality is outstanding. Worth every penny.'},
            {'rating': 2, 'text': 'Expected better quality. The material feels cheap and flimsy. Returning this product.'}
        ]
        
        for review_data in sample_reviews:
            review_data['product_id'] = product_id
            self.add_review(review_data)

# Global database instance
review_db = ReviewDatabase()
