import { createSlice, type PayloadAction } from '@reduxjs/toolkit'
import type { TripPlanResponse } from '../types'
import { dataSplit, type SplitTripData } from './tripDataFormatter'

const initialTripPlan: TripPlanResponse = {
    success: true,
    message: '行程规划成功',
    data: {
        city: '北京',
        start_date: '2026-04-26',
        end_date: '2026-04-28',
        weather_info: [
            {
                date: '2026-04-26',
                day_weather: '晴',
                night_weather: '多云',
                day_temp: 24,
                night_temp: 13,
                wind_direction: '南',
                wind_power: '1-3',
                day_suggestion: '适合把宫殿、公园、长步行线路放到第一天'
            },
            {
                date: '2026-04-27',
                day_weather: '多云',
                night_weather: '晴',
                day_temp: 26,
                night_temp: 15,
                wind_direction: '西南',
                wind_power: '1-3',
                day_suggestion: '适合园林、城市漫游、节奏更松的景区组合'
            },
            {
                date: '2026-04-28',
                day_weather: '阴',
                night_weather: '小雨',
                day_temp: 22,
                night_temp: 12,
                wind_direction: '北',
                wind_power: '3-4',
                day_suggestion: '建议安排室内展馆或返程前短线活动，减少远距离位移'
            }
        ],
        days: [
            {
                date: '2026-04-26',
                day_index: 1,
                description: '抵达北京后先安排城市中轴线经典景点，节奏适中，适合初到北京的第一天。',
                transportation: '地铁 + 步行',
                accommodation: '北京王府井希尔顿酒店',
                hotel: {
                    name: '北京王府井希尔顿酒店',
                    address: '北京市东城区王府井东街8号',
                    location: {
                        longitude: 116.414827,
                        latitude: 39.913818
                    },
                    price_range: '900-1300',
                    rating: '4.7',
                    distance: '距王府井约0.6km',
                    type: '高档型酒店',
                    estimated_cost: 1100
                },
                attractions: [
                    {
                        name: '天安门广场',
                        address: '北京市东城区东长安街',
                        location: {
                            longitude: 116.397475,
                            latitude: 39.908722
                        },
                        visit_duration: 1.5,
                        description: '北京城市中轴线核心地标，适合上午参观和拍照。',
                        category: '城市地标',
                        rating: 4.8,
                        photos: [],
                        poi_id: 'amap_tiananmen_square',
                        image_url: null,
                        ticket_price: 0
                    },
                    {
                        name: '故宫博物院',
                        address: '北京市东城区景山前街4号',
                        location: {
                            longitude: 116.397026,
                            latitude: 39.918058
                        },
                        visit_duration: 4,
                        description: '明清皇家宫殿建筑群，北京历史文化旅行的核心景点。',
                        category: '历史文化',
                        rating: 4.9,
                        photos: [],
                        poi_id: 'amap_forbidden_city',
                        image_url: null,
                        ticket_price: 60
                    }
                ],
                meals: [
                    {
                        type: '午餐',
                        name: '四季民福烤鸭店',
                        address: '北京市东城区南池子大街11号',
                        location: {
                            longitude: 116.403563,
                            latitude: 39.914898
                        },
                        description: '靠近故宫，适合安排北京烤鸭和本地菜。',
                        estimated_cost: 160
                    },
                    {
                        type: '晚餐',
                        name: '东来顺饭庄',
                        address: '北京市东城区王府井大街',
                        location: {
                            longitude: 116.411799,
                            latitude: 39.913375
                        },
                        description: '北京老字号涮羊肉，适合第一晚体验本地风味。',
                        estimated_cost: 130
                    }
                ]
            },
            {
                date: '2026-04-27',
                day_index: 2,
                description: '第二天以皇家园林和高校街区为主，适合天气较好的户外游览。',
                transportation: '地铁 + 打车',
                accommodation: '北京王府井希尔顿酒店',
                hotel: {
                    name: '北京王府井希尔顿酒店',
                    address: '北京市东城区王府井东街8号',
                    location: {
                        longitude: 116.414827,
                        latitude: 39.913818
                    },
                    price_range: '900-1300',
                    rating: '4.7',
                    distance: '距王府井约0.6km',
                    type: '高档型酒店',
                    estimated_cost: 1100
                },
                attractions: [
                    {
                        name: '颐和园',
                        address: '北京市海淀区新建宫门路19号',
                        location: {
                            longitude: 116.275499,
                            latitude: 39.999932
                        },
                        visit_duration: 4,
                        description: '大型皇家园林，适合上午到下午慢游昆明湖和万寿山。',
                        category: '园林景区',
                        rating: 4.8,
                        photos: [],
                        poi_id: 'amap_summer_palace',
                        image_url: null,
                        ticket_price: 30
                    },
                    {
                        name: '圆明园遗址公园',
                        address: '北京市海淀区清华西路28号',
                        location: {
                            longitude: 116.304982,
                            latitude: 40.008594
                        },
                        visit_duration: 2.5,
                        description: '适合了解近代历史与遗址景观，可与颐和园组合游览。',
                        category: '历史遗址',
                        rating: 4.6,
                        photos: [],
                        poi_id: 'amap_yuanmingyuan',
                        image_url: null,
                        ticket_price: 10
                    }
                ],
                meals: [
                    {
                        type: '午餐',
                        name: '海淀食府',
                        address: '北京市海淀区中关村附近',
                        location: {
                            longitude: 116.316833,
                            latitude: 39.983412
                        },
                        description: '靠近当天景点，适合中途补给。',
                        estimated_cost: 90
                    },
                    {
                        type: '晚餐',
                        name: '簋街胡大饭馆',
                        address: '北京市东城区东直门内大街',
                        location: {
                            longitude: 116.429013,
                            latitude: 39.940521
                        },
                        description: '北京夜间餐饮街区，适合体验热闹氛围。',
                        estimated_cost: 150
                    }
                ]
            },
            {
                date: '2026-04-28',
                day_index: 3,
                description: '最后一天考虑可能有小雨，优先安排室内和半室内项目，减少长距离步行。',
                transportation: '地铁 + 出租车',
                accommodation: '北京王府井希尔顿酒店',
                hotel: {
                    name: '北京王府井希尔顿酒店',
                    address: '北京市东城区王府井东街8号',
                    location: {
                        longitude: 116.414827,
                        latitude: 39.913818
                    },
                    price_range: '900-1300',
                    rating: '4.7',
                    distance: '距王府井约0.6km',
                    type: '高档型酒店',
                    estimated_cost: 1100
                },
                attractions: [
                    {
                        name: '国家博物馆',
                        address: '北京市东城区东长安街16号',
                        location: {
                            longitude: 116.401374,
                            latitude: 39.905537
                        },
                        visit_duration: 3,
                        description: '大型室内博物馆，适合雨天安排历史文化参观。',
                        category: '博物馆',
                        rating: 4.8,
                        photos: [],
                        poi_id: 'amap_national_museum',
                        image_url: null,
                        ticket_price: 0
                    },
                    {
                        name: '前门大街',
                        address: '北京市东城区前门大街',
                        location: {
                            longitude: 116.397957,
                            latitude: 39.894157
                        },
                        visit_duration: 2,
                        description: '老北京商业街区，适合购买伴手礼和轻松收尾。',
                        category: '特色街区',
                        rating: 4.5,
                        photos: [],
                        poi_id: 'amap_qianmen',
                        image_url: null,
                        ticket_price: 0
                    }
                ],
                meals: [
                    {
                        type: '午餐',
                        name: '便宜坊烤鸭店',
                        address: '北京市东城区前门大街',
                        location: {
                            longitude: 116.398329,
                            latitude: 39.895149
                        },
                        description: '老字号烤鸭，适合行程最后一天安排。',
                        estimated_cost: 140
                    },
                    {
                        type: '下午茶',
                        name: '吴裕泰茶庄',
                        address: '北京市东城区前门大街',
                        location: {
                            longitude: 116.397886,
                            latitude: 39.895681
                        },
                        description: '适合购买茶叶伴手礼，顺便休息。',
                        estimated_cost: 50
                    }
                ]
            }
        ],
        hotel_candidates: [
            {
                name: '北京王府井希尔顿酒店',
                address: '北京市东城区王府井东街8号',
                location: {
                    longitude: 116.414827,
                    latitude: 39.913818
                },
                price_range: '900-1300',
                rating: '4.7',
                distance: '距中轴线核心景点约1.5km',
                type: '高档型酒店',
                estimated_cost: 1100,
                photos: ['https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=900&q=80'],
                image_url: 'https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=900&q=80',
                traffic_time_to_core: '10-20分钟',
                traffic_mode: '地铁 + 步行',
                recommendation_reason: '适合作为三天行程的固定住宿基地，前后两天都靠近中轴线和王府井商圈。',
                pros: ['靠近王府井和故宫片区', '前后两天返回方便', '舒适度和稳定性较高'],
                cons: ['第二天前往海淀西线通勤较长', '住宿成本偏高']
            },
            {
                name: '北京前门建国饭店',
                address: '北京市西城区永安路175号',
                location: {
                    longitude: 116.389578,
                    latitude: 39.894635
                },
                price_range: '600-900',
                rating: '4.5',
                distance: '距前门与天安门片区约1km',
                type: '舒适型酒店',
                estimated_cost: 760,
                photos: ['https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=900&q=80'],
                image_url: 'https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=900&q=80',
                traffic_time_to_core: '10-15分钟',
                traffic_mode: '步行 + 地铁',
                recommendation_reason: '更适合以天安门、前门、国家博物馆为核心的行程，收尾和返程都比较顺。',
                pros: ['靠近前门和国家博物馆', '价格比王府井更友好', '适合最后一天轻松收尾'],
                cons: ['到王府井商圈略远', '第二天去颐和园仍需较长通勤']
            },
            {
                name: '北京中关村皇冠假日酒店',
                address: '北京市海淀区知春路106号',
                location: {
                    longitude: 116.323921,
                    latitude: 39.976612
                },
                price_range: '700-1000',
                rating: '4.6',
                distance: '距颐和园和圆明园片区约6km',
                type: '高档型酒店',
                estimated_cost: 880,
                photos: ['https://images.unsplash.com/photo-1445019980597-93fa8acb246c?auto=format&fit=crop&w=900&q=80'],
                image_url: 'https://images.unsplash.com/photo-1445019980597-93fa8acb246c?auto=format&fit=crop&w=900&q=80',
                traffic_time_to_core: '20-35分钟',
                traffic_mode: '地铁 + 打车',
                recommendation_reason: '适合作为第二天海淀西线的备选住宿，如果愿意中途换酒店，可以降低当天通勤压力。',
                pros: ['更接近颐和园和圆明园', '适合海淀西线游览', '周边餐饮和交通选择较多'],
                cons: ['第一天和第三天离中轴线较远', '中途换酒店会增加行李和入住成本']
            }
        ],
        overall_suggestions: '4月26日至27日天气较适合户外游览，建议把故宫、颐和园等步行较多的景点安排在前两天。4月28日可能有小雨，建议优先选择国家博物馆等室内景点，并随身携带雨具。',
        budget: {
            total_attractions: 160,
            total_hotels: 3300,
            total_meals: 720,
            total_transportation: 260,
            total: 4440
        }
    }
}

const backendData = createSlice({
    name:'backendDateSlice',
    initialState: dataSplit(initialTripPlan) as SplitTripData,
    reducers:{
        setData(state,action: PayloadAction<TripPlanResponse>){
            Object.assign(state, dataSplit(action.payload))
        }
    }
})

export const { setData } = backendData.actions
export default backendData
