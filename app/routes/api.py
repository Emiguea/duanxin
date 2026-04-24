from flask import Blueprint, request, jsonify
from app import db
from app.models import Destination, Attraction, Itinerary, ItineraryDay, ItineraryItem
from app.services.data_collector import DataCollector
from app.services.itinerary_planner import HeuristicPlanner
from app.services.map_service import map_service
from datetime import datetime, date

api = Blueprint('api', __name__)
data_collector = DataCollector()
planner = HeuristicPlanner()

@api.route('/destinations', methods=['GET'])
def get_destinations():
    destinations = data_collector.get_all_destinations()
    return jsonify({
        'success': True,
        'data': destinations,
        'count': len(destinations)
    })

@api.route('/destinations/<int:dest_id>', methods=['GET'])
def get_destination(dest_id):
    destination = data_collector.get_destination_by_id(dest_id)
    if not destination:
        return jsonify({
            'success': False,
            'message': 'Destination not found'
        }), 404
    
    attractions = data_collector.get_attractions_by_destination(dest_id)
    destination['attractions'] = attractions
    
    return jsonify({
        'success': True,
        'data': destination
    })

@api.route('/attractions', methods=['GET'])
def get_attractions():
    dest_id = request.args.get('destination_id', type=int)
    keyword = request.args.get('keyword')
    category = request.args.get('category')
    min_rating = request.args.get('min_rating', type=float, default=0.0)
    
    if dest_id:
        attractions = data_collector.get_attractions_by_destination(dest_id)
    else:
        attractions = data_collector.search_attractions(
            keyword=keyword,
            category=category,
            min_rating=min_rating
        )
    
    return jsonify({
        'success': True,
        'data': attractions,
        'count': len(attractions)
    })

@api.route('/attractions/<int:attr_id>', methods=['GET'])
def get_attraction(attr_id):
    attraction = data_collector.get_attraction_by_id(attr_id)
    if not attraction:
        return jsonify({
            'success': False,
            'message': 'Attraction not found'
        }), 404
    
    return jsonify({
        'success': True,
        'data': attraction
    })

@api.route('/plan', methods=['POST'])
def plan_itinerary():
    data = request.get_json()
    
    if not data:
        return jsonify({
            'success': False,
            'message': 'No data provided'
        }), 400
    
    destination_id = data.get('destination_id')
    num_days = data.get('num_days', 3)
    budget = data.get('budget', 1000.0)
    preferred_categories = data.get('preferred_categories', [])
    min_rating = data.get('min_rating', 0.0)
    attraction_ids = data.get('attraction_ids', [])
    
    if not destination_id and not attraction_ids:
        return jsonify({
            'success': False,
            'message': 'Either destination_id or attraction_ids must be provided'
        }), 400
    
    if attraction_ids:
        attractions = []
        for attr_id in attraction_ids:
            attr = Attraction.query.get(attr_id)
            if attr:
                attractions.append(attr)
    else:
        attractions = Attraction.query.filter_by(destination_id=destination_id).all()
    
    if not attractions:
        return jsonify({
            'success': False,
            'message': 'No attractions found for planning'
        }), 404
    
    result = planner.plan_with_constraints(
        attractions=attractions,
        num_days=num_days,
        budget=budget,
        preferred_categories=preferred_categories if preferred_categories else None,
        min_rating=min_rating
    )
    
    result = planner.generate_summary(result)
    
    return jsonify(result)

@api.route('/itineraries', methods=['GET', 'POST'])
def handle_itineraries():
    if request.method == 'GET':
        itineraries = Itinerary.query.order_by(Itinerary.created_at.desc()).all()
        return jsonify({
            'success': True,
            'data': [it.to_dict() for it in itineraries],
            'count': len(itineraries)
        })
    
    elif request.method == 'POST':
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No data provided'
            }), 400
        
        itinerary = Itinerary(
            user_id=data.get('user_id', 0),
            title=data.get('title', 'My Trip'),
            destination_id=data.get('destination_id'),
            status='draft'
        )
        
        start_date_str = data.get('start_date')
        end_date_str = data.get('end_date')
        
        if start_date_str:
            itinerary.start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        if end_date_str:
            itinerary.end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        
        if itinerary.start_date and itinerary.end_date:
            itinerary.total_days = (itinerary.end_date - itinerary.start_date).days + 1
        
        db.session.add(itinerary)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Itinerary created successfully',
            'data': itinerary.to_dict()
        })

