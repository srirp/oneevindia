// Brand badges for map pins. These are colour + initials monograms, not official logos.
export interface Brand {
  key: string;
  label: string; // 1-2 characters shown in the badge
  color: string;
  match: RegExp;
}

export const BRANDS: Brand[] = [
  { key: 'tata', label: 'TP', color: '#0b5cab', match: /tata/i },
  { key: 'statiq', label: 'St', color: '#f97316', match: /statiq/i },
  { key: 'chargezone', label: 'CZ', color: '#16a34a', match: /charge\s?zone|^kz_/i },
  { key: 'jiobp', label: 'JB', color: '#0ea5e9', match: /jio|bp pulse/i },
  { key: 'bolt', label: 'Bo', color: '#facc15', match: /bolt/i },
  { key: 'ather', label: 'At', color: '#334155', match: /ather/i },
  { key: 'bescom', label: 'BE', color: '#b91c1c', match: /bescom/i },
  { key: 'adani', label: 'Ad', color: '#0d9488', match: /adani/i },
  { key: 'ionage', label: 'Io', color: '#7c3aed', match: /ionage/i },
  { key: 'glida', label: 'Gl', color: '#db2777', match: /glida/i },
  { key: 'evre', label: 'EV', color: '#65a30d', match: /^evre/i },
  { key: 'zeon', label: 'Ze', color: '#0891b2', match: /zeon/i },
  { key: 'lion', label: 'Li', color: '#ca8a04', match: /lion\s?charge/i },
  { key: 'relux', label: 'Re', color: '#e11d48', match: /relux/i },
  { key: 'nikol', label: 'Ni', color: '#4f46e5', match: /nikol/i },
  { key: 'exicom', label: 'Ex', color: '#ea580c', match: /exicom|exiom/i },
  { key: 'ola', label: 'Ol', color: '#111827', match: /\bola\b/i },
  { key: 'shell', label: 'Sh', color: '#eab308', match: /shell/i },
  { key: 'hpcl', label: 'HP', color: '#1d4ed8', match: /hpcl|hindustan petroleum/i },
  { key: 'iocl', label: 'IO', color: '#ea580c', match: /iocl|indian oil/i },
  { key: 'bpcl', label: 'BP', color: '#15803d', match: /bpcl|bharat petroleum|edrive/i },
  { key: 'mahindra', label: 'Mh', color: '#dc2626', match: /mahindra/i },
  { key: 'kseb', label: 'KS', color: '#0369a1', match: /kseb|kerala state electricity/i },
  { key: 'tesla', label: 'Te', color: '#dc2626', match: /tesla/i },
  { key: 'honda', label: 'Ho', color: '#be123c', match: /honda/i },
  { key: 'hyundai', label: 'Hy', color: '#1e3a8a', match: /hyundai/i },
  { key: 'efill', label: 'EF', color: '#059669', match: /e-?fill|^efi$/i },
  { key: 'electriva', label: 'El', color: '#9333ea', match: /electriva/i },
  { key: 'kurrent', label: 'Ku', color: '#0f766e', match: /kurrent/i },
  { key: 'chargemod', label: 'CM', color: '#2563eb', match: /charge\s?mod/i },
  { key: 'goec', label: 'GO', color: '#84cc16', match: /go ?ec|goego/i },
  { key: 'ecoplug', label: 'Ec', color: '#22c55e', match: /ecoplug/i },
];

export const brandFor = (operatorName?: string | null): Brand | undefined =>
  operatorName ? BRANDS.find((b) => b.match.test(operatorName)) : undefined;

export const brandByKey = (key: string) => BRANDS.find((b) => b.key === key);

const CATEGORY_RING: Record<string, string> = {
  DC: '#f43f5e',
  AC: '#3b82f6',
  MIXED: '#8b5cf6',
  UNKNOWN: '#94a3b8',
};

// Draws a pin image: coloured disc with initials, ringed in the charging-type colour.
export function drawBadge(brandKey: string, category: string): ImageData {
  const brand = brandByKey(brandKey);
  const px = 2;
  const size = 32 * px;
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d')!;
  const mid = size / 2;

  g.shadowColor = 'rgba(15,23,42,0.35)';
  g.shadowBlur = 4 * px;
  g.fillStyle = '#fff';
  g.beginPath();
  g.arc(mid, mid, 14 * px, 0, Math.PI * 2);
  g.fill();
  g.shadowColor = 'transparent';

  g.fillStyle = CATEGORY_RING[category] ?? CATEGORY_RING.UNKNOWN;
  g.beginPath();
  g.arc(mid, mid, 13 * px, 0, Math.PI * 2);
  g.fill();

  g.fillStyle = brand?.color ?? '#475569';
  g.beginPath();
  g.arc(mid, mid, 10 * px, 0, Math.PI * 2);
  g.fill();

  g.fillStyle = brand?.color === '#facc15' || brand?.color === '#eab308' ? '#1e293b' : '#fff';
  if (brand) {
    g.font = `700 ${11 * px}px Inter, system-ui, sans-serif`;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(brand.label, mid, mid + px * 0.5);
  } else {
    // generic lightning bolt
    g.beginPath();
    g.moveTo(mid + 1.5 * px, mid - 7 * px);
    g.lineTo(mid - 4 * px, mid + 1 * px);
    g.lineTo(mid - 0.5 * px, mid + 1 * px);
    g.lineTo(mid - 1.5 * px, mid + 7 * px);
    g.lineTo(mid + 4 * px, mid - 1 * px);
    g.lineTo(mid + 0.5 * px, mid - 1 * px);
    g.closePath();
    g.fill();
  }
  return g.getImageData(0, 0, size, size);
}
