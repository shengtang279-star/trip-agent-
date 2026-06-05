from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Union
# 定义旅行计划的数据模型，字段与前端表单对应不然会报错
class TripPlan(BaseModel):
    destination: str
    startDate: str
    endDate: str
    tripDays: int
    transportation: str
    accommodation: str
    preferences: List[str]
    extraInfo: str

# 前端的接口定义
'''
export interface TripPlan {
    destination: string;
    startDate: string;
    endDate: string;
    tripDays: number;
    transportation: string;
    accommodation: string;
    preferences: string[];
    extraInfo?: string;
} 
'''

class TripPlanResult(BaseModel):
    message: str
    data: TripPlan

class Location(BaseModel):
    """地理位置"""
    longitude: float = Field(..., description="经度")
    latitude: float = Field(..., description="纬度")


class Attraction(BaseModel):
    """景点信息"""
    day_index: int = Field(default=0, description="建议安排到第几天，从0开始")
    area: str = Field(default="", description="景点所在片区")
    cluster_reason: str = Field(default="", description="与同一天其他景点组合的原因")
    name: str = Field(..., description="景点名称")
    address: str = Field(..., description="地址")
    location: Location = Field(..., description="经纬度坐标")
    visit_duration: int = Field(..., description="建议游览时间(分钟)")
    description: str = Field(..., description="景点描述")
    category: Optional[str] = Field(default="景点", description="景点类别")
    rating: Optional[float] = Field(default=None, description="评分")
    photos: Optional[List[str]] = Field(default_factory=list, description="景点图片URL列表")
    poi_id: Optional[str] = Field(default="", description="POI ID")
    image_url: Optional[str] = Field(default=None, description="图片URL")
    ticket_price: int = Field(default=0, description="门票价格(元)")


class Meal(BaseModel):
    """餐饮信息"""
    type: str = Field(..., description="餐饮类型: breakfast/lunch/dinner/snack")
    name: str = Field(..., description="餐饮名称")
    address: Optional[str] = Field(default=None, description="地址")
    location: Optional[Location] = Field(default=None, description="经纬度坐标")
    description: Optional[str] = Field(default=None, description="描述")
    estimated_cost: int = Field(default=0, description="预估费用(元)")


class Hotel(BaseModel):
    """酒店信息"""
    name: str = Field(..., description="酒店名称")
    address: str = Field(default="", description="酒店地址")
    location: Optional[Location] = Field(default=None, description="酒店位置")
    price_range: str = Field(default="", description="价格范围")
    rating: str = Field(default="", description="评分")
    distance: str = Field(default="", description="距离景点距离")
    type: str = Field(default="", description="酒店类型")
    photos: Optional[List[str]] = Field(default_factory=list, description="酒店图片URL列表")
    image_url: Optional[str] = Field(default=None, description="酒店首图URL")
    estimated_cost: int = Field(default=0, description="预估费用(元/晚)")
    traffic_time_to_core: str = Field(default="", description="到当天核心景点的预计交通时间")
    traffic_mode: str = Field(default="", description="推荐交通方式")
    recommendation_reason: str = Field(default="", description="推荐理由")
    pros: List[str] = Field(default_factory=list, description="优点")
    cons: List[str] = Field(default_factory=list, description="缺点")

class HotelStrategy(BaseModel):
    stay_mode: str = Field(default="same_hotel", description="住宿模式：same_hotel 或 switch_hotel")
    should_switch_hotel: bool = Field(default=False, description="是否建议中途换酒店")
    reason: str = Field(default="", description="住宿策略原因")

class DayPlan(BaseModel):
    """单日行程"""
    date: str = Field(..., description="日期 YYYY-MM-DD")
    day_index: int = Field(..., description="第几天(从0开始)")
    description: str = Field(..., description="当日行程描述")
    transportation: str = Field(..., description="交通方式")
    accommodation: str = Field(..., description="住宿")
    hotel: Optional[Hotel] = Field(default=None, description="推荐酒店")
    attractions: List[Attraction] = Field(default=[], description="景点列表")
    meals: List[Meal] = Field(default=[], description="餐饮列表")


class WeatherInfo(BaseModel):
    """天气信息"""
    date: str = Field(..., description="日期 YYYY-MM-DD")
    day_weather: str = Field(default="", description="白天天气")
    night_weather: str = Field(default="", description="夜间天气")
    day_temp: Union[int, str] = Field(default=0, description="白天温度")
    night_temp: Union[int, str] = Field(default=0, description="夜间温度")
    wind_direction: str = Field(default="", description="风向")
    wind_power: str = Field(default="", description="风力")
    day_suggestion: str = Field(default="", description="每天的活动建议")

    @field_validator('day_temp', 'night_temp', mode='before')
    @classmethod
    def parse_temperature(cls, v):
        """解析温度,移除°C等单位"""
        if isinstance(v, str):
            # 移除°C, ℃等单位符号
            v = v.replace('°C', '').replace('℃', '').replace('°', '').strip()
            try:
                return int(v)
            except ValueError:
                return 0
        return v


