'use client';

import { useEffect, useRef, useState, useCallback } from 'react';
import maplibregl from 'maplibre-gl';
import StationList from '@/components/StationList';
import FilterPanel from '@/components/FilterPanel';
import VehicleSelector from '@/components/VehicleSelector';
import { Station, Operator, Vehicle } from '@/types/api';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

interface MapBounds {
  west: number;
  south: number;
  east: number;
  north: number;
}

export default function Home() {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const popupRef = useRef<maplibregl.Popup | null>(null);
  const stationsRef = useRef<Station[]>([]);
  const mapLoadedRef = useRef(false);

  const [stations, setStations] = useState<Station[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [mapBounds, setMapBounds] = useState<MapBounds | null>(null);
  const [selectedVehicleId, setSelectedVehicleId] = useState<number | null>(null);
  const [filters, setFilters] = useState({
    connectorType: '',
    powerType: '',
    minPowerKw: '',
    operatorId: '',
  });
  const [operators, setOperators] = useState<Operator[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);

  // Initialize map
  useEffect(() => {
    if (!mapContainerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: 'https://demotiles.maplibre.org/style.json',
      center: [78.9629, 20.5937], // Center of India
      zoom: 4.5,
      attributionControl: true,
    });

    map.addControl(new maplibregl.NavigationControl(), 'top-right');
    map.addControl(
      new maplibregl.GeolocateControl({
        positionOptions: { enableHighAccuracy: true },
        trackUserLocation: true,
        showUserHeading: true,
      }),
      'top-right'
    );

    map.on('load', () => {
      mapLoadedRef.current = true;
      // Add station layers
      map.addSource('stations', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
        cluster: true,
        clusterMaxZoom: 14,
        clusterRadius: 50,
      });

      // Cluster circles
      map.addLayer({
        id: 'clusters',
        type: 'circle',
        source: 'stations',
        filter: ['has', 'point_count'],
        paint: {
          'circle-color': [
            'step',
            ['get', 'point_count'],
            '#22c55e',
            10,
            '#3b82f6',
            50,
            '#ef4444',
          ],
          'circle-radius': ['step', ['get', 'point_count'], 20, 10, 30, 50, 40],
        },
      });

      // Cluster counts
      map.addLayer({
        id: 'cluster-count',
        type: 'symbol',
        source: 'stations',
        filter: ['has', 'point_count'],
        layout: {
          'text-field': '{point_count_abbreviated}',
          'text-font': ['DIN Offc Pro Medium', 'Arial Unicode MS Bold'],
          'text-size': 12,
        },
        paint: {
          'text-color': '#ffffff',
        },
      });

      // Individual stations
      map.addLayer({
        id: 'unclustered-point',
        type: 'circle',
        source: 'stations',
        filter: ['!', ['has', 'point_count']],
        paint: {
          'circle-color': [
            'match',
            ['get', 'connector_category'],
            'DC', '#ef4444',
            'AC', '#3b82f6',
            'MIXED', '#a855f7',
            '#6b7280',
          ],
          'circle-radius': 8,
          'circle-stroke-width': 2,
          'circle-stroke-color': '#ffffff',
          'circle-opacity': 0.9,
        },
      });

      // Hover effect
      map.on('mouseenter', 'unclustered-point', () => {
        map.getCanvas().style.cursor = 'pointer';
      });
      map.on('mouseleave', 'unclustered-point', () => {
        map.getCanvas().style.cursor = '';
      });

      // Click on station
      map.on('click', 'unclustered-point', (e) => {
        const feature = e.features?.[0];
        if (!feature) return;

        const station = stationsRef.current.find(s => s.id === feature.properties?.id);
        if (station && popupRef.current) {
          popupRef.current.remove();
        }
        if (station) {
          popupRef.current = new maplibregl.Popup({ offset: 25 })
            .setLngLat(e.lngLat)
            .setHTML(renderPopupContent(station))
            .addTo(map);
        }
      });

      // Click on cluster - zoom in
      map.on('click', 'clusters', (e) => {
        const features = map.queryRenderedFeatures(e.point, { layers: ['clusters'] });
        if (!features.length) return;
        const clusterId = features[0].properties?.cluster_id;
        const source = map.getSource('stations') as maplibregl.GeoJSONSource;
        const center = (features[0].geometry as GeoJSON.Point).coordinates as [number, number];
        source.getClusterExpansionZoom(clusterId).then((zoom) => {
          map.easeTo({ center, zoom: zoom + 1 });
        }).catch(() => {});
      });

      // Render any stations that arrived before the map finished loading
      updateMapMarkers(stationsRef.current);
    });

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // Fetch operators
  useEffect(() => {
    fetch(`${API_URL}/operators`)
      .then(res => res.json())
      .then(data => setOperators(data))
      .catch(console.error);
  }, []);

  // Fetch vehicles
  useEffect(() => {
    fetch(`${API_URL}/vehicles`)
      .then(res => res.json())
      .then(data => setVehicles(data))
      .catch(console.error);
  }, []);

  // Fetch stations based on map bounds and filters
  const fetchStations = useCallback(async () => {
    if (!mapBounds) return;

    setLoading(true);
    setError(null);

    try {
      const centerLat = (mapBounds.north + mapBounds.south) / 2;
      const centerLon = (mapBounds.east + mapBounds.west) / 2;
      const radiusKm = Math.max(
        haversineDistance(mapBounds.north, centerLon, mapBounds.south, centerLon),
        haversineDistance(centerLat, mapBounds.west, centerLat, mapBounds.east)
      ) / 2;

      const params = new URLSearchParams({
        lat: centerLat.toString(),
        lon: centerLon.toString(),
        radius_km: Math.min(radiusKm, 200).toString(),
        limit: '500',
      });

      if (filters.connectorType) params.append('connector_type', filters.connectorType);
      if (filters.powerType) params.append('power_type', filters.powerType);
      if (filters.minPowerKw) params.append('min_power_kw', filters.minPowerKw);
      if (filters.operatorId) params.append('operator_id', filters.operatorId);
      if (selectedVehicleId) params.append('vehicle_id', selectedVehicleId.toString());

      const response = await fetch(`${API_URL}/stations?${params}`);
      if (!response.ok) throw new Error('Failed to fetch stations');

      const data = await response.json();
      stationsRef.current = data;
      setStations(data);
      updateMapMarkers(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  }, [mapBounds, filters, selectedVehicleId]);

  // Update map when bounds change
  useEffect(() => {
    if (!mapRef.current) return;

    const handleMoveEnd = () => {
      const bounds = mapRef.current!.getBounds();
      setMapBounds({
        west: bounds.getWest(),
        south: bounds.getSouth(),
        east: bounds.getEast(),
        north: bounds.getNorth(),
      });
    };

    mapRef.current.on('moveend', handleMoveEnd);
    // Initial bounds
    handleMoveEnd();

    return () => {
      mapRef.current?.off('moveend', handleMoveEnd);
    };
  }, []);

  // Fetch stations when bounds or filters change
  useEffect(() => {
    const timeoutId = setTimeout(fetchStations, 300);
    return () => clearTimeout(timeoutId);
  }, [fetchStations]);

  const updateMapMarkers = (stationsData: Station[]) => {
    const source = mapRef.current?.getSource('stations') as maplibregl.GeoJSONSource | undefined;
    if (!mapLoadedRef.current || !source) return;

    const features = stationsData.map(station => {
      const connectorCategories = new Set<string>();
      let maxPower = 0;

      station.evses?.forEach(evse => {
        evse.connectors?.forEach(conn => {
          connectorCategories.add(conn.power_type);
          if (conn.max_electric_power_kw) {
            maxPower = Math.max(maxPower, conn.max_electric_power_kw);
          }
        });
      });

      let connectorCategory = 'UNKNOWN';
      if (connectorCategories.has('DC') && connectorCategories.has('AC')) {
        connectorCategory = 'MIXED';
      } else if (connectorCategories.has('DC')) {
        connectorCategory = 'DC';
      } else if (connectorCategories.has('AC')) {
        connectorCategory = 'AC';
      }

      return {
        type: 'Feature' as const,
        geometry: {
          type: 'Point' as const,
          coordinates: [station.longitude, station.latitude] as [number, number],
        },
        properties: {
          id: station.id,
          name: station.name,
          operator: station.operator?.name || 'Unknown',
          connector_category: connectorCategory,
          max_power_kw: maxPower,
          data_quality_status: station.data_quality_status,
        },
      };
    });

    source.setData({
      type: 'FeatureCollection',
      features,
    });
  };

  const handleFilterChange = (newFilters: typeof filters) => {
    setFilters(newFilters);
  };

  const handleVehicleSelect = (vehicleId: number | null) => {
    setSelectedVehicleId(vehicleId);
  };

  const renderPopupContent = (station: Station) => {
    const connectors = station.evses?.flatMap(evse => evse.connectors || []) || [];
    const dcConnectors = connectors.filter(c => c.power_type === 'DC');
    const acConnectors = connectors.filter(c => c.power_type === 'AC');
    const maxPower = Math.max(...connectors.map(c => c.max_electric_power_kw || 0), 0);

    return `
      <div class="p-3 min-w-[280px] max-w-[350px]">
        <div class="flex items-start justify-between mb-2">
          <h3 class="font-semibold text-gray-900 text-lg">${escapeHtml(station.name)}</h3>
          <span class="px-2 py-0.5 text-xs rounded-full ${
            station.data_quality_status === 'LIVE_VERIFIED' ? 'bg-green-100 text-green-800' :
            station.data_quality_status === 'STALE_DATA' ? 'bg-orange-100 text-orange-800' :
            'bg-gray-100 text-gray-700'
          }">
            ${escapeHtml(station.data_quality_status.replace(/_/g, ' '))}
          </span>
        </div>

        ${station.operator ? `
          <p class="text-sm text-gray-600 mb-1">
            <span class="font-medium">Operator:</span> ${escapeHtml(station.operator.name)}
          </p>
        ` : ''}

        ${station.address ? `
          <p class="text-sm text-gray-600 mb-1">
            <span class="font-medium">Address:</span> ${escapeHtml(station.address)}
          </p>
        ` : ''}

        ${station.city || station.state ? `
          <p class="text-sm text-gray-600 mb-2">
            ${escapeHtml(station.city || '')}${station.city && station.state ? ', ' : ''}${escapeHtml(station.state || '')}
          </p>
        ` : ''}

        <div class="border-t border-gray-200 pt-2 mb-2">
          <p class="text-sm font-medium text-gray-900 mb-1">Connectors (${connectors.length})</p>
          ${dcConnectors.length > 0 ? `
            <div class="mb-1">
              <span class="text-xs font-medium text-red-600">DC Fast:</span>
              <div class="flex flex-wrap gap-1 mt-0.5">
                ${dcConnectors.map(c => `
                  <span class="px-2 py-0.5 text-xs bg-red-50 text-red-700 rounded">
                    ${escapeHtml(c.normalised_connector_type)} ${c.max_electric_power_kw ? `@ ${c.max_electric_power_kw}kW` : ''}
                  </span>
                `).join('')}
              </div>
            </div>
          ` : ''}
          ${acConnectors.length > 0 ? `
            <div class="mb-1">
              <span class="text-xs font-medium text-blue-600">AC:</span>
              <div class="flex flex-wrap gap-1 mt-0.5">
                ${acConnectors.map(c => `
                  <span class="px-2 py-0.5 text-xs bg-blue-50 text-blue-700 rounded">
                    ${escapeHtml(c.normalised_connector_type)} ${c.max_electric_power_kw ? `@ ${c.max_electric_power_kw}kW` : ''}
                  </span>
                `).join('')}
              </div>
            </div>
          ` : ''}
        </div>

        ${maxPower > 0 ? `
          <p class="text-sm text-gray-600">
            <span class="font-medium">Max Power:</span> ${maxPower} kW
          </p>
        ` : ''}

        <div class="flex gap-2 mt-3 pt-2 border-t border-gray-200">
          <a
            href="https://www.google.com/maps/dir/?api=1&destination=${station.latitude},${station.longitude}"
            target="_blank"
            rel="noopener noreferrer"
            class="flex-1 text-center px-3 py-2 bg-primary-600 text-white text-sm rounded hover:bg-primary-700 transition"
          >
            Directions
          </a>
        </div>
      </div>
    `;
  };

  // Map legend
  const getLegendItems = () => [
    { color: '#ef4444', label: 'DC Fast Charging' },
    { color: '#3b82f6', label: 'AC Charging' },
    { color: '#a855f7', label: 'Mixed (AC + DC)' },
    { color: '#6b7280', label: 'Unknown Type' },
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.234 10.147a3 3 0 01-4.243 0l-1-1a3 3 0 010-4.243l4.535-4.535a3 3 0 014.243 0l4.536 4.536a3 3 0 010 4.243l-1 1a3 3 0 01-4.243 0l-3.535-3.535a1 1 0 10-1.414 1.414l3.536 3.536a1 1 0 001.414 0l1.536-1.536a1 1 0 011.414 0l1.535 1.535a1 1 0 001.414 0l1.536-1.536a1 1 0 011.414 0l4.536 4.536a3 3 0 010 4.243l-1 1a3 3 0 01-4.243 0l-3.535 3.535a1 1 0 01-1.414-1.414l3.536-3.536a1 1 0 000-1.414l-1.536-1.536a1 1 0 010-1.414l-1.535-1.535a1 1 0 00-1.414 0L13.234 10.147z" />
                </svg>
              </div>
              <h1 className="text-xl font-bold text-gray-900">OneEV India</h1>
            </div>
            <p className="text-sm text-gray-500 hidden sm:block">
              Find EV charging stations across India
            </p>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="flex h-[calc(100vh-4rem)] overflow-hidden">
        {/* Left Sidebar - Filters & Vehicle Selector */}
        <aside className="w-80 lg:w-96 bg-white border-r border-gray-200 flex-shrink-0 overflow-y-auto">
          <div className="p-4 space-y-6">
            {/* Vehicle Selector */}
            <VehicleSelector
              vehicles={vehicles}
              selectedVehicleId={selectedVehicleId}
              onSelect={handleVehicleSelect}
            />

            {/* Filters */}
            <FilterPanel
              filters={filters}
              onChange={handleFilterChange}
              operators={operators}
            />

            {/* Stats */}
            <div className="text-sm text-gray-600">
              <p>{stations.length} stations found</p>
              {loading && <p className="text-primary-600">Loading...</p>}
              {error && <p className="text-red-600">{error}</p>}
            </div>
          </div>
        </aside>

        {/* Map Area */}
        <main className="flex-1 relative min-w-0">
          <div
            ref={mapContainerRef}
            id="map"
            className="w-full h-full"
          />

          {/* Map Legend */}
          <div className="absolute bottom-4 left-4 z-20 bg-white rounded-lg shadow-lg p-3 border border-gray-200">
            <p className="text-sm font-medium text-gray-900 mb-2">Charger Types</p>
            <div className="space-y-1.5">
              {getLegendItems().map((item, idx) => (
                <div key={idx} className="flex items-center gap-2">
                  <div
                    className="w-3 h-3 rounded-full border border-white shadow-sm"
                    style={{ backgroundColor: item.color }}
                  />
                  <span className="text-sm text-gray-700">{item.label}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Cluster info */}
          {mapRef.current && (
            <div className="absolute top-4 right-4 z-20 bg-white rounded-lg shadow-lg p-3 border border-gray-200">
              <p className="text-sm text-gray-600">
                Zoom in to see individual stations
              </p>
            </div>
          )}
        </main>

        {/* Right Sidebar - Station List */}
        <aside className="w-80 lg:w-96 bg-white border-l border-gray-200 flex-shrink-0 overflow-y-auto hidden lg:block">
          <StationList
            stations={stations}
            selectedVehicleId={selectedVehicleId}
            loading={loading}
          />
        </aside>
      </div>
    </div>
  );
}

function escapeHtml(value: string): string {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// Haversine distance helper
function haversineDistance(lat1: number, lon1: number, lat2: number, lon2: number): number {
  const R = 6371; // Earth radius in km
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
    Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
    Math.sin(dLon/2) * Math.sin(dLon/2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
  return R * c;
}