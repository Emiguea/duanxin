import requests
from flask import current_app
from typing import Dict, List, Optional, Tuple
import math

class MapService:
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.base_url = 'https://restapi.amap.com/v3'
    
    def _get_api_key(self) -> str:
        if self.api_key:
            return self.api_key
        try:
            return current_app.config.get('AMAP_API_KEY', '')
        except RuntimeError:
            return ''
    
    def geocode(self, address: str, city: str = None) -> Optional[Dict]:
        url = f'{self.base_url}/geocode/geo'
        params = {
            'key': self._get_api_key(),
            'address': address,
            'output': 'json'
        }
        if city:
            params['city'] = city
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('geocodes'):
                geocode = data['geocodes'][0]
                location = geocode.get('location', '').split(',')
                return {
                    'longitude': float(location[0]) if location else None,
                    'latitude': float(location[1]) if len(location) > 1 else None,
                    'formatted_address': geocode.get('formatted_address'),
                    'province': geocode.get('province'),
                    'city': geocode.get('city'),
                    'district': geocode.get('district')
                }
        except Exception as e:
            print(f'Geocoding error: {e}')
        
        return None
    
    def reverse_geocode(self, latitude: float, longitude: float) -> Optional[Dict]:
        url = f'{self.base_url}/geocode/regeo'
        params = {
            'key': self._get_api_key(),
            'location': f'{longitude},{latitude}',
            'output': 'json',
            'extensions': 'base'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('regeocode'):
                regeocode = data['regeocode']
                address_component = regeocode.get('addressComponent', {})
                return {
                    'formatted_address': regeocode.get('formatted_address'),
                    'province': address_component.get('province'),
                    'city': address_component.get('city'),
                    'district': address_component.get('district'),
                    'street': address_component.get('street'),
                    'street_number': address_component.get('streetNumber')
                }
        except Exception as e:
            print(f'Reverse geocoding error: {e}')
        
        return None
    
    def search_places(self, keyword: str, city: str = None, 
                      location: Tuple[float, float] = None,
                      radius: int = 5000) -> List[Dict]:
        url = f'{self.base_url}/place/text'
        params = {
            'key': self._get_api_key(),
            'keywords': keyword,
            'output': 'json',
            'offset': 20,
            'page': 1
        }
        if city:
            params['city'] = city
            params['citylimit'] = 'true'
        if location:
            params['location'] = f'{location[1]},{location[0]}'
            params['radius'] = radius
        
        results = []
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('pois'):
                for poi in data['pois']:
                    location = poi.get('location', '').split(',')
                    results.append({
                        'id': poi.get('id'),
                        'name': poi.get('name'),
                        'type': poi.get('type'),
                        'address': poi.get('address'),
                        'longitude': float(location[0]) if location else None,
                        'latitude': float(location[1]) if len(location) > 1 else None,
                        'tel': poi.get('tel'),
                        'rating': poi.get('rating'),
                        'cost': poi.get('cost')
                    })
        except Exception as e:
            print(f'Place search error: {e}')
        
        return results
    
    def get_direction(self, origin: Tuple[float, float], 
                      destination: Tuple[float, float],
                      strategy: int = 0) -> Optional[Dict]:
        url = f'{self.base_url}/direction/driving'
        params = {
            'key': self._get_api_key(),
            'origin': f'{origin[1]},{origin[0]}',
            'destination': f'{destination[1]},{destination[0]}',
            'strategy': strategy,
            'output': 'json'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('route'):
                route = data['route']
                paths = route.get('paths', [])
                
                if paths:
                    path = paths[0]
                    steps = []
                    for step in path.get('steps', []):
                        steps.append({
                            'instruction': step.get('instruction'),
                            'road': step.get('road'),
                            'distance': step.get('distance'),
                            'duration': step.get('duration')
                        })
                    
                    return {
                        'distance': float(path.get('distance', 0)) / 1000,
                        'duration': float(path.get('duration', 0)) / 60,
                        'tolls': float(path.get('tolls', 0)),
                        'steps': steps,
                        'strategy': strategy
                    }
        except Exception as e:
            print(f'Direction error: {e}')
        
        return None
    
    def get_public_transport(self, origin: Tuple[float, float],
                             destination: Tuple[float, float],
                             city: str) -> List[Dict]:
        url = f'{self.base_url}/direction/transit/integrated'
        params = {
            'key': self._get_api_key(),
            'origin': f'{origin[1]},{origin[0]}',
            'destination': f'{destination[1]},{destination[0]}',
            'city': city,
            'output': 'json'
        }
        
        results = []
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('route'):
                route = data['route']
                transits = route.get('transits', [])
                
                for transit in transits:
                    segments = []
                    for segment in transit.get('segments', []):
                        bus_lines = []
                        for bus_line in segment.get('buslines', []):
                            bus_lines.append({
                                'name': bus_line.get('name'),
                                'type': bus_line.get('type'),
                                'departure_stop': bus_line.get('departure_stop', {}).get('name'),
                                'arrival_stop': bus_line.get('arrival_stop', {}).get('name'),
                                'distance': bus_line.get('distance')
                            })
                        segments.append({
                            'walking_distance': segment.get('walking', {}).get('distance'),
                            'bus_lines': bus_lines
                        })
                    
                    results.append({
                        'distance': float(transit.get('distance', 0)) / 1000,
                        'duration': float(transit.get('duration', 0)) / 60,
                        'cost': transit.get('cost'),
                        'segments': segments
                    })
        except Exception as e:
            print(f'Public transport error: {e}')
        
        return results
    
    def get_static_map_url(self, center: Tuple[float, float],
                           zoom: int = 12,
                           size: Tuple[int, int] = (800, 600),
                           markers: List[Tuple[float, float]] = None,
                           labels: List[str] = None) -> str:
        base_url = 'https://restapi.amap.com/v3/staticmap'
        params = {
            'key': self._get_api_key(),
            'location': f'{center[1]},{center[0]}',
            'zoom': zoom,
            'size': f'{size[0]}*{size[1]}',
            'scale': 2
        }
        
        if markers and len(markers) > 0:
            markers_str = []
            for i, (lat, lon) in enumerate(markers):
                label = labels[i] if labels and i < len(labels) else str(i + 1)
                markers_str.append(f'{lon},{lat},{label}')
            params['markers'] = '|'.join(markers_str)
        
        query_string = '&'.join([f'{k}={v}' for k, v in params.items()])
        return f'{base_url}?{query_string}'
    
    def calculate_distance(self, lat1: float, lon1: float, 
                           lat2: float, lon2: float) -> float:
        R = 6371.0
        
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlon = lon2_rad - lon1_rad
        dlat = lat2_rad - lat1_rad
        
        a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    def get_nearest_attractions(self, current_location: Tuple[float, float],
                                 attractions: List,
                                 limit: int = 5) -> List[Dict]:
        results = []
        for attr in attractions:
            if hasattr(attr, 'latitude') and hasattr(attr, 'longitude'):
                lat = attr.latitude
                lon = attr.longitude
            elif isinstance(attr, dict):
                lat = attr.get('latitude')
                lon = attr.get('longitude')
            else:
                continue
            
            if lat and lon:
                distance = self.calculate_distance(
                    current_location[0], current_location[1],
                    lat, lon
                )
                results.append({
                    'attraction': attr.to_dict() if hasattr(attr, 'to_dict') else attr,
                    'distance_km': distance
                })
        
        results.sort(key=lambda x: x['distance_km'])
        return results[:limit]

map_service = MapService()
