import heapq
import math
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field
from app.models import Attraction

@dataclass(order=True)
class ItineraryNode:
    priority: float
    current_attraction_id: int = field(compare=False)
    visited_attractions: List[int] = field(compare=False)
    current_day: int = field(compare=False)
    day_start_time: float = field(compare=False)
    total_cost: float = field(compare=False)
    total_distance: float = field(compare=False)
    current_day_attractions: List[int] = field(compare=False)
    
class HeuristicPlanner:
    def __init__(self):
        self.earth_radius_km = 6371.0
        self.average_speed_kmh = 30.0
        self.start_hour = 9.0
        self.end_hour = 19.0
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlon = lon2_rad - lon1_rad
        dlat = lat2_rad - lat1_rad
        
        a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return self.earth_radius_km * c
    
    def calculate_travel_time(self, distance: float) -> float:
        return distance / self.average_speed_kmh
    
    def calculate_heuristic(self, 
                            current_attraction: Attraction,
                            remaining_attractions: List[Attraction],
                            remaining_days: int,
                            remaining_budget: float) -> float:
        if not remaining_attractions:
            return 0.0
        
        heuristic = 0.0
        
        remaining_total_popularity = sum(attr.popularity for attr in remaining_attractions)
        heuristic -= remaining_total_popularity * 0.5
        
        remaining_total_rating = sum(attr.rating for attr in remaining_attractions)
        heuristic -= remaining_total_rating * 0.3
        
        total_distance = 0.0
        current = current_attraction
        for attr in remaining_attractions:
            dist = self.calculate_distance(
                current.latitude, current.longitude,
                attr.latitude, attr.longitude
            )
            total_distance += dist
            current = attr
        
        heuristic += total_distance * 0.1
        
        total_cost = sum(attr.ticket_price for attr in remaining_attractions)
        if total_cost > remaining_budget:
            heuristic += (total_cost - remaining_budget) * 100
        
        return heuristic
    
    def can_add_to_day(self, 
                       attraction: Attraction,
                       current_time: float,
                       day_start_time: float) -> Tuple[bool, float]:
        visit_duration = attraction.recommended_duration or 2.0
        
        estimated_end = current_time + visit_duration
        
        if estimated_end <= self.end_hour:
            return True, estimated_end
        
        return False, current_time
    
    def plan_itinerary(self,
                       attractions: List[Attraction],
                       num_days: int,
                       budget: float,
                       start_attraction_id: Optional[int] = None) -> Dict:
        if not attractions:
            return {
                'success': False,
                'message': 'No attractions available for planning',
                'itinerary': []
            }
        
        attractions_dict = {attr.id: attr for attr in attractions}
        
        sorted_attractions = sorted(
            attractions, 
            key=lambda x: (x.popularity * 0.5 + x.rating * 0.3),
            reverse=True
        )
        
        start_attraction = None
        if start_attraction_id and start_attraction_id in attractions_dict:
            start_attraction = attractions_dict[start_attraction_id]
        else:
            start_attraction = sorted_attractions[0]
        
        return self._greedy_plan_with_clustering(
            attractions, num_days, budget, start_attraction
        )
    
    def _greedy_plan_with_clustering(self,
                                      attractions: List[Attraction],
                                      num_days: int,
                                      budget: float,
                                      start_attraction: Attraction) -> Dict:
        clusters = self._cluster_attractions(attractions, num_days)
        
        itinerary = []
        total_cost = 0.0
        total_distance = 0.0
        
        for day_num, cluster in enumerate(clusters, 1):
            if not cluster:
                continue
            
            day_plan = self._optimize_day_route(cluster, start_attraction if day_num == 1 else None)
            
            day_cost = sum(attractions_dict['ticket_price'] for attractions_dict in day_plan['attractions'])
            day_distance = day_plan['total_distance']
            
            if total_cost + day_cost > budget and day_num > 1:
                break
            
            total_cost += day_cost
            total_distance += day_distance
            
            itinerary.append({
                'day_number': day_num,
                'attractions': day_plan['attractions'],
                'total_cost': day_cost,
                'total_distance': day_distance,
                'route_details': day_plan['route_details']
            })
        
        return {
            'success': True,
            'message': 'Itinerary planned successfully',
            'itinerary': itinerary,
            'total_days': len(itinerary),
            'total_cost': total_cost,
            'total_distance': total_distance
        }
    
    def _cluster_attractions(self, attractions: List[Attraction], num_clusters: int) -> List[List[Attraction]]:
        if num_clusters <= 0:
            return [attractions]
        
        if len(attractions) <= num_clusters:
            clusters = []
            for attr in attractions:
                clusters.append([attr])
            while len(clusters) < num_clusters:
                clusters.append([])
            return clusters
        
        sorted_by_popularity = sorted(attractions, key=lambda x: x.popularity, reverse=True)
        centers = sorted_by_popularity[:num_clusters]
        
        clusters = [[] for _ in range(num_clusters)]
        for attr in attractions:
            min_dist = float('inf')
            best_cluster = 0
            
            for i, center in enumerate(centers):
                dist = self.calculate_distance(
                    attr.latitude, attr.longitude,
                    center.latitude, center.longitude
                )
                if dist < min_dist:
                    min_dist = dist
                    best_cluster = i
            
            clusters[best_cluster].append(attr)
        
        for i in range(num_clusters):
            if not clusters[i] and i < len(sorted_by_popularity):
                clusters[i] = [sorted_by_popularity[i]]
        
        return clusters
    
    def _optimize_day_route(self, 
                            attractions: List[Attraction],
                            start_attraction: Optional[Attraction] = None) -> Dict:
        if not attractions:
            return {'attractions': [], 'total_distance': 0.0, 'route_details': []}
        
        attractions_list = attractions.copy()
        
        if start_attraction and start_attraction in attractions_list:
            attractions_list.remove(start_attraction)
            attractions_list.insert(0, start_attraction)
        
        optimized_route = []
        current_location = attractions_list[0]
        optimized_route.append(current_location)
        remaining = attractions_list[1:]
        
        total_distance = 0.0
        route_details = []
        
        while remaining:
            min_distance = float('inf')
            next_attraction = None
            
            for attr in remaining:
                dist = self.calculate_distance(
                    current_location.latitude, current_location.longitude,
                    attr.latitude, attr.longitude
                )
                if dist < min_distance:
                    min_distance = dist
                    next_attraction = attr
            
            travel_time = self.calculate_travel_time(min_distance)
            route_details.append({
                'from': current_location.name,
                'to': next_attraction.name,
                'distance': min_distance,
                'travel_time_hours': travel_time
            })
            
            total_distance += min_distance
            optimized_route.append(next_attraction)
            remaining.remove(next_attraction)
            current_location = next_attraction
        
        return {
            'attractions': [attr.to_dict() for attr in optimized_route],
            'total_distance': total_distance,
            'route_details': route_details
        }
    
    def plan_with_constraints(self,
                              attractions: List[Attraction],
                              num_days: int,
                              budget: float,
                              preferred_categories: List[str] = None,
                              min_rating: float = 0.0) -> Dict:
        filtered_attractions = [
            attr for attr in attractions
            if attr.rating >= min_rating
        ]
        
        if preferred_categories:
            preferred = [
                attr for attr in filtered_attractions
                if attr.category in preferred_categories
            ]
            other = [
                attr for attr in filtered_attractions
                if attr.category not in preferred_categories
            ]
            filtered_attractions = preferred + other
        
        if not filtered_attractions:
            return {
                'success': False,
                'message': 'No attractions meet your constraints',
                'itinerary': []
            }
        
        return self.plan_itinerary(filtered_attractions, num_days, budget)
    
    def generate_summary(self, itinerary_data: Dict) -> Dict:
        if not itinerary_data.get('success'):
            return itinerary_data
        
        itinerary = itinerary_data.get('itinerary', [])
        
        all_attractions = []
        for day in itinerary:
            all_attractions.extend(day.get('attractions', []))
        
        categories = {}
        for attr in all_attractions:
            cat = attr.get('category', 'Other')
            categories[cat] = categories.get(cat, 0) + 1
        
        return {
            **itinerary_data,
            'summary': {
                'total_attractions': len(all_attractions),
                'categories': categories,
                'avg_cost_per_day': itinerary_data.get('total_cost', 0) / len(itinerary) if itinerary else 0,
                'avg_distance_per_day': itinerary_data.get('total_distance', 0) / len(itinerary) if itinerary else 0
            }
        }
