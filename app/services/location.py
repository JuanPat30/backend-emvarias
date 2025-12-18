import googlemaps
from app.config import Config
from app.core.interfaces import IGeoService

class LocationEnrichmentService(IGeoService):
    """
    Servicio 1: Contextualización de Ubicación
    Implementación real usando Google Geocoding API.
    Ref: HU-01, HU-1 [cite: 137, 138]
    """
    def __init__(self):
        # Inyección del cliente de Google Maps
        self.gmaps = googlemaps.Client(key=Config.GOOGLE_API_KEY)

    def process(self, data: dict) -> dict:
        lat = data.get('latitude')
        lng = data.get('longitude')
        
        if lat is None or lng is None:
            raise ValueError("Latitud y Longitud son requeridas")

        # Llamada real a la API (Geocoding)
        # result_type limita a direcciones precisas o puntos de interés
        try:
            results = self.gmaps.reverse_geocode((lat, lng), result_type=['street_address', 'point_of_interest'])
        except Exception as e:
            raise Exception(f"Error conectando con Google Maps: {str(e)}")

        if not results:
            return {"status": "error", "message": "No se encontró dirección para estas coordenadas"}

        top_result = results[0]
        
        # Lógica de Contexto (HU-01): Identificar tipo de lugar
        address_components = top_result.get('address_components', [])
        types = top_result.get('types', [])
        
        # Lógica para detectar si es un posible punto industrial/comercial (HU-1)
        # Si contiene 'establishment' o 'point_of_interest', es probable que sea un punto de recolección fijo
        is_industrial = 'point_of_interest' in types or 'establishment' in types

        return {
            "status": "success",
            "service": "Enrichment",
            "data": {
                "formatted_address": top_result.get('formatted_address'),
                "place_id": top_result.get('place_id'),
                "location_type": top_result.get('geometry', {}).get('location_type'),
                "is_industrial_candidate": is_industrial,
                "types": types
            }
        }
