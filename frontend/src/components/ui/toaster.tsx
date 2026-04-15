'use client';

import { useToast } from '@/hooks/useToast';
import { cn } from '@/lib/utils';
import { X, CheckCircle, AlertCircle, Info } from 'lucide-react';

const icons = {
  success: <CheckCircle className="h-5 w-5 text-green-500" />,
  error: <AlertCircle className="h-5 w-5 text-destructive" />,
  info: <Info className="h-5 w-5 text-primary" />,
};

export function Toaster() {
  const { queue, toast } = useToast();

  if (!queue.length) return null;

  return (
    <div className="fixed bottom-4 right-4 z-50 flex flex-col gap-2">
      {queue.map((t) => (
        <div
          key={t.id}
          className={cn(
            'flex items-start gap-3 rounded-lg border bg-background p-4 shadow-lg min-w-[300px] max-w-[420px]',
            'animate-in slide-in-from-right-full fade-in duration-300'
          )}
        >
          {icons[t.type]}
          <p className="flex-1 text-sm">{t.message}</p>
          <button
            onClick={() => toast(t.message, t.type)}
            className="opacity-50 hover:opacity-100"
            aria-label="Закрыть"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      ))}
    </div>
  );
}