@api.route('/itineraries/<int:itinerary_id>', methods=['GET', 'PUT', 'DELETE'])
def handle_itinerary(itinerary_id):
    itinerary = Itinerary.query.get(itinerary_id)
    
    if not itinerary:
        return jsonify({
            'success': False,
            'message': 'Itinerary not found'
        }), 404
    
    if request.method == 'GET':
        days = []
        for day in itinerary.days.order_by(ItineraryDay.day_number).all():
            day_dict = day.to_dict()
            items = []
            for item in day.items.order_by(ItineraryItem.order).all():
                item_dict = item.to_dict()
                if item.attraction_id:
                    attr = Attraction.query.get(item.attraction_id)
                    if attr:
                        item_dict['attraction'] = attr.to_dict()
                items.append(item_dict)
            day_dict['items'] = items
            days.append(day_dict)
        
        result = itinerary.to_dict()
        result['days'] = days
        
        return jsonify({
            'success': True,
            'data': result
        })
    
    elif request.method == 'PUT':
        data = request.get_json()
        
        if data.get('title'):
            itinerary.title = data['title']
        if data.get('status'):
            itinerary.status = data['status']
        if data.get('start_date'):
            itinerary.start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        if data.get('end_date'):
            itinerary.end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
        
        if itinerary.start_date and itinerary.end_date:
            itinerary.total_days = (itinerary.end_date - itinerary.start_date).days + 1
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Itinerary updated successfully',
            'data': itinerary.to_dict()
        })
    
    elif request.method == 'DELETE':
        db.session.delete(itinerary)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Itinerary deleted successfully'
        })

@api.route('/map/direction', methods=['POST'])
def get_direction():
    data = request.get_json()
    
    if not data:
        return jsonify({
            'success': False,
            'message': 'No data provided'
        }), 400
    
    origin = data.get('origin')
    destination = data.get('destination')
    strategy = data.get('strategy', 0)
    
    if not origin or not destination:
        return jsonify({
            'success': False,
            'message': 'Origin and destination are required'
        }), 400
    
    result = map_service.get_direction(
        origin=(origin['latitude'], origin['longitude']),
        destination=(destination['latitude'], destination['longitude']),
        strategy=strategy
    )
    
    if result:
        return jsonify({
            'success': True,
            'data': result
        })
    else:
        return jsonify({
            'success': False,
            'message': 'Failed to get direction'
        }), 500

@api.route('/map/search', methods=['GET'])
def search_places():
    keyword = request.args.get('keyword')
    city = request.args.get('city')
    
    if not keyword:
        return jsonify({
            'success': False,
            'message': 'Keyword is required'
        }), 400
    
    results = map_service.search_places(keyword, city)
    
    return jsonify({
        'success': True,
        'data': results,
        'count': len(results)
    })

@api.route('/map/geocode', methods=['GET'])
def geocode():
    address = request.args.get('address')
    city = request.args.get('city')
    
    if not address:
        return jsonify({
            'success': False,
            'message': 'Address is required'
        }), 400
    
    result = map_service.geocode(address, city)
    
    if result:
        return jsonify({
            'success': True,
            'data': result
        })
    else:
        return jsonify({
            'success': False,
            'message': 'Failed to geocode address'
        }), 404

@api.route('/data/load-sample', methods=['POST'])
def load_sample_data():
    try:
        result = data_collector.load_sample_data()
        return jsonify({
            'success': True,
            'message': 'Sample data loaded successfully',
            'data': result
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Failed to load sample data: {str(e)}'
        }), 500

@api.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'success': True,
        'message': 'Tour Planner API is healthy',
        'timestamp': datetime.utcnow().isoformat()
    })
