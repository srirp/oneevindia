'use client';

import { useEffect, useRef, useState, useCallback } from 'react';
import maplibregl from 'maplibre-gl';
import { brandFor, drawBadge } from '@/lib/brands';
import StationList from '@/components/StationList';
import FilterPanel from '@/components/FilterPanel';
import VehicleSelector from '@/components/VehicleSelector';
import { Station, Operator, Vehicle } from '@/types/api';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';
// Positron is a very light vector style: far fewer layers/tiles than "liberty", so it loads quickly
const MAP_STYLE = 'https://tiles.openfreemap.org/styles/positron';

interface MapBounds {
  west: number;
  south: number;
  east: number;
  north: number;
}

const LEGEND = [
  { color: '#f43f5e', label: 'DC fast' },
  { color: '#3b82f6', label: 'AC' },
  { color: '#8b5cf6', label: 'Mixed' },
  { color: '#94a3b8', label: 'Unknown' },
];

export default function Home() {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const popupRef = useRef<maplibregl.Popup | null>(null);
  const userMarkerRef = useRef<maplibregl.Marker | null>(null);
  const stationsRef = useRef<Station[]>([]);
  const mapLoadedRef = useRef(false);
  const abortRef = useRef<AbortController | null>(null);

  const [stations, setStations] = useState<Station[]>([]);
  const [loading, setLoading] = useState(false);
  const [mapReady, setMapReady] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);
  const [locating, setLocating] = useState(false);
  const [userLoc, setUserLoc] = useState<{ lat: number; lon: number } | null>(null);
  const [sheet, setSheet] = useState<'peek' | 'half' | 'full'>('peek');
  const touchY = useRef<number | null>(null);
  const [showPanel, setShowPanel] = useState(false);
  const [mapBounds, setMapBounds] = useState<MapBounds | null>(null);
  const [selectedVehicleId, setSelectedVehicleId] = useState<number | null>(null);
  const [filters, setFilters] = useState({
    connectorType: '',
    powerType: '',
    minPowerKw: '',
    operatorId: '',
    availableOnly: false,
  });
  const [operators, setOperators] = useState<Operator[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 6000);
  }, []);

  const openPopup = useCallback((station: Station, lngLat?: maplibregl.LngLatLike) => {
    const map = mapRef.current;
    if (!map) return;
    popupRef.current?.remove();
    popupRef.current = new maplibregl.Popup({ offset: 14, closeButton: true, maxWidth: 'min(320px, 88vw)' })
      .setLngLat(lngLat ?? [station.longitude, station.latitude])
      .setHTML(renderPopupContent(station))
      .addTo(map);
  }, []);

  const updateMapMarkers = useCallback((stationsData: Station[]) => {
    const source = mapRef.current?.getSource('stations') as maplibregl.GeoJSONSource | undefined;
    if (!mapLoadedRef.current || !source) return;

    const features = stationsData.map((station) => {
      const cats = new Set<string>();
      station.evses?.forEach((evse) => evse.connectors?.forEach((c) => cats.add(c.power_type)));

      let category = 'UNKNOWN';
      if (cats.has('DC') && cats.has('AC')) category = 'MIXED';
      else if (cats.has('DC')) category = 'DC';
      else if (cats.has('AC')) category = 'AC';

      return {
        type: 'Feature' as const,
        geometry: { type: 'Point' as const, coordinates: [station.longitude, station.latitude] as [number, number] },
        properties: { id: station.id, connector_category: category, brand: brandFor(station.operator?.name)?.key ?? 'other' },
      };
    });

    source.setData({ type: 'FeatureCollection', features });
  }, []);

  // Initialize map
  useEffect(() => {
    if (!mapContainerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: MAP_STYLE,
      center: [78.9629, 20.5937], // Center of India
      zoom: 4.5,
      attributionControl: false,
    });

    map.addControl(new maplibregl.AttributionControl({ compact: true }), 'bottom-left');
    map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'bottom-right');
    // Brand badge images are drawn on demand: id format "b|<brand>|<category>"
    map.on('styleimagemissing', (e) => {
      const [tag, brand, category] = e.id.split('|');
      if (tag !== 'b' || map.hasImage(e.id)) return;
      map.addImage(e.id, drawBadge(brand, category), { pixelRatio: 2 });
    });
    map.on('error', (e) => console.error('MapLibre error:', e.error || e));

    const handleMoveEnd = () => {
      const b = map.getBounds();
      setMapBounds({ west: b.getWest(), south: b.getSouth(), east: b.getEast(), north: b.getNorth() });
    };
    map.on('moveend', handleMoveEnd);
    handleMoveEnd();

    map.once('style.load', () => {
      mapLoadedRef.current = true;

      map.addSource('stations', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
        cluster: true,
        clusterMaxZoom: 14,
        clusterRadius: 50,
      });

      map.addLayer({
        id: 'clusters',
        type: 'circle',
        source: 'stations',
        filter: ['has', 'point_count'],
        paint: {
          'circle-color': ['step', ['get', 'point_count'], '#34d399', 10, '#10b981', 50, '#047857'],
          'circle-radius': ['step', ['get', 'point_count'], 16, 10, 22, 50, 30],
          'circle-stroke-width': 4,
          'circle-stroke-color': 'rgba(16,185,129,0.25)',
        },
      });

      map.addLayer({
        id: 'cluster-count',
        type: 'symbol',
        source: 'stations',
        filter: ['has', 'point_count'],
        layout: {
          'text-field': '{point_count_abbreviated}',
          'text-font': ['Noto Sans Bold'],
          'text-size': 12,
        },
        paint: { 'text-color': '#ffffff' },
      });

      map.addLayer({
        id: 'unclustered-point',
        type: 'circle',
        source: 'stations',
        filter: ['!', ['has', 'point_count']],
        paint: {
          'circle-color': [
            'match',
            ['get', 'connector_category'],
            'DC', '#f43f5e',
            'AC', '#3b82f6',
            'MIXED', '#8b5cf6',
            '#94a3b8',
          ],
          'circle-radius': ['interpolate', ['linear'], ['zoom'], 5, 5, 14, 9],
          'circle-stroke-width': 2.5,
          'circle-stroke-color': '#ffffff',
        },
        maxzoom: 10,
      });

      // From zoom 10, show brand badges instead of plain dots
      map.addLayer({
        id: 'brand-badges',
        type: 'symbol',
        source: 'stations',
        minzoom: 10,
        filter: ['!', ['has', 'point_count']],
        layout: {
          'icon-image': ['concat', 'b|', ['get', 'brand'], '|', ['get', 'connector_category']],
          'icon-size': ['interpolate', ['linear'], ['zoom'], 10, 0.7, 15, 1],
          'icon-allow-overlap': true,
        },
      });

      const pointer = (layer: string) => {
        map.on('mouseenter', layer, () => { map.getCanvas().style.cursor = 'pointer'; });
        map.on('mouseleave', layer, () => { map.getCanvas().style.cursor = ''; });
      };
      pointer('unclustered-point');
      pointer('brand-badges');
      pointer('clusters');

      const onPointClick = (e: maplibregl.MapLayerMouseEvent) => {
        const feature = e.features?.[0];
        if (!feature) return;
        const station = stationsRef.current.find((s) => s.id === feature.properties?.id);
        if (station) openPopup(station, e.lngLat);
      };
      map.on('click', 'unclustered-point', onPointClick);
      map.on('click', 'brand-badges', onPointClick);

      map.on('click', 'clusters', (e) => {
        const features = map.queryRenderedFeatures(e.point, { layers: ['clusters'] });
        if (!features.length) return;
        const clusterId = features[0].properties?.cluster_id;
        const source = map.getSource('stations') as maplibregl.GeoJSONSource;
        const center = (features[0].geometry as GeoJSON.Point).coordinates as [number, number];
        source
          .getClusterExpansionZoom(clusterId)
          .then((zoom) => map.easeTo({ center, zoom: zoom + 1 }))
          .catch(() => {});
      });

      setMapReady(true);
      updateMapMarkers(stationsRef.current);
    });

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      mapLoadedRef.current = false;
    };
  }, [openPopup, updateMapMarkers]);

  // Free hosting puts the API to sleep when idle; tell the user if the first load is slow
  useEffect(() => {
    if (!loading) return;
    const t = setTimeout(() => showToast('Waking up the server… this can take up to a minute on first visit.'), 5000);
    return () => clearTimeout(t);
  }, [loading, showToast]);

  // Fetch operators + vehicles
  useEffect(() => {
    fetch(`${API_URL}/operators`).then((r) => r.json()).then(setOperators).catch(console.error);
    fetch(`${API_URL}/vehicles`).then((r) => r.json()).then(setVehicles).catch(console.error);
  }, []);

  // Fetch stations based on map bounds and filters
  const fetchStations = useCallback(async () => {
    if (!mapBounds) return;

    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    setLoading(true);
    setError(null);

    try {
      const centerLat = (mapBounds.north + mapBounds.south) / 2;
      const centerLon = (mapBounds.east + mapBounds.west) / 2;
      const radiusKm =
        Math.max(
          haversineDistance(mapBounds.north, centerLon, mapBounds.south, centerLon),
          haversineDistance(centerLat, mapBounds.west, centerLat, mapBounds.east)
        ) / 2;

      const params = new URLSearchParams({
        lat: centerLat.toString(),
        lon: centerLon.toString(),
        radius_km: Math.max(0.5, Math.min(radiusKm, 500)).toString(),
        limit: '500',
      });

      if (filters.connectorType) params.append('connector_type', filters.connectorType);
      if (filters.powerType) params.append('power_type', filters.powerType);
      if (filters.minPowerKw) params.append('min_power_kw', filters.minPowerKw);
      if (filters.operatorId) params.append('operator_id', filters.operatorId);
      if (filters.availableOnly) params.append('available_only', 'true');
      if (selectedVehicleId) params.append('vehicle_id', selectedVehicleId.toString());

      const response = await fetch(`${API_URL}/stations?${params}`, { signal: controller.signal });
      if (!response.ok) throw new Error('Failed to fetch stations');

      const data = await response.json();
      stationsRef.current = data;
      setStations(data);
      updateMapMarkers(data);
      setLoading(false);
    } catch (err) {
      if (err instanceof DOMException && err.name === 'AbortError') return; // superseded by a newer request
      setError(err instanceof Error ? err.message : 'Unknown error');
      setLoading(false);
    }
  }, [mapBounds, filters, selectedVehicleId, updateMapMarkers]);

  // Debounced fetch
  useEffect(() => {
    const id = setTimeout(fetchStations, 250);
    return () => clearTimeout(id);
  }, [fetchStations]);

  // "Find my location"
  const locateMe = () => {
    const map = mapRef.current;
    if (!map) return;

    const goTo = (lng: number, lat: number, zoom: number) => {
      const lngLat: [number, number] = [lng, lat];
      setUserLoc({ lat, lon: lng });
      userMarkerRef.current?.remove();
      const el = document.createElement('div');
      el.className = 'user-dot';
      userMarkerRef.current = new maplibregl.Marker({ element: el }).setLngLat(lngLat).addTo(map);
      map.flyTo({ center: lngLat, zoom, essential: true, duration: 1500 });
    };

    // Approximate, city-level fallback when the device cannot give a fix
    const ipFallback = async () => {
      try {
        const res = await fetch('https://ipwho.is/');
        const data = await res.json();
        if (data?.success && typeof data.latitude === 'number') {
          goTo(data.longitude, data.latitude, 11);
          showToast('Showing your approximate location (from your network). Exact location is unavailable on this device.');
          return;
        }
      } catch {
        /* fall through */
      }
      showToast('Could not determine your location. Try again, or pan/zoom the map manually.');
    };

    if (!('geolocation' in navigator)) {
      ipFallback();
      return;
    }
    setLocating(true);

    const onError = (err: GeolocationPositionError) => {
      if (err.code === err.PERMISSION_DENIED) {
        setLocating(false);
        showToast('Location is blocked. Allow it via the lock icon in the address bar, and in macOS System Settings → Privacy & Security → Location Services for your browser.');
      } else {
        ipFallback().finally(() => setLocating(false));
      }
    };

    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLocating(false);
        goTo(pos.coords.longitude, pos.coords.latitude, 13);
      },
      (err) => {
        if (err.code === err.PERMISSION_DENIED) return onError(err);
        // Retry once with high accuracy (uses GPS/Wi-Fi hardware where available)
        navigator.geolocation.getCurrentPosition(
          (pos) => {
            setLocating(false);
            goTo(pos.coords.longitude, pos.coords.latitude, 13);
          },
          onError,
          { enableHighAccuracy: true, timeout: 8000, maximumAge: 0 }
        );
      },
      { enableHighAccuracy: false, timeout: 8000, maximumAge: 60000 }
    );
  };

  const focusStation = (station: Station) => {
    const map = mapRef.current;
    if (!map) return;
    map.flyTo({ center: [station.longitude, station.latitude], zoom: Math.max(map.getZoom(), 14), essential: true });
    setSheet('peek');
    map.once('moveend', () => openPopup(station));
  };

  const ORDER = ['peek', 'half', 'full'] as const;
  const stepSheet = (dir: 1 | -1) =>
    setSheet((cur) => ORDER[Math.min(2, Math.max(0, ORDER.indexOf(cur) + dir))]);
  const SHEET_H = { peek: '13.5rem', half: '50dvh', full: '85dvh' } as const;

  // Distance reference: the user's location if known, otherwise the map centre
  const origin =
    userLoc ??
    (mapBounds
      ? { lat: (mapBounds.north + mapBounds.south) / 2, lon: (mapBounds.east + mapBounds.west) / 2 }
      : undefined);

  const activeFilterCount = Object.values(filters).filter(Boolean).length + (selectedVehicleId ? 1 : 0);

  return (
    <div className="relative h-[100dvh] w-screen overflow-hidden bg-slate-100">
      <div ref={mapContainerRef} id="map" className="absolute inset-0" />

      {!mapReady && (
        <div className="absolute inset-0 z-10 flex items-center justify-center bg-slate-100">
          <div className="flex items-center gap-3 text-slate-500">
            <span className="h-5 w-5 animate-spin rounded-full border-2 border-emerald-500 border-t-transparent" />
            <span className="text-sm font-medium">Loading map…</span>
          </div>
        </div>
      )}

      {/* Top bar */}
      <header className="pointer-events-none absolute left-0 right-0 top-0 z-30 flex items-start justify-between gap-3 p-4">
        <div className="pointer-events-auto flex items-center gap-3 rounded-2xl bg-white/90 px-4 py-2.5 shadow-lg shadow-slate-900/5 ring-1 ring-slate-900/5 backdrop-blur">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-400 to-emerald-600 text-white shadow-sm">
            <svg className="h-5 w-5" viewBox="0 0 24 24" fill="currentColor"><path d="M13 2 4 14h6l-1 8 9-12h-6l1-8z" /></svg>
          </div>
          <div className="leading-tight">
            <h1 className="text-base font-bold tracking-tight text-slate-900">OneEV India</h1>
            <p className="hidden text-xs text-slate-500 sm:block">Find EV charging stations across India</p>
          </div>
        </div>

        <button
          onClick={() => setShowPanel((v) => !v)}
          className="pointer-events-auto flex items-center gap-2 rounded-2xl bg-white/90 px-4 py-2.5 text-sm font-medium text-slate-700 shadow-lg shadow-slate-900/5 ring-1 ring-slate-900/5 backdrop-blur transition hover:bg-white"
        >
          <svg className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round"><path d="M3 6h18M7 12h10M10 18h4" /></svg>
          Filters
          {activeFilterCount > 0 && (
            <span className="rounded-full bg-emerald-500 px-1.5 text-xs font-semibold text-white">{activeFilterCount}</span>
          )}
        </button>
      </header>

      {/* Filters panel */}
      {showPanel && (
        <aside className="fixed inset-0 z-40 overflow-y-auto bg-white p-4 sm:absolute sm:inset-auto sm:bottom-16 sm:left-4 sm:top-24 sm:z-20 sm:w-[340px] sm:rounded-2xl sm:bg-white/95 sm:shadow-xl sm:shadow-slate-900/10 sm:ring-1 sm:ring-slate-900/5 sm:backdrop-blur">
          <div className="mb-3 flex items-center justify-between sm:hidden">
            <span className="text-lg font-bold text-slate-900">Filters</span>
            <button onClick={() => setShowPanel(false)} className="rounded-xl bg-emerald-600 px-4 py-2 text-sm font-semibold text-white">Show {stations.length} stations</button>
          </div>
          <div className="space-y-5">
            <VehicleSelector vehicles={vehicles} selectedVehicleId={selectedVehicleId} onSelect={setSelectedVehicleId} />
            <FilterPanel filters={filters} onChange={setFilters} operators={operators} />
            <div className="flex items-center justify-between border-t border-slate-100 pt-3 text-sm text-slate-500">
              <span><b className="text-slate-900">{stations.length}</b> stations in view</span>
              {loading && <span className="text-emerald-600">Updating…</span>}
            </div>
            {error && <p className="text-sm text-red-600">{error}</p>}
          </div>
        </aside>
      )}

      {/* Station list */}
      <aside className="absolute bottom-4 right-4 top-24 z-20 hidden w-[360px] overflow-hidden rounded-2xl bg-white/95 shadow-xl shadow-slate-900/10 ring-1 ring-slate-900/5 backdrop-blur xl:block">
        <StationList stations={stations} selectedVehicleId={selectedVehicleId} loading={loading} onSelect={focusStation} origin={origin} fromUser={!!userLoc} />
      </aside>

      {/* Mobile / tablet bottom sheet */}
      <section
        className="absolute inset-x-0 bottom-0 z-20 flex flex-col rounded-t-3xl bg-white shadow-[0_-8px_30px_rgba(15,23,42,0.15)] transition-[height] duration-300 ease-out xl:hidden"
        style={{ height: SHEET_H[sheet] }}
      >
        <div
          className="shrink-0 cursor-pointer touch-none px-4 pb-1 pt-2.5"
          onClick={() => setSheet((c) => (c === 'peek' ? 'half' : 'peek'))}
          onTouchStart={(e) => { touchY.current = e.touches[0].clientY; }}
          onTouchEnd={(e) => {
            if (touchY.current == null) return;
            const dy = e.changedTouches[0].clientY - touchY.current;
            touchY.current = null;
            if (dy < -30) stepSheet(1);
            else if (dy > 30) stepSheet(-1);
          }}
        >
          <div className="mx-auto h-1.5 w-10 rounded-full bg-slate-300" />
        </div>
        <div className="flex shrink-0 items-center gap-3 overflow-x-auto px-4 pb-1 text-xs text-slate-600">
          {LEGEND.map((item) => (
            <span key={item.label} className="flex items-center gap-1.5 whitespace-nowrap">
              <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: item.color }} />
              {item.label}
            </span>
          ))}
        </div>
        <div
          className="min-h-0 flex-1 overflow-hidden"
          onClick={() => sheet === 'peek' && setSheet('half')}
        >
          <div className={sheet === 'peek' ? 'pointer-events-none h-full' : 'h-full'}>
            <StationList stations={stations} selectedVehicleId={selectedVehicleId} loading={loading} onSelect={focusStation} origin={origin} fromUser={!!userLoc} />
          </div>
        </div>
        <p className="shrink-0 border-t border-slate-100 py-1 text-center text-[10px] text-slate-400">
          © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer" className="underline">OpenStreetMap</a> contributors · <a href="https://openfreemap.org" target="_blank" rel="noopener noreferrer" className="underline">OpenFreeMap</a>
        </p>
      </section>

      {/* Locate me */}
      <button
        onClick={locateMe}
        disabled={locating}
        title="Find my location"
        aria-label="Find my location"
        style={{ bottom: sheet === 'peek' ? 'calc(13.5rem + 0.75rem)' : sheet === 'half' ? 'calc(50dvh + 0.75rem)' : undefined }}
        className={`absolute right-4 z-30 flex h-12 w-12 items-center justify-center rounded-full bg-emerald-600 text-white shadow-lg shadow-emerald-900/20 transition-[bottom] duration-300 hover:bg-emerald-700 disabled:opacity-60 xl:bottom-6 xl:right-[392px] xl:h-10 xl:w-10 xl:rounded-xl xl:bg-white xl:text-slate-700 xl:ring-1 xl:ring-slate-900/5 xl:hover:bg-white xl:hover:text-emerald-600 ${sheet === 'full' ? 'hidden xl:flex' : ''}`}
      >
        {locating ? (
          <span className="h-5 w-5 animate-spin rounded-full border-2 border-current border-t-transparent" />
        ) : (
          <svg className="h-6 w-6 xl:h-5 xl:w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="3" /><circle cx="12" cy="12" r="8" /><path d="M12 2v3M12 19v3M2 12h3M19 12h3" />
          </svg>
        )}
      </button>

      {/* Legend */}
      <div className="absolute bottom-4 left-14 z-20 hidden items-center gap-4 xl:flex rounded-full bg-white/90 px-4 py-2 text-xs text-slate-600 shadow-lg ring-1 ring-slate-900/5 backdrop-blur">
        {LEGEND.map((item) => (
          <span key={item.label} className="flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full ring-2 ring-white" style={{ backgroundColor: item.color }} />
            {item.label}
          </span>
        ))}
      </div>

      {toast && (
        <div className="absolute left-1/2 top-20 z-50 w-[calc(100vw-2rem)] max-w-md -translate-x-1/2 rounded-xl bg-slate-900 px-4 py-3 text-sm text-white shadow-xl">
          {toast}
        </div>
      )}
    </div>
  );
}

