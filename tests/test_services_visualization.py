import pytest
from app.services.visualization import VisualizationLayerService

def test_visualization_geojson_structure():
    """
    HU-06: Validar lógica de colores semánticos.
    HU-07: Validar estructura GeoJSON.
    """
    service = VisualizationLayerService()
    input_data = {
        'points': [
            {'lat': 6.0, 'lng': -75.0, 'status': 'ok', 'vehicle_id': 'V1'},
            {'lat': 6.1, 'lng': -75.1, 'status': 'delay', 'vehicle_id': 'V2'},
            {'lat': 6.2, 'lng': -75.2, 'status': 'no_signal', 'vehicle_id': 'V3'}
        ],
        'include_geofences': True
    }
    
    result = service.process(input_data)
    
    assert result['status'] == 'success'
    assert result['service'] == 'Visualization'
    
    geojson = result['data']
    assert geojson['type'] == 'FeatureCollection'
    
    # Verificar Features
    features = geojson['features']
    assert len(features) == 3
    
    # Verificar Feature 1 (OK -> Verde)
    f1 = features[0]
    assert f1['geometry']['type'] == 'Point'
    assert f1['geometry']['coordinates'] == [-75.0, 6.0] # GeoJSON es [Lng, Lat]
    assert f1['properties']['status'] == 'ok'
    assert f1['properties']['marker-color'] == '#00FF00'
    
    # Verificar Feature 2 (Delay -> Rojo)
    f2 = features[1]
    assert f2['properties']['status'] == 'delay'
    assert f2['properties']['marker-color'] == '#FF0000'

    # Verificar Feature 3 (No Signal -> Gris)
    f3 = features[2]
    assert f3['properties']['status'] == 'no_signal'
    assert f3['properties']['marker-color'] == '#808080'
    
    # Verificar Geofences (HU-4.1)
    custom_layers = geojson['custom_layers']
    assert len(custom_layers) == 1
    assert custom_layers[0]['geometry']['type'] == 'Polygon'
    assert custom_layers[0]['properties']['type'] == 'alert_zone'

def test_visualization_empty_input():
    service = VisualizationLayerService()
    result = service.process({})
    
    assert result['status'] == 'success'
    assert len(result['data']['features']) == 0
    assert len(result['data']['custom_layers']) == 0
