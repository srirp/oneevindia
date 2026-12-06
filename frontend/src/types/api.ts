export interface Operator {
  id: number;
  name: string;
  website?: string;
  api_status?: string;
  ocpi_support_status?: string;
}

export interface Connector {
  id: number;
  evse_id: number;
  source_connector_type?: string;
  normalised_connector_type: string;
  format?: string;
  power_type: string;
  max_voltage?: number;
  max_amperage?: number;
  max_electric_power_kw?: number;
  status?: string;
  last_updated_at: string;
}

export interface EVSE {
  id: number;
  operator_evse_id?: string;
  status: string;
  max_power_kw?: number;
  last_status_update?: string;
  connectors: Connector[];
}

export interface Station {
  id: number;
  name: string;
  address?: string;
  city?: string;
  state?: string;
  postal_code?: string;
  latitude: number;
  longitude: number;
  opening_hours?: string;
  operator_id?: number;
  operator?: Operator;
  source_id?: number;
  source_record_id?: string;
  source_updated_at?: string;
  fetched_at: string;
  verified_at?: string;
  data_quality_status: string;
  evses: EVSE[];
  is_compatible?: boolean | null;
  compatibility_reason?: string | null;
}

export interface Vehicle {
  id: number;
  manufacturer: string;
  model: string;
  model_year?: number;
  variant?: string;
  vehicle_category: string;
  battery_capacity_kwh?: number;
  ac_connector?: string;
  ac_max_power_kw?: number;
  dc_connector?: string;
  dc_max_power_kw?: number;
  specification_source_url?: string;
  verified_at?: string;
}

export interface StationFilterParams {
  lat?: number;
  lon?: number;
  radius_km?: number;
  city?: string;
  state?: string;
  operator_id?: number;
  connector_type?: string;
  power_type?: string;
  min_power_kw?: number;
  vehicle_id?: number;
  limit?: number;
  offset?: number;
}