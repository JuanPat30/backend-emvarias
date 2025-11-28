import googlemaps
from datetime import datetime
from app.config import Config
from app.core.interfaces import IGeoService

class RouteAuditService(IGeoService):
    """
    Servicio 3: Auditoría y Cálculo Predictivo
    Implementación real usando Google Directions/Routes API.
    Ref: HU-04, HU-3.1 [cite: 145, 146]
    """
    def __init__(self):
        self.gmaps = googlemaps.Client(key=Config.GOOGLE_API_KEY)

    def process(self, data: dict) -> dict:
        origin = data.get('origin') # String o dict {lat, lng}
        destination = data.get('destination')
        waypoints = data.get('waypoints', []) # Lista de paradas intermedias
        departure_time = data.get('departure_time', 'now') # Para cálculo predictivo de tráfico

        if departure_time == 'now':
            departure_time = datetime.now()

        try:
            # Llamada a Directions API (Compute Routes logic)
            # optimize_waypoints=True es clave para la HU-3.1 (Optimización básica) [cite: 68]
            directions_result = self.gmaps.directions(
                origin=origin,
                destination=destination,
                waypoints=waypoints,
                optimize_waypoints=True, 
                mode="driving",
                departure_time=departure_time, # Habilita tráfico predictivo
                traffic_model="best_guess"
            )
        except Exception as e:
            raise Exception(f"Error en cálculo de rutas: {str(e)}")

        if not directions_result:
            return {"status": "error", "message": "No se pudo calcular la ruta."}

        route = directions_result[0]
        legs = route.get('legs', [])
        
        # Calcular métricas totales agregando los "legs" (tramos)
        total_distance_meters = sum([leg['distance']['value'] for leg in legs])
        total_duration_seconds = sum([leg['duration']['value'] for leg in legs])
        
        # Duration in traffic (Tiempo Real) vs Duration (Tiempo Teórico/Sin tráfico) [cite: 65]
        total_duration_traffic_seconds = sum([leg.get('duration_in_traffic', leg['duration'])['value'] for leg in legs])

        # Calcular score de eficiencia (Comparación teórico vs real)
        efficiency_score = 0
        if total_duration_traffic_seconds > 0:
            efficiency_score = total_duration_seconds / total_duration_traffic_seconds

        return {
            "status": "success",
            "service": "Audit",
            "data": {
                "summary": route.get('summary'),
                "optimized_order": route.get('waypoint_order'), # El orden sugerido por Google
                "metrics": {
                    "total_distance_km": total_distance_meters / 1000,
                    "estimated_time_min": total_duration_traffic_seconds / 60,
                    "theoretical_time_min": total_duration_seconds / 60,
                    "traffic_delay_min": (total_duration_traffic_seconds - total_duration_seconds) / 60,
                    "efficiency_index": round(efficiency_score, 2) # KPI
                },
                "polyline": route.get('overview_polyline').get('points') # Para pintar en mapa
            }
        }