#!/usr/bin/env python3
"""
Script pour tester l'accès interne CapRover
"""

import asyncio
import httpx

async def test_internal():
    """Test l'accès interne dans CapRover"""
    
    # Test de l'endpoint interne (dans le container)
    internal_url = "http://localhost:8000/sse/"
    
    print("🔍 Test de l'endpoint interne CapRover...")
    print(f"URL testée: {internal_url}")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                internal_url,
                headers={"Accept": "text/event-stream"},
                timeout=10.0
            )
            
            print(f"Status: {response.status_code}")
            print(f"Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                print("✅ L'application fonctionne correctement en interne!")
                return True
            else:
                print(f"❌ Erreur: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_internal()) 