import axios from 'axios';

const API_BASE_URL = process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token if available
api.interceptors.request.use((config) => {
  // TODO: Get token from Firebase Auth
  // const token = await auth.currentUser?.getIdToken();
  // if (token) {
  //   config.headers.Authorization = `Bearer ${token}`;
  // }
  return config;
});

export interface BirthData {
  name: string;
  date: string;
  time: string;
  location: string;
  latitude: number;
  longitude: number;
  tz_offset: number;
}

export interface ChartResponse {
  name: string;
  birth_date: string;
  birth_time: string;
  birth_place: string;
  latitude: number;
  longitude: number;
  ayanamsa: number;
  ascendant: PlanetPosition;
  planets: Record<string, PlanetPosition>;
  house_cusps_whole: number[];
  house_cusps_placidus: number[];
}

export interface PlanetPosition {
  name: string;
  longitude: number;
  rashi: string;
  rashi_index: number;
  nakshatra: string;
  nakshatra_index: number;
  pada: number;
  house: number;
  retrograde: boolean;
  degree_in_sign: number;
}

export interface ReadingResponse {
  id: string;
  chart: ChartResponse;
  reading: {
    summary: string;
    personality: {
      core_nature: string;
      strengths: string[];
      challenges: string[];
    };
    career: {
      natural_tendencies: string;
      best_fields: string[];
      timing: {
        current_dasha: string;
        outlook: string;
      };
    };
    relationships: {
      partner_indicators: string;
      compatibility_style: string;
      timing: string;
    };
    health: {
      constitution: string;
      vulnerable_areas: string[];
      prevention: string;
    };
    spirituality: {
      path: string;
      practices: string;
      timing: string;
    };
    agent_dialogue: Array<{
      agent: string;
      insight: string;
    }>;
    uncertainty_areas: string[];
    follow_up_questions: string[];
  };
  created_at: string;
}

// Chart endpoints
export const generateChart = async (birthData: BirthData): Promise<ChartResponse> => {
  const response = await api.post('/api/chart', birthData);
  return response.data;
};

// Reading endpoints
export const generateReading = async (birthData: BirthData): Promise<ReadingResponse> => {
  const response = await api.post('/api/reading', birthData);
  return response.data;
};

// Follow-up questions
export const askFollowUp = async (
  readingId: string,
  question: string
): Promise<{ answer: string; agent: string }> => {
  const response = await api.post(`/api/reading/${readingId}/followup`, { question });
  return response.data;
};

// Health check
export const healthCheck = async (): Promise<{ status: string }> => {
  const response = await api.get('/api/health');
  return response.data;
};

export default api;
