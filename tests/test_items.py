from fastapi.testclient import TestClient

# Importamos todo lo necesario desde la estructura de carpetas profesionales
from app.main import app
from app.database import FAKE_DB
from app.items.dependencies import get_admin_token

client = TestClient(app)

def test_read_items_empty():
    """1. GET inicial: la base de datos está vacía"""
    response = client.get("/items/")
    assert response.status_code == 200
    assert response.json() == []

def test_create_item_validation_error():
    """2. POST inválido: error 422 (Validación de schemas.py)"""
    payload = {"name": "ab", "price": -10}
    response = client.post("/items/?token=super-secreto", json=payload)
    assert response.status_code == 422

def test_create_item_success():
    """3. POST correcto usando Override y limpieza manual explícita"""  
    
    # Ejecutar la acción
    payload = {"name": "Teclado Mecánico", "price": 85.50, "sku": "zorra"}
    response = client.post("/items/?token=super-secreto", json=payload)
    
    # Validar resultados
    assert response.status_code == 201
    assert response.json()["name"] == "Teclado Mecánico"
    assert len(FAKE_DB) == 1  # Accedemos directo a database.py
    
     
    FAKE_DB.clear()

def test_get_items_not_found():
    """Ejemplo1: buscar un id que no existe debe retornar 404"""
    #act:buscamos el ID 999 (LA FAKE_DB esta vacia al iniciar test)
    response = client.get("/items/999")
    # assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Item no encontrado"

#def test_create_item_invalid_sku_length():
    """ejemplo 2: un SKU que no tiene 5 caracteres debe fallar con 422"""

    #Act: Mandamos un SKU "ABC" (solo 3 caracteres)
    payload = {
        "name": "Mouse Optico",
        "price": 25.0,
        "sku": "ABC"
    }
    response = client.post(
        "/items/?token=super-secreto",
        json=payload
    )
    #assrt
    assert response.status_code == 422
    assert len(FAKE_DB) == 0 #GARANTIZAMOS QUE NO SE GUARDO EN LA LISTA
    