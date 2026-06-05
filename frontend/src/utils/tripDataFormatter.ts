import type {
  Attraction,
  Budget,
  DayPlan,
  HotelInfo,
  Location,
  TripPlanResponse,
  WeatherInfo
} from '../types'

export interface TripMetaData {
  city: string
  startDate: string
  endDate: string
  dayCount: number
}

export interface MapPoint {
  id: string
  name: string
  type: 'hotel' | 'attraction' | 'meal'
  date: string
  location: Location
  address?: string | null
}

export interface SplitTripData {
  tripMeta: TripMetaData
  weather: WeatherInfo[]
  days: DayPlan[]
  attractions: Attraction[]
  hotels: HotelInfo[]
  mapPoints: MapPoint[]
  summary: SummaryData
}

export interface SummaryData {
  overallSuggestions: string
  budget: Budget | null
  days: DayPlan[]
}

const emptySplitData: SplitTripData = {
  tripMeta: {
    city: '',
    startDate: '',
    endDate: '',
    dayCount: 0
  },
  weather: [],
  days: [],
  attractions: [],
  hotels: [],
  mapPoints: [],
  summary: {
    overallSuggestions: '',
    budget: null,
    days: []
  }
}

export function dataSplit(response: TripPlanResponse): SplitTripData {
  if (!response.success || !response.data) {
    return emptySplitData
  }
  // 后端返回的所有数据
  const tripData = response.data
  //景点
  const attractions = tripData.days.flatMap((day) => day.attractions)
  const budget: Budget = {
    total_attractions: tripData.budget!.total_attractions,
    total_hotels: tripData.budget!.total_hotels,
    total_meals: tripData.budget!.total_meals,
    total_transportation: tripData.budget!.total_transportation,
    total: tripData.budget!.total
  }

  const rawHotels = tripData.hotel_candidates?.length
    ? tripData.hotel_candidates
    : tripData.days
        .map((day) => day.hotel)
        .filter((hotel): hotel is HotelInfo => hotel !== null)

  const hotels = rawHotels.filter((hotel, index, list) => {
    const hotelKey = `${hotel.name}-${hotel.address}`
    return list.findIndex((item) => `${item.name}-${item.address}` === hotelKey) === index
  })

  const attractionPoints: MapPoint[] = tripData.days.flatMap((day) =>
    day.attractions.map((item) => ({
      id: `${day.date}-attraction-${item.poi_id ?? item.name}`,
      name: item.name,
      type: 'attraction',
      date: day.date,
      location: item.location,
      address: item.address
    }))
  )

  const hotelPoints: MapPoint[] = tripData.days.flatMap((day) => {
    if (!day.hotel?.location) {
      return []
    }

    return [
      {
        id: `${day.date}-hotel-${day.hotel.name}`,
        name: day.hotel.name,
        type: 'hotel',
        date: day.date,
        location: day.hotel.location,
        address: day.hotel.address
      }
    ]
  })

  const mealPoints: MapPoint[] = tripData.days.flatMap((day) =>
    day.meals.flatMap((meal) => {
      if (!meal.location) {
        return []
      }

      return [
        {
          id: `${day.date}-meal-${meal.name}`,
          name: meal.name,
          type: 'meal',
          date: day.date,
          location: meal.location,
          address: meal.address
        }
      ]
    })
  )

  return {
    tripMeta: {
      city: tripData.city,
      startDate: tripData.start_date,
      endDate: tripData.end_date,
      dayCount: tripData.days.length
    },
    weather: tripData.weather_info,
    days: tripData.days,
    attractions,
    hotels,
    mapPoints: [...attractionPoints, ...hotelPoints, ...mealPoints],
    summary: {
      overallSuggestions: tripData.overall_suggestions,
      budget: budget,
      days: tripData.days
    }
  }
}
