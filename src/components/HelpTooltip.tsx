import { HelpCircle } from 'lucide-react';
import { useState } from 'react';

interface HelpTooltipProps {
  label: string;
  className?: string;
}

export default function HelpTooltip({ label, className = '' }: HelpTooltipProps) {
  const [open, setOpen] = useState(false);

  return (
    <span className={`relative inline-flex items-center ${className}`}>
      <span
        role="button"
        tabIndex={0}
        aria-label={label}
        onMouseEnter={() => setOpen(true)}
        onMouseLeave={() => setOpen(false)}
        onFocus={() => setOpen(true)}
        onBlur={() => setOpen(false)}
        className="inline-flex h-4 w-4 items-center justify-center rounded-full border border-slate-600/70 text-slate-400 hover:text-cyan-300 hover:border-cyan-500/60 transition-colors"
      >
        <HelpCircle size={12} />
      </span>
      {open && (
        <span className="absolute left-1/2 top-full z-30 mt-2 w-60 -translate-x-1/2 rounded-lg border border-slate-600/70 bg-slate-900 px-2.5 py-2 text-[11px] leading-relaxed text-slate-200 shadow-xl">
          {label}
        </span>
      )}
    </span>
  );
}
