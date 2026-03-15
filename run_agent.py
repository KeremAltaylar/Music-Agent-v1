import uvicorn
import os

if __name__ == "__main__":
    print("Starting Music Agent...")
    print("Open http://localhost:8000 in your browser.")
    # Run the server
    uvicorn.run("src.api.server:app", host="0.0.0.0", port=8000, reload=True)
