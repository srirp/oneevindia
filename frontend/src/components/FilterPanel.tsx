'use client';

import { Operator } from '@/types/api';

interface FilterPanelProps {
  filters: {
    connectorType: string;
    powerType: string;
    minPowerKw: string;
    operatorId: string;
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
  { value: '', label: 'All Types' },
  { value: 'DC', label: 'DC Fast Charging' },
  { value: 'AC', label: 'AC Charging' },
];

const MIN_POWER_OPTIONS = [
  { value: '', label: 'Any Power' },
  { value: '3.3', label: '≥ 3.3 kW' },
  { value: '7.4', label: '≥ 7.4 kW' },
  { value: '11', label: '≥ 11 kW' },
  { value: '22', label: '≥ 22 kW' },
  { value: '50', label: '≥ 50 kW (Fast)' },
  { value: '100', label: '≥ 100 kW (Rapid)' },
  { value: '150', label: '≥ 150 kW (Ultra-Rapid)' },
];

export default function FilterPanel({ filters, onChange, operators }: FilterPanelProps) {
  return (
    <div className="space-y-5">
      {/* Connector Type Filter */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Connector Type
        </label>
        <select
          value={filters.connectorType}
          onChange={(e) => onChange({ ...filters, connectorType: e.target.value })}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 text-sm bg-white"
        >
          <option value="">All Connectors</option>
          {CONNECTOR_TYPES.map((type) => (
            <option key={type} value={type}>{type}</option>
          ))}
        </select>
      </div>

      {/* Power Type Filter */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Charging Type
        </label>
        <select
          value={filters.powerType}
          onChange={(e) => onChange({ ...filters, powerType: e.target.value })}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 text-sm bg-white"
        >
          {POWER_TYPES.map((type) => (
            <option key={type.value} value={type.value}>{type.label}</option>
          ))}
        </select>
      </div>

      {/* Minimum Power Filter */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Minimum Power
        </label>
        <select
          value={filters.minPowerKw}
          onChange={(e) => onChange({ ...filters, minPowerKw: e.target.value })}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 text-sm bg-white"
        >
          {MIN_POWER_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>{opt.label}</option>
          ))}
        </select>
      </div>

      {/* Operator Filter */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Operator
        </label>
        <select
          value={filters.operatorId}
          onChange={(e) => onChange({ ...filters, operatorId: e.target.value })}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 text-sm bg-white"
        >
          <option value="">All Operators</option>
          {operators.map((op) => (
            <option key={op.id} value={op.id.toString()}>{op.name}</option>
          ))}
        </select>
      </div>

      {/* Clear Filters Button */}
      {Object.values(filters).some(v => v !== '') && (
        <button
          onClick={() => onChange({
            connectorType: '',
            powerType: '',
            minPowerKw: '',
            operatorId: '',
          })}
          className="w-full text-sm text-primary-600 hover:text-primary-700 font-medium"
        >
          Clear all filters
        </button>
      )}
    </div>
  );
}