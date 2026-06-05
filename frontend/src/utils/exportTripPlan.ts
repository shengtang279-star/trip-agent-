import type {
  ExportTripPlanData,
  RouteDay,
  SelectedHotel,
  SelectedItem
} from '@/types'
import type { SplitTripData } from './tripDataFormatter'

export interface BuildExportTripPlanParams {
  backendData: SplitTripData
  selectedAttractions: SelectedItem[][]
  selectedHotel: SelectedHotel | Record<string, never>
  routeDays: RouteDay[]
}

const isSelectedHotel = (
  hotel: SelectedHotel | Record<string, never>
): hotel is SelectedHotel => 'name' in hotel && typeof hotel.name === 'string'

export const buildExportTripPlanData = ({
  backendData,
  selectedAttractions,
  selectedHotel,
  routeDays
}: BuildExportTripPlanParams): ExportTripPlanData => {
  return {
    tripMeta: {
      city: backendData.tripMeta.city,
      startDate: backendData.tripMeta.startDate,
      endDate: backendData.tripMeta.endDate,
      dayCount: backendData.tripMeta.dayCount,
      exportTime: new Date().toISOString()
    },
    weather: backendData.weather,
    selectedHotel: isSelectedHotel(selectedHotel) ? selectedHotel : null,
    hotelCandidates: backendData.hotels,
    selectedAttractions,
    routeDays,
    summary: {
      overallSuggestions: backendData.summary.overallSuggestions,
      budget: backendData.summary.budget
    }
  }
}
