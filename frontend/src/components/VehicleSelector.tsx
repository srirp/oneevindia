'use client';

import { Vehicle } from '@/types/api';

interface VehicleSelectorProps {
  vehicles: Vehicle[];
  selectedVehicleId: number | null;
  onSelect: (vehicleId: number | null) => void;
}

export default function VehicleSelector({ vehicles, selectedVehicleId, onSelect }: VehicleSelectorProps) {
  const label = (v: Vehicle) =>
    `${v.manufacturer} ${v.model}${v.variant ? ` ${v.variant}` : ''}${v.model_year ? ` (${v.model_year})` : ''}`;

  const selected = vehicles.find((v) => v.id === selectedVehicleId);

  const grouped = vehicles.reduce((acc, v) => {
    (acc[v.manufacturer] ||= []).push(v);
    return acc;
  }, {} as Record<string, Vehicle[]>);

  return (
    <div className="space-y-3 rounded-2xl bg-gradient-to-br from-emerald-50 to-teal-50 p-4 ring-1 ring-emerald-100">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-slate-900">Your vehicle</h2>
        {selectedVehicleId && (
          <button onClick={() => onSelect(null)} className="text-xs font-medium text-emerald-700 hover:text-emerald-800">
            Clear
          </button>
        )}
      </div>

      {vehicles.length === 0 ? (
        <p className="text-sm text-slate-500">No vehicle data available.</p>
      ) : (
        <select
          value={selectedVehicleId ?? ''}
          onChange={(e) => onSelect(e.target.value ? Number(e.target.value) : null)}
          className="w-full rounded-xl border border-emerald-200 bg-white px-3 py-2 text-sm text-slate-800 outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-500/20"
        >
          <option value="">Select your EV…</option>
          {Object.entries(grouped).map(([maker, list]) => (
            <optgroup key={maker} label={maker}>
              {list.map((v) => (
                <option key={v.id} value={v.id}>{label(v)}</option>
              ))}
            </optgroup>
          ))}
        </select>
      )}

      {selected ? (
        <div className="flex flex-wrap gap-1.5 text-xs">
          {selected.ac_connector && (
            <span className="rounded-md bg-blue-100 px-2 py-0.5 font-medium text-blue-700">
              AC {selected.ac_connector}{selected.ac_max_power_kw ? ` · ${selected.ac_max_power_kw} kW` : ''}
            </span>
          )}
          {selected.dc_connector && (
            <span className="rounded-md bg-rose-100 px-2 py-0.5 font-medium text-rose-700">
              DC {selected.dc_connector}{selected.dc_max_power_kw ? ` · ${selected.dc_max_power_kw} kW` : ''}
            </span>
          )}
          <span className="w-full text-slate-500">Showing only stations that fit your vehicle.</span>
        </div>
      ) : (
        <p className="text-xs text-slate-500">Pick your EV to see only compatible chargers.</p>
      )}
    </div>
  );
}
