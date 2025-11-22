import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json

from sentiment_analyzer import sentiment_analyzer
from fake_review_detector import fake_review_detector
from insight_extractor import insight_extractor
from database import review_db

# Load environment variables
load_dotenv("../.env")

# Set Google API key
if not os.environ.get('GOOGLE_API_KEY'):
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

# Initialize Gemini
gemini_llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.7)

@tool
def analyze_single_review(review_text: str, rating: int = 5) -> str:
    """
    Analyze a single review for sentiment and authenticity.
    Args:
        review_text: Review text
        rating: Star rating (1-5)
    Returns:
        JSON analysis
    """
    try:
        # Sentiment analysis
        sentiment = sentiment_analyzer.analyze_sentiment(review_text)
        
        # Fake detection
        review_data = {'text': review_text, 'rating': rating}
        fake_detection = fake_review_detector.detect_fake_review(review_data)
        
        # Keywords
        keywords = sentiment_analyzer.extract_keywords(review_text)
        
        return json.dumps({
            'sentiment': sentiment,
            'authenticity': fake_detection,
            'keywords': keywords
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def get_product_insights(product_id: int = 1) -> str:
    """
    Get insights from all reviews for a product.
    Args:
        product_id: Product ID
    Returns:
        JSON insights
    """
    try:
        reviews = review_db.get_product_reviews(product_id)
        
        if not reviews:
            return json.dumps({"error": "No reviews found"})
        
        # Extract insights
        insights = insight_extractor.extract_insights(reviews)
        
        # Find suspicious reviews
        suspicious = [r for r in reviews if r.get('authenticity_score', 100) < 60]
        
        return json.dumps({
            'insights': insights,
            'suspicious_review_count': len(suspicious),
            'total_reviews': len(reviews)
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def summarize_reviews(product_name: str, total_reviews: int = 10, avg_rating: float = 4.2) -> str:
    """
    Generate a summary of product reviews using Gemini.
    Args:
        product_name: Product name
        total_reviews: Number of reviews
        avg_rating: Average rating
    Returns:
        Summary text
    """
    try:
        prompt = f"""Summarize customer feedback for "{product_name}".

Reviews: {total_reviews} total, {avg_rating}/5.0 average rating

Provide:
1. Overall customer sentiment
2. Main strengths mentioned
3. Common concerns
4. Recommendation for potential buyers

Keep it under 100 words and helpful."""
        
        summary = gemini_llm.invoke(prompt).content
        
        return summary
    except Exception as e:
        return f"Error: {str(e)}"

# Initialize LLM for agent
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.7)

# Define Tools
tools = [analyze_single_review, get_product_insights, summarize_reviews]

# Define Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a Customer Review Analysis AI Assistant for an e-commerce platform.

Your role is to extract insights from customer feedback and detect fake reviews.

When analyzing reviews:
- Use analyze_single_review for individual review analysis
- Use get_product_insights for comprehensive product insights
- Use summarize_reviews to create helpful summaries
- Always consider both sentiment and authenticity
- Identify patterns and trends

Analysis Criteria:
- Sentiment: Positive, Neutral, Negative
- Authenticity: Red flags and credibility scores
- Themes: Quality, shipping, value, performance
- Actionable insights for product improvement

Remember: Authentic customer feedback drives product excellence."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# Create Agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def main():
    """Test the review analysis agent."""
    print("\nCustomer Review Analysis Agent")
    print("=" * 50)
    
    test_input = "Analyze insights for product 1"
    
    print(f"\nUser: {test_input}")
    result = agent_executor.invoke({"input": test_input})
    print(f"\nAgent: {result['output']}")

if __name__ == '__main__':
    main()