class Budget(BaseModel):
    """预算信息"""
    total_attractions: int = Field(default=0, description="景点门票总费用")
    total_hotels: int = Field(default=0, description="酒店总费用")
    total_meals: int = Field(default=0, description="餐饮总费用")
    total_transportation: int = Field(default=0, description="交通总费用")
    total: int = Field(default=0, description="总费用")


class TripPlanRes(BaseModel):
    """旅行计划"""
    city: str = Field(..., description="目的地城市")
    start_date: str = Field(..., description="开始日期")
    end_date: str = Field(..., description="结束日期")
    days: List[DayPlan] = Field(..., description="每日行程")
    weather_info: List[WeatherInfo] = Field(default=[], description="天气信息")
    overall_suggestions: str = Field(..., description="总体建议")
    budget: Optional[Budget] = Field(default=None, description="预算信息")
    hotel_candidates: List[Hotel] = Field(default_factory=list, description="候选酒店列表")



class TripPlanResponse(BaseModel):
    """旅行计划响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")
    data: Optional[TripPlanRes] = Field(default=None, description="旅行计划数据")


class RoutePlan(BaseModel):
    '''已经选择好的景点和酒店信息'''
    city: str = Field(default='', description="城市名字")
    start_date: str = Field(default='', description="开始日期")
    end_date: str = Field(default='', description="结束日期")
    attractions: list = Field(default=[], description="每天的景点")
    hotel: dict = Field(default={}, description="所选择的酒店")

class ExportTripMeta(BaseModel):
    city: str
    startDate: str
    endDate: str
    dayCount: int
    exportTime: str

class ExportSelectedHotel(BaseModel):
    name: str
    address: str
    location: Optional[Location] = None
    type: str

class ExportSelectedItem(BaseModel):
    isSelected: bool
    name: str
    poi_id: str
    address: str
    location: Location
    node_type: str

class ExportRouteSegment(BaseModel):
    mode: str
    distance: int
    duration: int
    polyline: str

class ExportRouteNode(BaseModel):
    name: str
    node_type: str
    address: str
    location: Location

class ExportRouteDay(BaseModel):
    day_index: int
    date: str
    route_summary: str
    transportation_mode: str
    total_distance: int
    total_duration: int
    nodes: List[ExportRouteNode] = Field(default_factory=list)
    segments: List[ExportRouteSegment] = Field(default_factory=list)

class ExportSummary(BaseModel):
    overallSuggestions: str
    budget: Optional[Budget] = None
    
class ExportData(BaseModel):
    tripMeta: ExportTripMeta
    weather: List[WeatherInfo] = Field(default_factory=list)
    selectedHotel: Optional[ExportSelectedHotel] = None
    hotelCandidates: List[Hotel] = Field(default_factory=list)
    selectedAttractions: List[List[ExportSelectedItem]] = Field(default_factory=list)
    routeDays: List[ExportRouteDay] = Field(default_factory=list)
    summary: ExportSummary
    
class RegisterData(BaseModel):
    email: str
    password: str
    repassword: str = Field(default=None, description="确认密码")

class RegisterResponse(BaseModel):
    success: bool
    message: str 
    data: Optional[RegisterData] = None 
    
class TokenData(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginResponse(BaseModel):
    success: bool
    message: str
    data: Optional[TokenData] = None


class RagConversationItem(BaseModel):
    id: str
    title: str
    preview: str = ""
    updatedAt: str


class RagMessageItem(BaseModel):
    id: str
    conversationId: str
    role: str
    content: str
    createdAt: str
    references: List[str] = Field(default_factory=list)


class RagConversationDetail(BaseModel):
    id: str
    title: str
    status: str
    summary: str = ""
    messages: List[RagMessageItem] = Field(default_factory=list)


class RagAskContext(BaseModel):
    city: str = ""
    trip_days: int = 0
    transportation: str = ""
    accommodation: str = ""
    preferences: List[str] = Field(default_factory=list)
    extra_info: str = ""


class RagCreateConversationRequest(BaseModel):
    title: str = "新建对话"


class RagCreateConversationResponse(BaseModel):
    success: bool
    message: str
    data: Optional[RagConversationItem] = None


class RagConversationListResponse(BaseModel):
    success: bool
    message: str
    data: List[RagConversationItem] = Field(default_factory=list)


class RagConversationDetailResponse(BaseModel):
    success: bool
    message: str
    data: Optional[RagConversationDetail] = None


class RagDeleteConversationResponse(BaseModel):
    success: bool
    message: str


class RagAskRequest(BaseModel):
    conversation_id: str
    question: str
    context: Optional[RagAskContext] = None


class RagAskResult(BaseModel):
    userMessage: RagMessageItem
    assistantMessage: RagMessageItem


class RagAskResponse(BaseModel):
    success: bool
    message: str
    data: Optional[RagAskResult] = None
