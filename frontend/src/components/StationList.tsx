'use client';

import { Station } from '@/types/api';

interface StationListProps {
  stations: Station[];
  selectedVehicleId: number | null;
  loading: boolean;
  onSelect?: (station: Station) => void;
  origin?: { lat: number; lon: number };
  fromUser?: boolean;
}

function distKm(lat1: number, lon1: number, lat2: number, lon2: number) {
  const r = Math.PI / 180;
  const a = Math.sin(((lat2 - lat1) * r) / 2) ** 2 + Math.cos(lat1 * r) * Math.cos(lat2 * r) * Math.sin(((lon2 - lon1) * r) / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(a));
}

const fmtDist = (km: number) => (km < 1 ? `${Math.round(km * 10) * 100} m` : `${km.toFixed(km < 10 ? 1 : 0)} km`);

const MAX_RENDERED = 100;

export default function StationList({ stations, selectedVehicleId, loading, onSelect, origin, fromUser }: StationListProps) {
  const sorted = stations
    .map((s) => ({ s, d: origin ? distKm(origin.lat, origin.lon, s.latitude, s.longitude) : undefined }))
    .sort((a, b) => {
      if (a.s.is_compatible && !b.s.is_compatible) return -1;
      if (!a.s.is_compatible && b.s.is_compatible) return 1;
      return (a.d ?? 0) - (b.d ?? 0) || a.s.name.localeCompare(b.s.name);
    })
    .slice(0, MAX_RENDERED);

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center justify-between border-b border-slate-100 px-4 py-3">
        <h2 className="text-base font-semibold text-slate-900">
          {fromUser ? 'Nearest to you' : 'Near map centre'} <span className="font-normal text-slate-400">· {stations.length}</span>
        </h2>
        {selectedVehicleId && (
          <span className="rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700">
            Compatible only
          </span>
        )}
      </div>

      <div className="flex-1 overflow-y-auto p-3">
        {loading && stations.length === 0 ? (
          <div className="space-y-3">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="animate-pulse rounded-xl border border-slate-100 p-3">
                <div className="mb-2 h-4 w-3/4 rounded bg-slate-100" />
                <div className="mb-2 h-3 w-1/2 rounded bg-slate-100" />
                <div className="h-3 w-full rounded bg-slate-100" />
              </div>
            ))}
          </div>
        ) : stations.length === 0 ? (
          <div className="px-6 py-12 text-center text-slate-500">
            <p className="text-base font-medium text-slate-700">No stations here</p>
            <p className="mt-1 text-sm">Try zooming out or clearing filters.</p>
          </div>
        ) : (
          <div className="space-y-2">
            {sorted.map(({ s, d }) => (
              <StationCard key={s.id} station={s} onSelect={onSelect} distance={d} />
            ))}
            {stations.length > MAX_RENDERED && (
              <p className="py-2 text-center text-xs text-slate-400">
                Showing {MAX_RENDERED} of {stations.length}. Zoom in to see more.
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

function StationCard({ station, onSelect, distance }: { station: Station; onSelect?: (s: Station) => void; distance?: number }) {
  const connectors = station.evses?.flatMap((evse) => evse.connectors || []) || [];
  const dc = connectors.filter((c) => c.power_type === 'DC');
  const ac = connectors.filter((c) => c.power_type === 'AC');
  const maxPower = Math.max(...connectors.map((c) => c.max_electric_power_kw || 0), 0);
  const hasCompat = station.is_compatible != null;
  const place = [station.city, station.state].filter(Boolean).join(', ');

  const accent = dc.length && ac.length ? 'bg-violet-500' : dc.length ? 'bg-rose-500' : ac.length ? 'bg-blue-500' : 'bg-slate-300';

  // Only surface status when it carries information
  const status = station.data_quality_status;
  const statusBadge =
    status === 'LIVE_VERIFIED'
      ? { text: 'Verified', cls: 'bg-emerald-50 text-emerald-700' }
      : status === 'REPORTED_UNAVAILABLE'
      ? { text: 'Unavailable', cls: 'bg-red-50 text-red-700' }
      : status === 'COMMUNITY_REPORTED_ISSUE'
      ? { text: 'Issue reported', cls: 'bg-orange-50 text-orange-700' }
      : status === 'STALE_DATA'
      ? { text: 'Stale data', cls: 'bg-amber-50 text-amber-700' }
      : null;

  return (
    <div
      role="button"
      tabIndex={0}
      onClick={() => onSelect?.(station)}
      onKeyDown={(e) => e.key === 'Enter' && onSelect?.(station)}
      className="group relative cursor-pointer overflow-hidden rounded-xl border border-slate-100 bg-white p-3 pl-4 transition hover:border-emerald-200 hover:shadow-md"
    >
      <span className={`absolute inset-y-0 left-0 w-1 ${accent}`} />
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <h3 className="truncate text-sm font-semibold text-slate-900">{station.name}</h3>
          <p className="truncate text-xs text-slate-500">
            {[distance != null ? fmtDist(distance) : null, station.operator?.name, place].filter(Boolean).join(' · ') || 'Location only'}
          </p>
        </div>
        {maxPower > 0 && (
          <span className="shrink-0 rounded-lg bg-slate-900 px-2 py-0.5 text-xs font-semibold text-white">{maxPower} kW</span>
        )}
      </div>

      <div className="mt-2 flex flex-wrap items-center gap-1">
        {dc.slice(0, 3).map((c, i) => (
          <span key={`d${i}`} className="rounded-md bg-rose-50 px-1.5 py-0.5 text-[11px] font-medium text-rose-700">
            {c.normalised_connector_type}
          </span>
        ))}
        {ac.slice(0, 2).map((c, i) => (
          <span key={`a${i}`} className="rounded-md bg-blue-50 px-1.5 py-0.5 text-[11px] font-medium text-blue-700">
            {c.normalised_connector_type}
          </span>
        ))}
        {connectors.length === 0 && <span className="text-[11px] italic text-slate-400">Connector info not listed</span>}
        {hasCompat && (
          <span
            className={`rounded-md px-1.5 py-0.5 text-[11px] font-medium ${
              station.is_compatible ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'
            }`}
          >
            {station.is_compatible ? '✓ Compatible' : '✗ Incompatible'}
          </span>
        )}
        {statusBadge && (
          <span className={`rounded-md px-1.5 py-0.5 text-[11px] font-medium ${statusBadge.cls}`}>{statusBadge.text}</span>
        )}
      </div>

      <div className="mt-2 flex items-center justify-between">
        {station.compatibility_reason ? (
          <p className="truncate text-[11px] italic text-slate-500">{station.compatibility_reason}</p>
        ) : (
          <span />
        )}
        <a
          href={`https://www.google.com/maps/dir/?api=1&destination=${station.latitude},${station.longitude}`}
          target="_blank"
          rel="noopener noreferrer"
          onClick={(e) => e.stopPropagation()}
          className="shrink-0 text-xs font-medium text-emerald-600 hover:text-emerald-700"
        >
          Directions →
        </a>
      </div>
    </div>
  );
}
