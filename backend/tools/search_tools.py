"""
Search Tools - Web Search for Activities and Restaurants

Uses Tavily API (or SerpAPI as fallback) for intelligent web search.
Free tiers available for both.

Tavily: https://tavily.com (1000 searches/month free)
SerpAPI: https://serpapi.com (100 searches/month free)
"""

import os
import requests
from typing import Optional


def get_tavily_key() -> Optional[str]:
    """Get Tavily API key from environment."""
    return os.getenv("TAVILY_API_KEY")


def get_serpapi_key() -> Optional[str]:
    """Get SerpAPI key from environment."""
    return os.getenv("SERPAPI_API_KEY")


def search_activities(
    destination: str,
    category: str = "attractions",
    limit: int = 5,
) -> str:
    """
    Search for activities and things to do at a destination.
    
    Args:
        destination: City or location
        category: Type of activity
        limit: Max results
        
    Returns:
        Formatted list of activities
    """
    tavily_key = get_tavily_key()
    
    if tavily_key:
        return _tavily_search(
            query=f"best {category} things to do in {destination}",
            limit=limit,
            search_type="activities"
        )
    
    serpapi_key = get_serpapi_key()
    if serpapi_key:
        return _serpapi_search(
            query=f"best {category} things to do in {destination}",
            limit=limit
        )
    
    return _mock_activities(destination, category)


def search_restaurants(
    destination: str,
    cuisine: str = None,
    price_range: str = "moderate",
    limit: int = 5,
) -> str:
    """
    Search for restaurants at a destination.
    
    Args:
        destination: City or location
        cuisine: Type of cuisine (optional)
        price_range: Budget level
        limit: Max results
        
    Returns:
        Formatted list of restaurants
    """
    cuisine_str = f"{cuisine} " if cuisine else ""
    query = f"best {cuisine_str}restaurants in {destination} {price_range} price"
    
    tavily_key = get_tavily_key()
    
    if tavily_key:
        return _tavily_search(
            query=query,
            limit=limit,
            search_type="restaurants"
        )
    
    serpapi_key = get_serpapi_key()
    if serpapi_key:
        return _serpapi_search(query=query, limit=limit)
    
    return _mock_restaurants(destination, cuisine, price_range)


def _tavily_search(query: str, limit: int, search_type: str = "general") -> str:
    """Execute search using Tavily API."""
    api_key = get_tavily_key()
    
    try:
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": limit,
        }
        
        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        results = []
        icon = "🎭" if search_type == "activities" else "🍽️"
        
        for i, result in enumerate(data.get('results', [])[:limit], 1):
            title = result.get('title', 'Unknown')
            content = result.get('content', '')[:200]
            url = result.get('url', '')
            
            results.append(f"""
**{i}. {title}** {icon}
   {content}...
   🔗 {url}
""")
        
        if not results:
            return f"No results found for: {query}"
        
        header = f"**{icon} Results for '{query}':**\n"
        return header + "\n".join(results)
        
    except requests.exceptions.RequestException as e:
        return f"Search error: {str(e)}"


def _serpapi_search(query: str, limit: int) -> str:
    """Execute search using SerpAPI."""
    api_key = get_serpapi_key()
    
    try:
        url = "https://serpapi.com/search"
        params = {
            "api_key": api_key,
            "q": query,
            "num": limit,
            "engine": "google",
        }
        
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        results = []
        organic_results = data.get('organic_results', [])
        
        for i, result in enumerate(organic_results[:limit], 1):
            title = result.get('title', 'Unknown')
            snippet = result.get('snippet', '')[:200]
            link = result.get('link', '')
            
            results.append(f"""
**{i}. {title}**
   {snippet}...
   🔗 {link}
""")
        
        if not results:
            return f"No results found for: {query}"
        
        return f"**🔍 Search Results:**\n" + "\n".join(results)
        
    except requests.exceptions.RequestException as e:
        return f"Search error: {str(e)}"


# ===========================================
# Mock Functions (for testing without API keys)
# ===========================================

def _mock_activities(destination: str, category: str) -> str:
    """Mock activities for testing."""
    mock_activities = {
        "paris": [
            ("Eiffel Tower", "Iconic iron tower with stunning views of Paris", "⭐ 4.8"),
            ("Louvre Museum", "World's largest art museum housing the Mona Lisa", "⭐ 4.7"),
            ("Notre-Dame Cathedral", "Gothic masterpiece on Île de la Cité", "⭐ 4.6"),
            ("Montmartre", "Artistic neighborhood with Sacré-Cœur Basilica", "⭐ 4.5"),
            ("Seine River Cruise", "Romantic boat tour past Paris landmarks", "⭐ 4.7"),
        ],
        "tokyo": [
            ("Senso-ji Temple", "Tokyo's oldest temple in historic Asakusa", "⭐ 4.7"),
            ("Shibuya Crossing", "World's busiest pedestrian intersection", "⭐ 4.5"),
            ("teamLab Borderless", "Immersive digital art museum", "⭐ 4.8"),
            ("Meiji Shrine", "Serene Shinto shrine in forested park", "⭐ 4.6"),
            ("Tsukiji Outer Market", "Fresh seafood and street food haven", "⭐ 4.6"),
        ],
        "default": [
            ("City Walking Tour", "Explore the highlights with a local guide", "⭐ 4.5"),
            ("Local Food Tour", "Taste authentic cuisine and street food", "⭐ 4.7"),
            ("Historical District", "Discover the city's rich heritage", "⭐ 4.4"),
            ("Main Museum", "Explore art, history, and culture", "⭐ 4.6"),
            ("Scenic Viewpoint", "Panoramic views of the city", "⭐ 4.5"),
        ],
    }
    
    activities = mock_activities.get(destination.lower(), mock_activities["default"])
    
    results = [f"**[Mock] 🎭 Top {category} in {destination}:**\n"]
    
    for i, (name, desc, rating) in enumerate(activities, 1):
        results.append(f"""
**{i}. {name}** {rating}
   {desc}
""")
    
    results.append("\n💡 *This is mock data. Add TAVILY_API_KEY or SERPAPI_API_KEY to .env for real results.*")
    
    return "\n".join(results)


def _mock_restaurants(destination: str, cuisine: str, price_range: str) -> str:
    """Mock restaurants for testing."""
    cuisine_str = f"{cuisine} " if cuisine else ""
    
    return f"""
**[Mock] 🍽️ Best {cuisine_str}Restaurants in {destination} ({price_range}):**

**1. Le Petit Bistro** ⭐ 4.8
   Classic local cuisine in a cozy atmosphere
   💰 {price_range.title()} | 📍 City Center

**2. The Golden Fork** ⭐ 4.6
   Modern fusion with seasonal ingredients
   💰 {price_range.title()} | 📍 Old Town

**3. Mama's Kitchen** ⭐ 4.7
   Traditional recipes passed down generations
   💰 {price_range.title()} | 📍 Market District

**4. Sunset Terrace** ⭐ 4.5
   Rooftop dining with stunning views
   💰 {price_range.title()} | 📍 Downtown

**5. The Local** ⭐ 4.4
   Farm-to-table favorites loved by locals
   💰 {price_range.title()} | 📍 Arts District

💡 *This is mock data. Add TAVILY_API_KEY or SERPAPI_API_KEY to .env for real results.*
"""
