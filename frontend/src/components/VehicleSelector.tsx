'use client';

interface VehicleSelectorProps {
  vehicles: Array<{ id: number; manufacturer: string; model: string; variant?: string }>;
  selectedVehicleId: number | null;
  onSelect: (vehicleId: number | null) => void;
}

export default function VehicleSelector({ vehicles, selectedVehicleId, onSelect }: VehicleSelectorProps) {
  const groupedVehicles = vehicles.reduce((acc, vehicle) => {
    const key = `${vehicle.manufacturer} ${vehicle.model}`;
    if (!acc[key]) {
      acc[key] = [];
    }
    acc[key].push(vehicle);
    return acc;
  }, {} as Record<string, typeof vehicles>);

  return (
    <div className="space-y-3 p-4 bg-gray-50 rounded-lg border border-gray-200">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Your Vehicle</h2>
        {selectedVehicleId && (
          <button
            onClick={() => onSelect(null)}
            className="text-sm text-primary-600 hover:text-primary-700 font-medium"
          >
            Clear
          </button>
        )}
      </div>

      <p className="text-sm text-gray-600">
        Select your EV to see compatible charging stations
      </p>

      {vehicles.length === 0 ? (
        <div className="text-center py-4 text-gray-500">
          <p className="text-sm">No vehicle data available</p>
          <p className="text-xs mt-1">Add vehicles via API to enable compatibility matching</p>
        </div>
      ) : (
        <div className="space-y-2 max-h-60 overflow-y-auto">
          {Object.entries(groupedVehicles).map(([modelKey, variants]) => (
            <div key={modelKey} className="space-y-1">
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wide px-1">
                {modelKey}
              </p>
              {variants.map((vehicle) => (
                <button
                  key={vehicle.id}
                  onClick={() => onSelect(vehicle.id)}
                  className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-all ${
                    selectedVehicleId === vehicle.id
                      ? 'bg-primary-100 text-primary-900 border border-primary-300'
                      : 'text-gray-700 hover:bg-gray-100'
                  }`}
                >
                  <div className="font-medium">
                    {vehicle.variant ? `${vehicle.variant}` : 'Standard'}
                    {vehicle.model_year && ` (${vehicle.model_year})`}
                  </div>
                  <div className="text-xs text-gray-500 mt-0.5 flex gap-3">
                    {vehicle.ac_connector && (
                      <span className="flex items-center gap-1">
                        <span className="w-1.5 h-1.5 rounded-full bg-blue-500"></span>
                        AC: {vehicle.ac_connector} {vehicle.ac_max_power_kw ? `@ ${vehicle.ac_max_power_kw}kW` : ''}
                      </span>
                    )}
                    {vehicle.dc_connector && (
                      <span className="flex items-center gap-1">
                        <span className="w-1.5 h-1.5 rounded-full bg-red-500"></span>
                        DC: {vehicle.dc_connector} {vehicle.dc_max_power_kw ? `@ ${vehicle.dc_max_power_kw}kW` : ''}
                      </span>
                    )}
                  </div>
                </button>
              ))}
            </div>
          ))}
        </div>
      )}

      {selectedVehicleId && (
        <div className="mt-3 p-3 bg-primary-50 rounded-lg border border-primary-200">
          <p className="text-sm text-primary-800">
            <strong>Compatibility filtering active</strong> - Only stations matching your vehicle's
            connector types and power requirements will be shown.
          </p>
        </div>
      )}
    </div>
  );
}