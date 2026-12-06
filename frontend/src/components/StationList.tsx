'use client';

import { Station } from '@/types/api';
import { formatDistanceToNow } from 'date-fns';

interface StationListProps {
  stations: Station[];
  selectedVehicleId: number | null;
  loading: boolean;
}

export default function StationList({ stations, selectedVehicleId, loading }: StationListProps) {
  if (loading) {
    return (
      <div className="p-4 space-y-3">
        {[...Array(5)].map((_, i) => (
          <div key={i} className="animate-pulse">
            <div className="h-4 bg-gray-200 rounded w-3/4 mb-1"></div>
            <div className="h-3 bg-gray-200 rounded w-1/2"></div>
            <div className="h-3 bg-gray-200 rounded w-full mt-2"></div>
          </div>
        ))}
      </div>
    );
  }

  if (stations.length === 0) {
    return (
      <div className="p-8 text-center text-gray-500">
        <svg className="w-12 h-12 mx-auto text-gray-300 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M17.657 18.657A8 8 0 016.343 7.343M11 4v12m-7 0h14m0 0l-3-3m3 3l3-3" />
        </svg>
        <p className="text-lg font-medium">No stations found</p>
        <p className="text-sm mt-1">Try adjusting your filters or zoom out on the map</p>
      </div>
    );
  }

  // Sort: compatible first, then by distance (if we had it), then by name
  const sortedStations = [...stations].sort((a, b) => {
    if (a.is_compatible && !b.is_compatible) return -1;
    if (!a.is_compatible && b.is_compatible) return 1;
    return a.name.localeCompare(b.name);
  });

  return (
    <div className="p-4 space-y-3 max-h-[calc(100vh-4rem)] overflow-y-auto">
      <div className="flex items-center justify-between border-b border-gray-200 pb-3">
        <h2 className="text-lg font-semibold text-gray-900">
          Stations ({stations.length})
        </h2>
        {selectedVehicleId && (
          <span className="text-xs px-2 py-1 bg-primary-50 text-primary-700 rounded-full">
            Showing compatible
          </span>
        )}
      </div>

      <div className="space-y-2">
        {sortedStations.map((station) => (
          <StationCard key={station.id} station={station} />
        ))}
      </div>
    </div>
  );
}

function StationCard({ station }: { station: Station }) {
  const connectors = station.evses?.flatMap(evse => evse.connectors || []) || [];
  const dcConnectors = connectors.filter(c => c.power_type === 'DC');
  const acConnectors = connectors.filter(c => c.power_type === 'AC');
  const maxPower = Math.max(...connectors.map(c => c.max_electric_power_kw || 0), 0);

  const hasCompatibilityInfo = station.is_compatible !== undefined;
  const isCompatible = station.is_compatible === true;

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'LIVE_VERIFIED': return 'bg-green-100 text-green-800';
      case 'REPORTED_UNAVAILABLE': return 'bg-red-100 text-red-800';
      case 'COMMUNITY_REPORTED_ISSUE': return 'bg-orange-100 text-orange-800';
      case 'STALE_DATA': return 'bg-yellow-100 text-yellow-800';
      default: return 'bg-gray-100 text-gray-700';
    }
  };

  const getStatusLabel = (status: string) => {
    return status.replace('_', ' ');
  };

  return (
    <div className={`p-3 rounded-lg border transition-all ${isCompatible ? 'border-primary-200 bg-primary-50' : 'border-gray-100 hover:border-gray-200'}`}>
      <div className="flex items-start justify-between gap-2">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-1">
            <h3 className="font-medium text-gray-900 truncate">{station.name}</h3>
            {hasCompatibilityInfo && (
              <span className={`px-1.5 py-0.5 text-xs rounded-full ${
                isCompatible ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
              }`}>
                {isCompatible ? '✓ Compatible' : '✗ Incompatible'}
              </span>
            )}
            <span className={`px-1.5 py-0.5 text-xs rounded-full ${getStatusColor(station.data_quality_status)}`}>
              {getStatusLabel(station.data_quality_status)}
            </span>
          </div>

          {station.operator && (
            <p className="text-sm text-gray-500 mb-1">{station.operator.name}</p>
          )}

          {(station.city || station.state) && (
            <p className="text-sm text-gray-500 mb-1">
              {station.city || ''} {station.city && station.state ? '·' : ''} {station.state || ''}
            </p>
          )}

          {station.compatibility_reason && (
            <p className="text-xs text-gray-600 mb-2 italic">{station.compatibility_reason}</p>
          )}

          {/* Connector Summary */}
          <div className="flex flex-wrap gap-1 mb-2">
            {dcConnectors.slice(0, 3).map((c, i) => (
              <span key={i} className="px-2 py-0.5 text-xs bg-red-50 text-red-700 rounded">
                {c.normalised_connector_type} {c.max_electric_power_kw ? `@ ${c.max_electric_power_kw}kW` : ''}
              </span>
            ))}
            {dcConnectors.length > 3 && (
              <span className="px-2 py-0.5 text-xs bg-red-50 text-red-700 rounded">
                +{dcConnectors.length - 3} more DC
              </span>
            )}
            {acConnectors.slice(0, 2).map((c, i) => (
              <span key={i} className="px-2 py-0.5 text-xs bg-blue-50 text-blue-700 rounded">
                {c.normalised_connector_type} {c.max_electric_power_kw ? `@ ${c.max_electric_power_kw}kW` : ''}
              </span>
            ))}
            {acConnectors.length > 2 && (
              <span className="px-2 py-0.5 text-xs bg-blue-50 text-blue-700 rounded">
                +{acConnectors.length - 2} more AC
              </span)
            )}
          </div>

          {maxPower > 0 && (
            <p className="text-sm text-gray-600 mb-2">
              <span className="font-medium">Max:</span> {maxPower} kW
            </p>
          )}
        </div>

        <button
          className="flex-shrink-0 px-3 py-1.5 text-sm bg-primary-600 text-white rounded hover:bg-primary-700 transition whitespace-nowrap"
          onClick={() => window.open(
            `https://www.google.com/maps/dir/?api=1&destination=${station.latitude},${station.longitude}`,
            '_blank'
          )}
        >
          Directions
        </button>
      </div>
    </div>
  );
}