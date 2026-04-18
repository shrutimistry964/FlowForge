const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface MetricsResponse {
  raw_count: number;
  enriched_count: number;
  geolocated_count: number;
  canonical_count: number;
  failures_count: number;
}

export interface HealthResponse {
  status: string;
}

export async function fetchMetrics(): Promise<MetricsResponse> {
  const response = await fetch(`${API_URL}/api/v1/metrics/summary`, {
    cache: 'no-store',
  });
  
  if (!response.ok) {
    throw new Error('Failed to fetch metrics');
  }
  
  return response.json();
}

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_URL}/health`, {
    cache: 'no-store',
  });
  
  if (!response.ok) {
    throw new Error('Failed to fetch health status');
  }
  
  return response.json();
}
