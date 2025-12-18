import pytest
from app.services.path import PathCorrectionService

@pytest.fixture
def mock_google_client(mocker):
    mock_cls = mocker.patch('app.services.path.googlemaps.Client')
    return mock_cls.return_value

def test_clean_path_success(mock_google_client):
    """
    HU-02: Validar corrección de traza usando Snap to Roads.
    HU-03: Validar cálculo de kilometraje.
    """
    # Mock respuesta de Roads API
    # Simulamos 2 puntos ajustados a la vía
    # Lat 6.0 -> 6.01 es aprox 1.1km
    mock_google_client.snap_to_roads.return_value = [
        {'location': {'latitude': 6.0000, 'longitude': -75.0000}, 'originalIndex': 0},
        {'location': {'latitude': 6.0100, 'longitude': -75.0000}, 'originalIndex': 1}
    ]
    
    service = PathCorrectionService()
    input_data = {'points': [
        {'lat': 6.0001, 'lng': -75.0001, 'timestamp': '2023-10-27T10:00:00Z'},
        {'lat': 6.0101, 'lng': -75.0001, 'timestamp': '2023-10-27T10:00:10Z'}
    ]}
    
    result = service.process(input_data)
    
    assert result['status'] == 'success'
    assert result['service'] == 'Path Correction'
    
    # Verificar datos retornados
    snapped_path = result['data']['snapped_path']
    assert len(snapped_path) == 2
    assert snapped_path[0]['lat'] == 6.0000
    
    # Verificar cálculo de distancia (Haversine)
    # 1 grado de latitud es aprox 111km. 0.01 grados es 1.11km.
    dist_km = result['data']['total_distance_km']
    assert 1.0 < dist_km < 1.2

    # Verificar llamada a la API con interpolate=True
    mock_google_client.snap_to_roads.assert_called_once()
    args, kwargs = mock_google_client.snap_to_roads.call_args
    assert kwargs['interpolate'] is True

def test_clean_path_invalid_input(mock_google_client):
    service = PathCorrectionService()
    with pytest.raises(ValueError):
        service.process({'points': "no es una lista"})

def test_clean_path_api_error(mock_google_client):
    mock_google_client.snap_to_roads.side_effect = Exception("API Error")
    service = PathCorrectionService()
    
    with pytest.raises(Exception) as excinfo:
        service.process({'points': [{'lat': 1, 'lng': 1}]})
    assert "Error en Roads API" in str(excinfo.value)
