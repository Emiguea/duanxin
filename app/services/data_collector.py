from app import db
from app.models import Destination, Attraction, Transportation
from datetime import datetime

class DataCollector:
    def __init__(self):
        pass
    
    def load_sample_data(self):
        destinations = [
            {
                'name': '北京',
                'country': '中国',
                'province': '北京市',
                'city': '北京市',
                'description': '中华人民共和国首都，历史文化名城，拥有众多名胜古迹和人文景观。',
                'latitude': 39.9042,
                'longitude': 116.4074,
                'rating': 4.8,
                'review_count': 50000
            },
            {
                'name': '上海',
                'country': '中国',
                'province': '上海市',
                'city': '上海市',
                'description': '中国最大的经济中心城市，国际化大都市，融合了东西方文化。',
                'latitude': 31.2304,
                'longitude': 121.4737,
                'rating': 4.7,
                'review_count': 45000
            },
            {
                'name': '西安',
                'country': '中国',
                'province': '陕西省',
                'city': '西安市',
                'description': '十三朝古都，丝绸之路起点，拥有世界闻名的兵马俑。',
                'latitude': 34.3416,
                'longitude': 108.9398,
                'rating': 4.9,
                'review_count': 60000
            },
            {
                'name': '杭州',
                'country': '中国',
                'province': '浙江省',
                'city': '杭州市',
                'description': '人间天堂，西湖美景，历史文化名城。',
                'latitude': 30.2741,
                'longitude': 120.1551,
                'rating': 4.8,
                'review_count': 55000
            },
            {
                'name': '成都',
                'country': '中国',
                'province': '四川省',
                'city': '成都市',
                'description': '天府之国，美食天堂，大熊猫的故乡。',
                'latitude': 30.5728,
                'longitude': 104.0668,
                'rating': 4.8,
                'review_count': 52000
            }
        ]
        
        for dest_data in destinations:
            existing = Destination.query.filter_by(name=dest_data['name']).first()
            if not existing:
                dest = Destination(**dest_data)
                db.session.add(dest)
        
        db.session.commit()
        
        self._load_beijing_attractions()
        self._load_shanghai_attractions()
        self._load_xian_attractions()
        self._load_hangzhou_attractions()
        self._load_chengdu_attractions()
        
        db.session.commit()
        return {'message': 'Sample data loaded successfully', 'destinations': len(destinations)}
    
    def _load_beijing_attractions(self):
        beijing = Destination.query.filter_by(name='北京').first()
        if not beijing:
            return
        
        attractions = [
            {
                'destination_id': beijing.id,
                'name': '故宫博物院',
                'category': '历史古迹',
                'description': '中国明清两代的皇家宫殿，世界上现存规模最大的木质结构建筑群。',
                'address': '北京市东城区景山前街4号',
                'latitude': 39.9163,
                'longitude': 116.3972,
                'ticket_price': 60.0,
                'rating': 4.9,
                'review_count': 25000,
                'recommended_duration': 3.0,
                'open_time': '08:30',
                'close_time': '17:00',
                'popularity': 100
            },
            {
                'destination_id': beijing.id,
                'name': '八达岭长城',
                'category': '历史古迹',
                'description': '明长城中保存最好的一段，也是最具代表性的一段。',
                'address': '北京市延庆区八达岭镇',
                'latitude': 40.3575,
                'longitude': 116.0203,
                'ticket_price': 45.0,
                'rating': 4.8,
                'review_count': 20000,
                'recommended_duration': 4.0,
                'open_time': '06:30',
                'close_time': '19:00',
                'popularity': 95
            },
            {
                'destination_id': beijing.id,
                'name': '颐和园',
                'category': '园林景观',
                'description': '中国清朝时期皇家园林，以昆明湖、万寿山为基址。',
                'address': '北京市海淀区新建宫门路19号',
                'latitude': 39.9999,
                'longitude': 116.2755,
                'ticket_price': 30.0,
                'rating': 4.7,
                'review_count': 15000,
                'recommended_duration': 2.5,
                'open_time': '06:30',
                'close_time': '18:00',
                'popularity': 90
            },
            {
                'destination_id': beijing.id,
                'name': '天坛公园',
                'category': '历史古迹',
                'description': '明清两代皇帝祭天、祈谷的场所，中国现存最大的古代祭祀性建筑群。',
                'address': '北京市东城区天坛内东里7号',
                'latitude': 39.8882,
                'longitude': 116.4172,
                'ticket_price': 15.0,
                'rating': 4.6,
                'review_count': 12000,
                'recommended_duration': 2.0,
                'open_time': '06:00',
                'close_time': '22:00',
                'popularity': 85
            },
            {
                'destination_id': beijing.id,
                'name': '天安门广场',
                'category': '历史古迹',
                'description': '世界上最大的城市广场之一，中华人民共和国的象征。',
                'address': '北京市东城区天安门广场',
                'latitude': 39.9055,
                'longitude': 116.3976,
                'ticket_price': 0.0,
                'rating': 4.8,
                'review_count': 30000,
                'recommended_duration': 1.5,
                'open_time': '全天',
                'close_time': '全天',
                'popularity': 98
            },
            {
                'destination_id': beijing.id,
                'name': '南锣鼓巷',
                'category': '特色街区',
                'description': '北京最古老的街区之一，保存着元大都时期的胡同风貌。',
                'address': '北京市东城区南锣鼓巷胡同',
                'latitude': 39.9376,
                'longitude': 116.4089,
                'ticket_price': 0.0,
                'rating': 4.5,
                'review_count': 18000,
                'recommended_duration': 2.0,
                'open_time': '全天',
                'close_time': '22:00',
                'popularity': 88
            }
        ]
        
        for attr_data in attractions:
            existing = Attraction.query.filter_by(name=attr_data['name'], destination_id=attr_data['destination_id']).first()
            if not existing:
                attr = Attraction(**attr_data)
                db.session.add(attr)
    
    def _load_shanghai_attractions(self):
        shanghai = Destination.query.filter_by(name='上海').first()
        if not shanghai:
            return
        
        attractions = [
            {
                'destination_id': shanghai.id,
                'name': '外滩',
                'category': '特色街区',
                'description': '上海的象征，万国建筑博览群，夜景迷人。',
                'address': '上海市黄浦区中山东一路',
                'latitude': 31.2304,
                'longitude': 121.4935,
                'ticket_price': 0.0,
                'rating': 4.8,
                'review_count': 28000,
                'recommended_duration': 2.0,
                'open_time': '全天',
                'close_time': '全天',
                'popularity': 95
            },
            {
                'destination_id': shanghai.id,
                'name': '东方明珠塔',
                'category': '现代建筑',
                'description': '上海地标性建筑，亚洲第四高塔。',
                'address': '上海市浦东新区世纪大道1号',
                'latitude': 31.2397,
                'longitude': 121.4998,
                'ticket_price': 160.0,
                'rating': 4.7,
                'review_count': 22000,
                'recommended_duration': 2.0,
                'open_time': '08:00',
                'close_time': '21:30',
                'popularity': 92
            },
            {
                'destination_id': shanghai.id,
                'name': '豫园',
                'category': '园林景观',
                'description': '江南古典园林，始建于明代嘉靖、万历年间。',
                'address': '上海市黄浦区安仁街132号',
                'latitude': 31.2272,
                'longitude': 121.4925,
                'ticket_price': 40.0,
                'rating': 4.6,
                'review_count': 15000,
                'recommended_duration': 2.0,
                'open_time': '08:30',
                'close_time': '17:00',
                'popularity': 85
            },
            {
                'destination_id': shanghai.id,
                'name': '南京路步行街',
                'category': '特色街区',
                'description': '中国第一商业街，百年老店与现代商厦并存。',
                'address': '上海市黄浦区南京路',
                'latitude': 31.2364,
                'longitude': 121.4755,
                'ticket_price': 0.0,
                'rating': 4.7,
                'review_count': 20000,
                'recommended_duration': 2.0,
                'open_time': '全天',
                'close_time': '22:00',
                'popularity': 90
            }
        ]
        
        for attr_data in attractions:
            existing = Attraction.query.filter_by(name=attr_data['name'], destination_id=attr_data['destination_id']).first()
            if not existing:
                attr = Attraction(**attr_data)
                db.session.add(attr)
    
    def _load_xian_attractions(self):
        xian = Destination.query.filter_by(name='西安').first()
        if not xian:
            return
        
        attractions = [
            {
                'destination_id': xian.id,
                'name': '秦始皇兵马俑博物馆',
                'category': '历史古迹',
                'description': '世界第八大奇迹，秦始皇陵的陪葬坑。',
                'address': '陕西省西安市临潼区秦陵北路',
                'latitude': 34.3853,
                'longitude': 109.2787,
                'ticket_price': 120.0,
                'rating': 4.9,
                'review_count': 35000,
                'recommended_duration': 3.0,
                'open_time': '08:30',
                'close_time': '18:00',
                'popularity': 100
            },
            {
                'destination_id': xian.id,
                'name': '大雁塔',
                'category': '历史古迹',
                'description': '唐代著名高僧玄奘法师译经之地，西安的标志性建筑。',
                'address': '陕西省西安市雁塔区大雁塔街道',
                'latitude': 34.2183,
                'longitude': 108.9664,
                'ticket_price': 50.0,
                'rating': 4.7,
                'review_count': 18000,
                'recommended_duration': 2.0,
                'open_time': '08:00',
                'close_time': '18:30',
                'popularity': 90
            },
            {
                'destination_id': xian.id,
                'name': '回民街',
                'category': '特色街区',
                'description': '西安著名的美食街，汇聚了陕西各种特色小吃。',
                'address': '陕西省西安市莲湖区北院门',
                'latitude': 34.2623,
                'longitude': 108.9489,
                'ticket_price': 0.0,
                'rating': 4.6,
                'review_count': 25000,
                'recommended_duration': 2.0,
                'open_time': '10:00',
                'close_time': '23:00',
                'popularity': 95
            },
            {
                'destination_id': xian.id,
                'name': '西安城墙',
                'category': '历史古迹',
                'description': '中国现存规模最大、保存最完整的古代城垣。',
                'address': '陕西省西安市碑林区南大街2号',
                'latitude': 34.2558,
                'longitude': 108.9535,
                'ticket_price': 54.0,
                'rating': 4.8,
                'review_count': 20000,
                'recommended_duration': 2.0,
                'open_time': '08:00',
                'close_time': '22:00',
                'popularity': 92
            }
        ]
        
        for attr_data in attractions:
            existing = Attraction.query.filter_by(name=attr_data['name'], destination_id=attr_data['destination_id']).first()
            if not existing:
                attr = Attraction(**attr_data)
                db.session.add(attr)
    
    def _load_hangzhou_attractions(self):
        hangzhou = Destination.query.filter_by(name='杭州').first()
        if not hangzhou:
            return
        
        attractions = [
            {
                'destination_id': hangzhou.id,
                'name': '西湖',
                'category': '自然景观',
                'description': '人间天堂，中国著名的风景名胜区，世界文化遗产。',
                'address': '浙江省杭州市西湖区',
                'latitude': 30.2430,
                'longitude': 120.1446,
                'ticket_price': 0.0,
                'rating': 4.9,
                'review_count': 40000,
                'recommended_duration': 4.0,
                'open_time': '全天',
                'close_time': '全天',
                'popularity': 100
            },
            {
                'destination_id': hangzhou.id,
                'name': '灵隐寺',
                'category': '历史古迹',
                'description': '杭州最早的名刹，中国佛教禅宗十大古刹之一。',
                'address': '浙江省杭州市西湖区灵隐路法云弄1号',
                'latitude': 30.2391,
                'longitude': 120.0959,
                'ticket_price': 75.0,
                'rating': 4.7,
                'review_count': 15000,
                'recommended_duration': 2.5,
                'open_time': '07:00',
                'close_time': '18:00',
                'popularity': 88
            },
            {
                'destination_id': hangzhou.id,
                'name': '宋城',
                'category': '主题乐园',
                'description': '大型宋文化主题公园，再现宋代繁华景象。',
                'address': '浙江省杭州市西湖区之江路148号',
                'latitude': 30.1920,
                'longitude': 120.0807,
                'ticket_price': 320.0,
                'rating': 4.6,
                'review_count': 18000,
                'recommended_duration': 4.0,
                'open_time': '09:00',
                'close_time': '21:30',
                'popularity': 85
            },
            {
                'destination_id': hangzhou.id,
                'name': '河坊街',
                'category': '特色街区',
                'description': '杭州历史文化街区，保留了清末民初的建筑风格。',
                'address': '浙江省杭州市上城区河坊街',
                'latitude': 30.2462,
                'longitude': 120.1610,
                'ticket_price': 0.0,
                'rating': 4.5,
                'review_count': 12000,
                'recommended_duration': 2.0,
                'open_time': '全天',
                'close_time': '22:00',
                'popularity': 80
            }
        ]
        
        for attr_data in attractions:
            existing = Attraction.query.filter_by(name=attr_data['name'], destination_id=attr_data['destination_id']).first()
            if not existing:
                attr = Attraction(**attr_data)
                db.session.add(attr)
    
    def _load_chengdu_attractions(self):
        chengdu = Destination.query.filter_by(name='成都').first()
        if not chengdu:
            return
        
        attractions = [
            {
                'destination_id': chengdu.id,
                'name': '成都大熊猫繁育研究基地',
                'category': '自然景观',
                'description': '世界著名的大熊猫迁地保护基地、科研繁育基地。',
                'address': '四川省成都市成华区熊猫大道1375号',
                'latitude': 30.7209,
                'longitude': 104.1048,
                'ticket_price': 55.0,
                'rating': 4.9,
                'review_count': 35000,
                'recommended_duration': 3.0,
                'open_time': '07:30',
                'close_time': '18:00',
                'popularity': 100
            },
            {
                'destination_id': chengdu.id,
                'name': '锦里古街',
                'category': '特色街区',
                'description': '成都著名的商业步行街，仿古建筑群。',
                'address': '四川省成都市武侯区武侯祠大街231号',
                'latitude': 30.6460,
                'longitude': 104.0535,
                'ticket_price': 0.0,
                'rating': 4.7,
                'review_count': 25000,
                'recommended_duration': 2.0,
                'open_time': '全天',
                'close_time': '23:00',
                'popularity': 95
            },
            {
                'destination_id': chengdu.id,
                'name': '宽窄巷子',
                'category': '特色街区',
                'description': '成都遗留下来的较成规模的清朝古街道。',
                'address': '四川省成都市青羊区长顺上街127号',
                'latitude': 30.6638,
                'longitude': 104.0466,
                'ticket_price': 0.0,
                'rating': 4.6,
                'review_count': 20000,
                'recommended_duration': 2.0,
                'open_time': '全天',
                'close_time': '22:00',
                'popularity': 90
            },
            {
                'destination_id': chengdu.id,
                'name': '武侯祠',
                'category': '历史古迹',
                'description': '中国唯一的君臣合祀庙宇，纪念蜀汉丞相诸葛亮。',
                'address': '四川省成都市武侯区武侯祠大街231号',
                'latitude': 30.6459,
                'longitude': 104.0517,
                'ticket_price': 50.0,
                'rating': 4.7,
                'review_count': 18000,
                'recommended_duration': 2.0,
                'open_time': '08:00',
                'close_time': '18:30',
                'popularity': 88
            }
        ]
        
        for attr_data in attractions:
            existing = Attraction.query.filter_by(name=attr_data['name'], destination_id=attr_data['destination_id']).first()
            if not existing:
                attr = Attraction(**attr_data)
                db.session.add(attr)
    
    def get_all_destinations(self):
        destinations = Destination.query.order_by(Destination.rating.desc()).all()
        return [dest.to_dict() for dest in destinations]
    
    def get_destination_by_id(self, dest_id):
        destination = Destination.query.get(dest_id)
        if destination:
            return destination.to_dict()
        return None
    
    def get_attractions_by_destination(self, dest_id):
        attractions = Attraction.query.filter_by(destination_id=dest_id).order_by(
            Attraction.popularity.desc()).all()
        return [attr.to_dict() for attr in attractions]
    
    def get_attraction_by_id(self, attr_id):
        attraction = Attraction.query.get(attr_id)
        if attraction:
            return attraction.to_dict()
        return None
    
    def search_attractions(self, keyword=None, category=None, min_rating=0.0):
        query = Attraction.query
        
        if keyword:
            query = query.filter(
                (Attraction.name.contains(keyword) | 
                 Attraction.description.contains(keyword))
            )
        
        if category:
            query = query.filter_by(category=category)
        
        if min_rating > 0:
            query = query.filter(Attraction.rating >= min_rating)
        
        attractions = query.order_by(Attraction.popularity.desc()).all()
        return [attr.to_dict() for attr in attractions]
