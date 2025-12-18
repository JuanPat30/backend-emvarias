import pytest
from app.services.audit import RouteAuditService

@pytest.fixture
def mock_google_client(mocker):
    mock_cls = mocker.patch('app.services.audit.googlemaps.Client')
    return mock_cls.return_value

def test_audit_route_success(mock_google_client):
    """
    HU-04: Validar auditoría y cálculo de eficiencia.
    """
    # Mock respuesta de Directions API
    mock_google_client.directions.return_value = [{
        'summary': 'Ruta Principal',
        'waypoint_order': [0, 1],
        'overview_polyline': {'points': 'encoded_polyline_string'},
        'legs': [
            {
                'distance': {'value': 5000}, # 5km
                'duration': {'value': 300}, # 5 min (Teórico)
                'duration_in_traffic': {'value': 600} # 10 min (Real/Tráfico)
            },
            {
                'distance': {'value': 5000},
                'duration': {'value': 300},
                'duration_in_traffic': {'value': 600}
            }
        ]
    }]
    
    service = RouteAuditService()
    input_data = {
        'origin': 'Punto A', 
        'destination': 'Punto B',
        'waypoints': ['Punto C']
    }
    
    result = service.process(input_data)
    
    assert result['status'] == 'success'
    assert result['service'] == 'Audit'
    
    metrics = result['data']['metrics']
    
    # Total distance: 5000 + 5000 = 10000m = 10km
    assert metrics['total_distance_km'] == 10.0
    
    # Total theoretical time: 300 + 300 = 600s = 10 min
    assert metrics['theoretical_time_min'] == 10.0
    
    # Total real time: 600 + 600 = 1200s = 20 min
    assert metrics['estimated_time_min'] == 20.0
    
    # Efficiency Index = Teórico / Real = 10 / 20 = 0.5
    assert metrics['efficiency_index'] == 0.5
    
    # Validar llamada a API con parámetros de optimización (HU-3.1)
    mock_google_client.directions.assert_called_once()
    kwargs = mock_google_client.directions.call_args[1]
    assert kwargs['optimize_waypoints'] is True
    assert kwargs['mode'] == 'driving'
    assert kwargs['traffic_model'] == 'best_guess'

def test_audit_route_no_result(mock_google_client):
    mock_google_client.directions.return_value = [] # Sin rutas encontradas
    
    service = RouteAuditService()
    result = service.process({'origin': 'A', 'destination': 'B'})
    
    assert result['status'] == 'error'
    assert "No se pudo calcular la ruta" in result['message']
