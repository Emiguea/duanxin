from app import db
from datetime import datetime

class Destination(db.Model):
    __tablename__ = 'destinations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(100))
    province = db.Column(db.String(100))
    city = db.Column(db.String(100))
    description = db.Column(db.Text)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    image_url = db.Column(db.String(500))
    rating = db.Column(db.Float, default=0.0)
    review_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    attractions = db.relationship('Attraction', backref='destination', lazy='dynamic',
                                  cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'country': self.country,
            'province': self.province,
            'city': self.city,
            'description': self.description,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'image_url': self.image_url,
            'rating': self.rating,
            'review_count': self.review_count
        }

class Attraction(db.Model):
    __tablename__ = 'attractions'
    
    id = db.Column(db.Integer, primary_key=True)
    destination_id = db.Column(db.Integer, db.ForeignKey('destinations.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100))
    description = db.Column(db.Text)
    address = db.Column(db.String(500))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    image_url = db.Column(db.String(500))
    ticket_price = db.Column(db.Float, default=0.0)
    rating = db.Column(db.Float, default=0.0)
    review_count = db.Column(db.Integer, default=0)
    recommended_duration = db.Column(db.Float)
    open_time = db.Column(db.String(100))
    close_time = db.Column(db.String(100))
    popularity = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'destination_id': self.destination_id,
            'name': self.name,
            'category': self.category,
            'description': self.description,
            'address': self.address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'image_url': self.image_url,
            'ticket_price': self.ticket_price,
            'rating': self.rating,
            'review_count': self.review_count,
            'recommended_duration': self.recommended_duration,
            'open_time': self.open_time,
            'close_time': self.close_time,
            'popularity': self.popularity
        }

class Transportation(db.Model):
    __tablename__ = 'transportations'
    
    id = db.Column(db.Integer, primary_key=True)
    from_attraction_id = db.Column(db.Integer, db.ForeignKey('attractions.id'))
    to_attraction_id = db.Column(db.Integer, db.ForeignKey('attractions.id'))
    type = db.Column(db.String(50))
    duration = db.Column(db.Float)
    cost = db.Column(db.Float)
    distance = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'from_attraction_id': self.from_attraction_id,
            'to_attraction_id': self.to_attraction_id,
            'type': self.type,
            'duration': self.duration,
            'cost': self.cost,
            'distance': self.distance
        }

class Itinerary(db.Model):
    __tablename__ = 'itineraries'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, default=0)
    title = db.Column(db.String(200))
    destination_id = db.Column(db.Integer, db.ForeignKey('destinations.id'))
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    total_days = db.Column(db.Integer)
    total_cost = db.Column(db.Float, default=0.0)
    total_distance = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(50), default='draft')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    days = db.relationship('ItineraryDay', backref='itinerary', lazy='dynamic',
                          cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'destination_id': self.destination_id,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'total_days': self.total_days,
            'total_cost': self.total_cost,
            'total_distance': self.total_distance,
            'status': self.status
        }

class ItineraryDay(db.Model):
    __tablename__ = 'itinerary_days'
    
    id = db.Column(db.Integer, primary_key=True)
    itinerary_id = db.Column(db.Integer, db.ForeignKey('itineraries.id'), nullable=False)
    day_number = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date)
    total_cost = db.Column(db.Float, default=0.0)
    total_distance = db.Column(db.Float, default=0.0)
    
    items = db.relationship('ItineraryItem', backref='itinerary_day', lazy='dynamic',
                           cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'itinerary_id': self.itinerary_id,
            'day_number': self.day_number,
            'date': self.date.isoformat() if self.date else None,
            'total_cost': self.total_cost,
            'total_distance': self.total_distance
        }

class ItineraryItem(db.Model):
    __tablename__ = 'itinerary_items'
    
    id = db.Column(db.Integer, primary_key=True)
    itinerary_day_id = db.Column(db.Integer, db.ForeignKey('itinerary_days.id'), nullable=False)
    attraction_id = db.Column(db.Integer, db.ForeignKey('attractions.id'))
    order = db.Column(db.Integer, nullable=False)
    activity_type = db.Column(db.String(50))
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)
    duration = db.Column(db.Float)
    cost = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text)
    
    def to_dict(self):
        return {
            'id': self.id,
            'itinerary_day_id': self.itinerary_day_id,
            'attraction_id': self.attraction_id,
            'order': self.order,
            'activity_type': self.activity_type,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration': self.duration,
            'cost': self.cost,
            'notes': self.notes
        }
