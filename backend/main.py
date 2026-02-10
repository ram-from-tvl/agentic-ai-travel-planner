"""
AI Travel Agent - Main Entry Point

A multi-agent travel assistant powered by Google Gemini and LangGraph.
Uses real APIs for flights, hotels, weather, and activities.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Verify API keys are set
def check_api_keys():
    """Check if required API keys are configured."""
    required_keys = {
        "GOOGLE_API_KEY": "Google Gemini API (for LLM)",
        "AMADEUS_CLIENT_ID": "Amadeus API (for flights/hotels)",
        "AMADEUS_CLIENT_SECRET": "Amadeus API (for flights/hotels)",
        "OPENWEATHERMAP_API_KEY": "OpenWeatherMap API (for weather)",
    }
    
    optional_keys = {
        "TAVILY_API_KEY": "Tavily API (for web search)",
        "SERPAPI_API_KEY": "SerpAPI (alternative search)",
    }
    
    missing_required = []
    missing_optional = []
    
    print("🔑 Checking API Keys...")
    print("-" * 50)
    
    for key, description in required_keys.items():
        value = os.getenv(key)
        if value and value not in ["your_key_here", ""]:
            print(f"✅ {key}: Configured")
        else:
            print(f"❌ {key}: MISSING - {description}")
            missing_required.append(key)
    
    print()
    for key, description in optional_keys.items():
        value = os.getenv(key)
        if value and value not in ["your_key_here", ""]:
            print(f"✅ {key}: Configured")
        else:
            print(f"⚠️  {key}: Not set (optional) - {description}")
            missing_optional.append(key)
    
    print("-" * 50)
    
    if missing_required:
        print(f"\n❌ Missing {len(missing_required)} required API key(s)!")
        print("Please set them in your .env file.")
        return False
    
    print("\n✅ All required API keys are configured!")
    return True


def run_interactive():
    """Run the travel agent in interactive mode."""
    from graph import build_travel_graph
    
    print("\n" + "=" * 60)
    print("✈️  AI TRAVEL AGENT")
    print("Powered by Google Gemini & LangGraph")
    print("=" * 60)
    print("\nHello! I'm your AI travel assistant. I can help you with:")
    print("  🛫 Flight searches and bookings")
    print("  🏨 Hotel recommendations")
    print("  🎭 Activities and attractions")
    print("  🌤️  Weather forecasts")
    print("  📅 Trip itinerary planning")
    print("\nType 'quit' or 'exit' to end the conversation.")
    print("=" * 60 + "\n")
    
    # Build the graph
    print("🔄 Initializing agents...")
    graph = build_travel_graph()
    print("✅ Ready!\n")
    
    # Conversation state
    state = {"messages": []}
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'bye', 'q']:
                print("\n👋 Thank you for using AI Travel Agent. Have a great trip!")
                break
            
            # Add user message to state
            state["messages"].append({
                "role": "user",
                "content": user_input
            })
            
            # Run the graph
            print("\n🤔 Thinking...\n")
            
            result = graph.invoke(state)
            
            # Get the last assistant message
            if result.get("messages"):
                last_message = result["messages"][-1]
                if hasattr(last_message, 'content'):
                    response = last_message.content
                elif isinstance(last_message, dict):
                    response = last_message.get('content', str(last_message))
                else:
                    response = str(last_message)
                
                print(f"Assistant: {response}\n")
                
                # Update state for next turn
                state = result
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again.\n")


def run_single_query(query: str):
    """Run a single query through the travel agent."""
    from graph import build_travel_graph
    
    print("🔄 Initializing agents...")
    graph = build_travel_graph()
    
    state = {
        "messages": [{"role": "user", "content": query}]
    }
    
    print(f"\n📝 Query: {query}\n")
    print("🤔 Processing...\n")
    
    result = graph.invoke(state)
    
    if result.get("messages"):
        last_message = result["messages"][-1]
        if hasattr(last_message, 'content'):
            response = last_message.content
        elif isinstance(last_message, dict):
            response = last_message.get('content', str(last_message))
        else:
            response = str(last_message)
        
        print(f"Response:\n{response}")


if __name__ == "__main__":
    # Check API keys first
    if not check_api_keys():
        sys.exit(1)
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        # Run single query from command line
        query = " ".join(sys.argv[1:])
        run_single_query(query)
    else:
        # Run interactive mode
        run_interactive()
