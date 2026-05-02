import requests
import json

def test_generate_endpoint():
    url = "http://localhost:8080/api/generate-test"
    
    payload = {
        "lenguaje": "python",
        "codigo": """
def calcular_descuento(precio, porcentaje):
    if porcentaje < 0 or porcentaje > 100:
        raise ValueError("El porcentaje debe estar entre 0 y 100")
    return precio * (porcentaje / 100)
"""
    }
    
    print("Enviando petición al proxy...")
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        print("\n--- Respuesta del Servidor ---")
        print(f"Status: {result['status']}")
        print(f"Modelo: {result['model']}")
        print("\n--- Código de Test Generado ---")
        print(result['test_code'])
        
    except requests.exceptions.ConnectionError:
        print("Error: No se pudo conectar con el servidor FastAPI. ¿Está ejecutándose main.py?")
    except Exception as e:
        print(f"Error inesperado: {e}")

if __name__ == "__main__":
    test_generate_endpoint()
