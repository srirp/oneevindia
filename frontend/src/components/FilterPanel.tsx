'use client';

import { Operator } from '@/types/api';

interface FilterPanelProps {
  filters: {
    connectorType: string;
    powerType: string;
    minPowerKw: string;
    operatorId: string;
    availableOnly: boolean;
  };
  onChange: (filters: FilterPanelProps['filters']) => void;
  operators: Operator[];
}

const CONNECTOR_TYPES = [
  'CCS2',
  'CHAdeMO',
  'Type 2',
  'Bharat DC-001',
  'Bharat AC-001',
  'Type 1',
  'GB/T',
  'Light EV AC',
  'Light EV DC',
];

const POWER_TYPES = [
  { value: '', label: 'All' },
  { value: 'DC', label: 'DC fast' },
  { value: 'AC', label: 'AC' },
];

const MIN_POWER_OPTIONS = [
  { value: '', label: 'Any power' },
  { value: '3.3', label: '≥ 3.3 kW' },
  { value: '7.4', label: '≥ 7.4 kW' },
  { value: '11', label: '≥ 11 kW' },
  { value: '22', label: '≥ 22 kW' },
  { value: '50', label: '≥ 50 kW (Fast)' },
  { value: '100', label: '≥ 100 kW (Rapid)' },
  { value: '150', label: '≥ 150 kW (Ultra-rapid)' },
];

const selectCls =
  'w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-800 outline-none transition focus:border-emerald-500 focus:bg-white focus:ring-2 focus:ring-emerald-500/20';
const labelCls = 'mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500';

export default function FilterPanel({ filters, onChange, operators }: FilterPanelProps) {
  const hasFilters = Object.values(filters).some((v) => v !== '' && v !== false);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-slate-900">Filters</h2>
        {hasFilters && (
          <button
            onClick={() => onChange({ connectorType: '', powerType: '', minPowerKw: '', operatorId: '', availableOnly: false })}
            className="text-xs font-medium text-emerald-600 hover:text-emerald-700"
          >
            Clear all
          </button>
        )}
      </div>

      <label className="flex cursor-pointer items-start gap-3 rounded-xl bg-emerald-50 p-3 ring-1 ring-emerald-100">
        <input
          type="checkbox"
          checked={filters.availableOnly}
          onChange={(e) => onChange({ ...filters, availableOnly: e.target.checked })}
          className="mt-0.5 h-4 w-4 accent-emerald-600"
        />
        <span>
          <span className="block text-sm font-semibold text-slate-900">Available only</span>
          <span className="block text-xs text-slate-500">Hides only stations reported broken, unavailable or stale. Stations with unverified status still show.</span>
        </span>
      </label>

      <div>
        <span className={labelCls}>Charging type</span>
        <div className="grid grid-cols-3 gap-1 rounded-xl bg-slate-100 p-1">
          {POWER_TYPES.map((t) => (
            <button
              key={t.value}
              onClick={() => onChange({ ...filters, powerType: t.value })}
              className={`rounded-lg py-1.5 text-sm font-medium transition ${
                filters.powerType === t.value ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-500 hover:text-slate-700'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className={labelCls}>Connector</label>
        <select
          value={filters.connectorType}
          onChange={(e) => onChange({ ...filters, connectorType: e.target.value })}
          className={selectCls}
        >
          <option value="">All connectors</option>
          {CONNECTOR_TYPES.map((type) => (
            <option key={type} value={type}>{type}</option>
          ))}
        </select>
      </div>

      <div>
        <label className={labelCls}>Minimum power</label>
        <select
          value={filters.minPowerKw}
          onChange={(e) => onChange({ ...filters, minPowerKw: e.target.value })}
          className={selectCls}
        >
          {MIN_POWER_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>{opt.label}</option>
          ))}
        </select>
      </div>

      <div>
        <label className={labelCls}>Operator</label>
        <select
          value={filters.operatorId}
          onChange={(e) => onChange({ ...filters, operatorId: e.target.value })}
          className={selectCls}
        >
          <option value="">All operators</option>
          {operators.map((op) => (
            <option key={op.id} value={op.id.toString()}>{op.name}</option>
          ))}
        </select>
      </div>
    </div>
  );
}
