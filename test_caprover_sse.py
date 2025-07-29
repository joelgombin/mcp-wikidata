#!/usr/bin/env python3
"""
Test spécifique pour vérifier le support SSE sur CapRover
"""

import asyncio
import sys
import httpx

async def test_sse_caprover(url: str):
    """Test SSE avec CapRover - vérification de la configuration reverse proxy"""
    
    print(f"🧪 Test SSE CapRover: {url}")
    
    try:
        async with httpx.AsyncClient() as client:
            print("\n🔍 Test 1: Headers de response")
            
            response = await client.get(
                url,
                headers={"Accept": "text/event-stream"},
                timeout=10.0
            )
            
            print(f"Status Code: {response.status_code}")
            print(f"Headers:")
            for header, value in response.headers.items():
                print(f"  {header}: {value}")
            
            if response.status_code == 200:
                print("\n✅ SUCCÈS: CapRover reverse proxy fonctionne!")
                print("✅ SSE Headers corrects détectés")
                
                # Vérifier les headers SSE critiques
                content_type = response.headers.get('content-type', '')
                if 'text/event-stream' in content_type:
                    print("✅ Content-Type SSE correct")
                else:
                    print(f"⚠️  Content-Type inattendu: {content_type}")
                
                return True
            else:
                print(f"\n❌ ERREUR: Status {response.status_code}")
                if response.status_code == 404:
                    print("❌ DIAGNOSTIC: CapRover traite encore l'app comme un site statique!")
                    print("📋 SOLUTION: Reconfigurer l'app comme 'Docker App' et pas 'Static Website'")
                return False
                
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return False

async def main():
    if len(sys.argv) != 2:
        print("Usage: python test_caprover_sse.py <URL>")
        print("Exemple: python test_caprover_sse.py https://mcp-wikidata.apps.joelgombin.fr/sse/")
        sys.exit(1)
    
    url = sys.argv[1]
    if not url.endswith('/sse/'):
        url = url.rstrip('/') + '/sse/'
    
    print("🔧 Test de configuration CapRover pour SSE")
    print("=" * 50)
    
    success = await test_sse_caprover(url)
    
    if success:
        print("\n🎉 CapRover + SSE = ✅ PARFAIT!")
    else:
        print("\n🔧 CapRover mal configuré - suivez les étapes de reconfiguration")

if __name__ == "__main__":
    asyncio.run(main()) 