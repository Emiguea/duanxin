import heapq
import math
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field
from enum import Enum
from app.models import Attraction

class PlanningStrategy(Enum):
    BALANCED = "balanced"
    DISTANCE_FIRST = "distance_first"
    POPULARITY_FIRST = "popularity_first"
    RATING_FIRST = "rating_first"
    BUDGET_FRIENDLY = "budget_friendly"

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
        
        self.strategies = {
            PlanningStrategy.BALANCED: {
                'name': '均衡方案',
                'description': '综合考虑距离、人气、评分和预算',
                'weights': {'popularity': 0.35, 'rating': 0.25, 'distance': 0.25, 'cost': 0.15}
            },
            PlanningStrategy.DISTANCE_FIRST: {
                'name': '距离优先',
                'description': '最小化总行程距离，减少奔波',
                'weights': {'popularity': 0.15, 'rating': 0.15, 'distance': 0.55, 'cost': 0.15}
            },
            PlanningStrategy.POPULARITY_FIRST: {
                'name': '人气优先',
                'description': '优先选择最热门的景点',
                'weights': {'popularity': 0.6, 'rating': 0.15, 'distance': 0.1, 'cost': 0.15}
            },
            PlanningStrategy.RATING_FIRST: {
                'name': '评分优先',
                'description': '优先选择评分最高的景点',
                'weights': {'popularity': 0.15, 'rating': 0.6, 'distance': 0.1, 'cost': 0.15}
            },
            PlanningStrategy.BUDGET_FRIENDLY: {
                'name': '预算友好',
                'description': '优先选择免费或低价景点',
                'weights': {'popularity': 0.2, 'rating': 0.2, 'distance': 0.1, 'cost': 0.5}
            }
        }
    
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
                            remaining_budget: float,
                            strategy: PlanningStrategy = PlanningStrategy.BALANCED) -> float:
        if not remaining_attractions:
            return 0.0
        
        weights = self.strategies[strategy]['weights']
        heuristic = 0.0
        
        remaining_total_popularity = sum(attr.popularity for attr in remaining_attractions)
        heuristic -= remaining_total_popularity * weights['popularity'] * 0.01
        
        remaining_total_rating = sum(attr.rating for attr in remaining_attractions)
        heuristic -= remaining_total_rating * weights['rating']
        
        total_distance = 0.0
        current = current_attraction
        for attr in remaining_attractions:
            dist = self.calculate_distance(
                current.latitude, current.longitude,
                attr.latitude, attr.longitude
            )
            total_distance += dist
            current = attr
        
        heuristic += total_distance * weights['distance']
        
        total_cost = sum(attr.ticket_price for attr in remaining_attractions)
        if total_cost > remaining_budget:
            heuristic += (total_cost - remaining_budget) * weights['cost'] * 10
        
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
    
    def plan_with_strategy(self,
                           attractions: List[Attraction],
                           num_days: int,
                           budget: float,
                           strategy: PlanningStrategy,
                           start_attraction_id: Optional[int] = None) -> Dict:
        if not attractions:
            return {
                'success': False,
                'message': 'No attractions available for planning',
                'itinerary': []
            }
        
        attractions_dict = {attr.id: attr for attr in attractions}
        
        strategy_info = self.strategies[strategy]
        weights = strategy_info['weights']
        
        def score_attraction(attr: Attraction, from_attr: Optional[Attraction] = None) -> float:
            score = 0.0
            score += attr.popularity * weights['popularity'] * 0.01
            score += attr.rating * weights['rating']
            score -= (attr.ticket_price / 100.0) * weights['cost']
            
            if from_attr:
                dist = self.calculate_distance(
                    from_attr.latitude, from_attr.longitude,
                    attr.latitude, attr.longitude
                )
                score -= dist * weights['distance']
            
            return score
        
        sorted_attractions = sorted(
            attractions, 
            key=lambda x: score_attraction(x),
            reverse=True
        )
        
        start_attraction = None
        if start_attraction_id and start_attraction_id in attractions_dict:
            start_attraction = attractions_dict[start_attraction_id]
        else:
            start_attraction = sorted_attractions[0]
        
        return self._greedy_plan_with_clustering(
            attractions, num_days, budget, start_attraction, strategy
        )
    
    def _greedy_plan_with_clustering(self,
                                      attractions: List[Attraction],
                                      num_days: int,
                                      budget: float,
                                      start_attraction: Attraction,
                                      strategy: PlanningStrategy = PlanningStrategy.BALANCED) -> Dict:
        clusters = self._cluster_attractions(attractions, num_days, strategy)
        
        itinerary = []
        total_cost = 0.0
        total_distance = 0.0
        
        for day_num, cluster in enumerate(clusters, 1):
            if not cluster:
                continue
            
            day_plan = self._optimize_day_route(cluster, start_attraction if day_num == 1 else None, strategy)
            
            day_cost = sum(a['ticket_price'] for a in day_plan['attractions'])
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
    
    def _cluster_attractions(self, attractions: List[Attraction], num_clusters: int,
                             strategy: PlanningStrategy = PlanningStrategy.BALANCED) -> List[List[Attraction]]:
        if num_clusters <= 0:
            return [attractions]
        
        if len(attractions) <= num_clusters:
            clusters = []
            for attr in attractions:
                clusters.append([attr])
            while len(clusters) < num_clusters:
                clusters.append([])
            return clusters
        
        weights = self.strategies[strategy]['weights']
        
        def cluster_score(attr: Attraction) -> float:
            score = 0.0
            score += attr.popularity * weights['popularity'] * 0.01
            score += attr.rating * weights['rating']
            return score
        
        sorted_by_score = sorted(attractions, key=cluster_score, reverse=True)
        centers = sorted_by_score[:num_clusters]
        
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
            if not clusters[i] and i < len(sorted_by_score):
                clusters[i] = [sorted_by_score[i]]
        
        return clusters
    
    def _optimize_day_route(self, 
                            attractions: List[Attraction],
                            start_attraction: Optional[Attraction] = None,
                            strategy: PlanningStrategy = PlanningStrategy.BALANCED) -> Dict:
        if not attractions:
            return {'attractions': [], 'total_distance': 0.0, 'route_details': []}
        
        attractions_list = attractions.copy()
        weights = self.strategies[strategy]['weights']
        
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
            best_score = float('-inf')
            next_attraction = None
            
            for attr in remaining:
                dist = self.calculate_distance(
                    current_location.latitude, current_location.longitude,
                    attr.latitude, attr.longitude
                )
                
                score = 0.0
                score += attr.popularity * weights['popularity'] * 0.01
                score += attr.rating * weights['rating']
                score -= (attr.ticket_price / 100.0) * weights['cost']
                score -= dist * weights['distance']
                
                if score > best_score:
                    best_score = score
                    next_attraction = attr
            
            travel_time = self.calculate_travel_time(
                self.calculate_distance(
                    current_location.latitude, current_location.longitude,
                    next_attraction.latitude, next_attraction.longitude
                )
            )
            
            actual_distance = self.calculate_distance(
                current_location.latitude, current_location.longitude,
                next_attraction.latitude, next_attraction.longitude
            )
            
            route_details.append({
                'from': current_location.name,
                'to': next_attraction.name,
                'distance': actual_distance,
                'travel_time_hours': travel_time
            })
            
            total_distance += actual_distance
            optimized_route.append(next_attraction)
            remaining.remove(next_attraction)
            current_location = next_attraction
        
        return {
            'attractions': [attr.to_dict() for attr in optimized_route],
            'total_distance': total_distance,
            'route_details': route_details
        }
    
    def plan_multiple_strategies(self,
                                  attractions: List[Attraction],
                                  num_days: int,
                                  budget: float,
                                  preferred_categories: List[str] = None,
                                  min_rating: float = 0.0,
                                  strategies: List[PlanningStrategy] = None) -> Dict:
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
                'plans': []
            }
        
        if strategies is None:
            strategies = [
                PlanningStrategy.BALANCED,
                PlanningStrategy.DISTANCE_FIRST,
                PlanningStrategy.POPULARITY_FIRST,
                PlanningStrategy.RATING_FIRST,
                PlanningStrategy.BUDGET_FRIENDLY
            ]
        
        plans = []
        for strategy in strategies:
            plan = self.plan_with_strategy(
                filtered_attractions, num_days, budget, strategy
            )
            
            if plan['success']:
                strategy_info = self.strategies[strategy]
                plan['strategy'] = {
                    'id': strategy.value,
                    'name': strategy_info['name'],
                    'description': strategy_info['description']
                }
                plans.append(plan)
        
        plans.sort(key=lambda x: (
            -sum(len(day['attractions']) for day in x['itinerary']),
            x['total_cost'],
            x['total_distance']
        ))
        
        return {
            'success': True,
            'message': f'Generated {len(plans)} itinerary plans',
            'plans': plans,
            'total_plans': len(plans)
        }
    
    def plan_itinerary(self,
                       attractions: List[Attraction],
                       num_days: int,
                       budget: float,
                       start_attraction_id: Optional[int] = None) -> Dict:
        return self.plan_with_strategy(
            attractions, num_days, budget, PlanningStrategy.BALANCED, start_attraction_id
        )
    
    def plan_with_constraints(self,
                              attractions: List[Attraction],
                              num_days: int,
                              budget: float,
                              preferred_categories: List[str] = None,
                              min_rating: float = 0.0) -> Dict:
        return self.plan_multiple_strategies(
            attractions, num_days, budget, preferred_categories, min_rating
        )
    
    def generate_summary(self, itinerary_data: Dict) -> Dict:
        if not itinerary_data.get('success'):
            return itinerary_data
        
        if 'plans' in itinerary_data:
            for plan in itinerary_data['plans']:
                plan['summary'] = self._generate_single_summary(plan)
            return itinerary_data
        else:
            summary = self._generate_single_summary(itinerary_data)
            return {
                **itinerary_data,
                'summary': summary
            }
    
    def _generate_single_summary(self, plan: Dict) -> Dict:
        itinerary = plan.get('itinerary', [])
        
        all_attractions = []
        for day in itinerary:
            all_attractions.extend(day.get('attractions', []))
        
        categories = {}
        for attr in all_attractions:
            cat = attr.get('category', 'Other')
            categories[cat] = categories.get(cat, 0) + 1
        
        return {
            'total_attractions': len(all_attractions),
            'categories': categories,
            'avg_cost_per_day': plan.get('total_cost', 0) / len(itinerary) if itinerary else 0,
            'avg_distance_per_day': plan.get('total_distance', 0) / len(itinerary) if itinerary else 0
        }
