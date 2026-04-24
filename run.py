from app import create_app, db
from app.models import Destination, Attraction, Transportation, Itinerary, ItineraryDay, ItineraryItem
from app.services.data_collector import DataCollector

app = create_app('development')

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'Destination': Destination,
        'Attraction': Attraction,
        'Transportation': Transportation,
        'Itinerary': Itinerary,
        'ItineraryDay': ItineraryDay,
        'ItineraryItem': ItineraryItem
    }

@app.cli.command('init-db')
def init_db():
    db.create_all()
    print('Database initialized.')

@app.cli.command('load-sample')
def load_sample():
    collector = DataCollector()
    result = collector.load_sample_data()
    print(f"Sample data loaded: {result}")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        if Destination.query.count() == 0:
            print('Loading sample data...')
            collector = DataCollector()
            collector.load_sample_data()
            print('Sample data loaded successfully!')
    
    print('=' * 60)
    print('  智能旅游行程规划系统')
    print('=' * 60)
    print('')
    print('  访问地址: http://localhost:5000')
    print('  API 文档: http://localhost:5000/api/health')
    print('')
    print('  功能特性:')
    print('  - 5个热门旅游城市 (北京、上海、西安、杭州、成都)')
    print('  - 20+精选景点数据')
    print('  - AI启发式行程规划算法')
    print('  - 高德地图API集成')
    print('  - 行程保存与管理')
    print('')
    print('=' * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