function renderPopupContent(station: Station): string {
  const connectors = station.evses?.flatMap((evse) => evse.connectors || []) || [];
  const maxPower = Math.max(...connectors.map((c) => c.max_electric_power_kw || 0), 0);
  const chip = (c: (typeof connectors)[number]) => {
    const dc = c.power_type === 'DC';
    if (!c.normalised_connector_type || c.normalised_connector_type.toLowerCase() === 'unknown') {
      return `<span class="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-500">Connector type not listed${
        c.max_electric_power_kw ? ` · ${c.max_electric_power_kw} kW` : ''
      }</span>`;
    }
    return `<span class="rounded-md px-2 py-0.5 text-xs font-medium ${dc ? 'bg-rose-50 text-rose-700' : 'bg-blue-50 text-blue-700'}">${escapeHtml(
      c.normalised_connector_type
    )}${c.max_electric_power_kw ? ` · ${c.max_electric_power_kw} kW` : ''}</span>`;
  };
  const place = [station.city, station.state].filter(Boolean).join(', ');

  return `
    <div class="p-4 min-w-[260px]">
      <h3 class="pr-5 text-base font-semibold leading-snug text-slate-900">${escapeHtml(station.name)}</h3>
      ${station.operator ? `<p class="mt-0.5 text-sm text-slate-500">${escapeHtml(station.operator.name)}</p>` : ''}
      ${station.address ? `<p class="mt-2 text-sm text-slate-600">${escapeHtml(station.address)}</p>` : ''}
      ${place ? `<p class="text-sm text-slate-500">${escapeHtml(place)}</p>` : ''}
      ${
        connectors.length
          ? `<div class="mt-3 flex flex-wrap gap-1.5">${connectors.slice(0, 8).map(chip).join('')}</div>`
          : `<p class="mt-3 text-sm italic text-slate-400">No connector details listed</p>`
      }
      <p class="mt-2 text-xs text-slate-500">${
        station.data_quality_status === 'LIVE_VERIFIED'
          ? '✓ Live status verified'
          : station.data_quality_status === 'REPORTED_UNAVAILABLE'
          ? '⚠ Reported unavailable'
          : station.data_quality_status === 'COMMUNITY_REPORTED_ISSUE'
          ? '⚠ Issue reported by users'
          : station.data_quality_status === 'STALE_DATA'
          ? '⚠ Data may be outdated'
          : 'Working status not verified'
      }</p>
      ${maxPower > 0 ? `<p class="mt-2 text-sm text-slate-600">Max power <b class="text-slate-900">${maxPower} kW</b></p>` : ''}
      <a href="https://www.google.com/maps/dir/?api=1&destination=${station.latitude},${station.longitude}"
         target="_blank" rel="noopener noreferrer"
         class="mt-4 block rounded-lg bg-emerald-600 px-3 py-2 text-center text-sm font-medium text-white hover:bg-emerald-700">
        Get directions
      </a>
    </div>`;
}

function escapeHtml(value: string): string {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function haversineDistance(lat1: number, lon1: number, lat2: number, lon2: number): number {
  const R = 6371;
  const dLat = ((lat2 - lat1) * Math.PI) / 180;
  const dLon = ((lon2 - lon1) * Math.PI) / 180;
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos((lat1 * Math.PI) / 180) * Math.cos((lat2 * Math.PI) / 180) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}
