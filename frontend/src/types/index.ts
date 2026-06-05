import type { ComponentType } from 'react'

export interface ComponentItem {
  id: string
  component: ComponentType<{ isVisible?: boolean }>
}

export interface Options {
  value: string
  label: string
}

export interface TripPlan {
  destination: string
  startDate: string
  endDate: string
  tripDays: number
  transportation: string
  accommodation: string
  preferences: string[]
  extraInfo?: string
}

export interface StepItem {
  id: string
  title: string
  subtitle: string
}

export interface Location {
  longitude: number
  latitude: number
}

export interface WeatherInfo {
  date: string
  day_weather: string
  night_weather: string
  day_temp: number
  night_temp: number
  wind_direction: string
  wind_power: string
  day_suggestion: string
}

export interface Attraction {
  name: string
  address: string
  location: Location
  visit_duration: number
  description: string
  category?: string
  rating?: number | null
  photos?: string[]
  poi_id: string
  image_url?: string | null
  ticket_price: number
}

export interface HotelInfo {
  name: string
  address: string
  location: Location | null
  price_range: string
  rating: string
  distance: string
  type: string
  estimated_cost: number
  photos?: string[]
  image_url?: string | null
  traffic_time_to_core?: string
  traffic_mode?: string
  recommendation_reason?: string
  pros?: string[]
  cons?: string[]
}

export interface Meal {
  type: string
  name: string
  address?: string | null
  location?: Location | null
  description?: string | null
  estimated_cost: number
}

export interface DayPlan {
  date: string
  day_index: number
  description: string
  transportation: string
  accommodation: string
  hotel: HotelInfo | null
  attractions: Attraction[]
  meals: Meal[]
}

export interface Budget {
  total_attractions: number
  total_hotels: number
  total_meals: number
  total_transportation: number
  total: number
}

export interface TripPlanResult {
  city: string
  start_date: string
  end_date: string
  weather_info: WeatherInfo[]
  days: DayPlan[]
  hotel_candidates?: HotelInfo[]
  overall_suggestions: string
  budget: Budget | null
}

export interface TripPlanResponse {
  success: boolean
  message: string
  data: TripPlanResult | null
}

export interface MonitorItem {
  label: string
  value: string
}

export interface SelectedItem {
  isSelected: boolean
  name: string
  poi_id: string
  address: string
  location: {
    longitude: number
    latitude: number
  }
  node_type: 'hotel' | 'attraction' | 'meal'
}

export interface SelectedHotel {
  name: string
  address: string
  location: Location | null
  type: string
}

export interface RoutePlanRequest {
  city: string
  start_date: string
  end_date: string
  attractions: SelectedItem[][]
  hotel: SelectedHotel | Record<string, never>
}

export interface RouteSegment {
  mode: 'driving' | 'walking' | 'transit' | 'mixed' | string
  distance: number
  duration: number
  polyline: string
}

export interface RouteNode {
  name: string
  node_type: 'hotel' | 'attraction' | 'meal'
  address: string
  location: {
    longitude: number
    latitude: number
  }
}

export interface RouteDay {
  day_index: number
  date: string
  route_summary: string
  transportation_mode: 'driving' | 'walking' | 'transit' | 'mixed' | string
  total_distance: number
  total_duration: number
  nodes: RouteNode[]
  segments: RouteSegment[]
}

export interface RoutePlanResponse {
  success: boolean
  message: string
  data: {
    days: RouteDay[]
  }
}

export interface RoutePlanDayInput {
  day_index: number
  date: string
  hotel: RouteNodeInput[]
  attractions: RouteNodeInput[]
  meals?: RouteNodeInput[]
}

export interface RouteNodeInput {
  poi_id: string
  name: string
  address: string
  location: {
    longitude: number
    latitude: number
  }
  node_type: 'hotel' | 'attraction' | 'meal'
}

export interface ExportTripPlanData {
  tripMeta: {
    city: string
    startDate: string
    endDate: string
    dayCount: number
    exportTime: string
  }
  weather: WeatherInfo[]
  selectedHotel: SelectedHotel | null
  hotelCandidates: HotelInfo[]
  selectedAttractions: SelectedItem[][]
  routeDays: RouteDay[]
  summary: {
    overallSuggestions: string
    budget: Budget | null
  }
}

export interface LoginData {
  email: string
  password: string
  repassword?: string
}

export interface ChangePasswordData {
  oldPassword: string
  newPassword: string
  confirmNewPassword: string
}

export interface SetPasswordResponse {
  success: boolean
  message: string
}

export interface RagConversationItem {
  id: string
  title: string
  preview: string
  updatedAt: string
  active?: boolean
}

export interface RagMessage {
  id: string
  conversationId: string
  role: 'user' | 'assistant'
  content: string
  createdAt: string
  references?: string[]
}

export interface RagConversationDetail {
  id: string
  title: string
  status: 'idle' | 'asking' | 'done'
  summary?: string
  messages: RagMessage[]
}

export interface RagAskContext {
  city?: string
  trip_days?: number
  transportation?: string
  accommodation?: string
  preferences?: string[]
  extra_info?: string
}

export interface RagCreateConversationRequest {
  title: string
}

export interface RagCreateConversationResponse {
  success: boolean
  message: string
  data: RagConversationItem | null
}

export interface RagConversationListResponse {
  success: boolean
  message: string
  data: RagConversationItem[]
}

export interface RagConversationDetailResponse {
  success: boolean
  message: string
  data: RagConversationDetail | null
}

export interface RagDeleteConversationResponse {
  success: boolean
  message: string
}

export interface RagAskRequest {
  conversation_id: string
  question: string
  context?: RagAskContext
}

export interface RagAskResponse {
  success: boolean
  message: string
  data: {
    userMessage: RagMessage
    assistantMessage: RagMessage
  } | null
}

export interface RagStreamStartEvent {
  type: 'start'
  userMessage: RagMessage
  assistantMessage: RagMessage
}

export interface RagStreamDeltaEvent {
  type: 'delta'
  content: string
}

export interface RagStreamDoneEvent {
  type: 'done'
  assistantMessage: RagMessage
  conversation: RagConversationItem
}

export interface RagStreamErrorEvent {
  type: 'error'
  message: string
}

export type RagStreamEvent =
  | RagStreamStartEvent
  | RagStreamDeltaEvent
  | RagStreamDoneEvent
  | RagStreamErrorEvent
