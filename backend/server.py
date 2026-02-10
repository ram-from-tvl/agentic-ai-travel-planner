"""
Main entry point to run the FastAPI server.
"""

import uvicorn
from api.config import settings


if __name__ == "__main__":
    print(f"""
╔══════════════════════════════════════════════════════════════════╗
║                   AI Travel Agent Backend                        ║
╠══════════════════════════════════════════════════════════════════╣
║  API Documentation:                                              ║
║    • Swagger UI:  http://{settings.HOST}:{settings.PORT}/docs            ║
║    • ReDoc:       http://{settings.HOST}:{settings.PORT}/redoc           ║
║                                                                  ║
║  API Endpoints:                                                  ║
║    • Chat:        POST /api/chat                                 ║
║    • Flights:     POST /api/flights/search                       ║
║    • Hotels:      POST /api/hotels/search                        ║
║    • Weather:     POST /api/weather                              ║
║    • Activities:  POST /api/activities/search                    ║
║    • Trip Plan:   POST /api/trip/plan                            ║
║    • WebSocket:   WS   /ws/chat                                  ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        "api.app:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )
