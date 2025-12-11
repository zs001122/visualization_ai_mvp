import { useEffect, useRef } from 'react';
import embed from 'vega-embed';

interface ChartDisplayProps {
  spec: any;
}

export default function ChartDisplay({ spec }: ChartDisplayProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (spec && containerRef.current) {
      embed(containerRef.current, spec, {
        actions: {
          export: true,
          source: false,
          compiled: false,
          editor: false
        },
        // theme: 'light', // Default theme is light
        renderer: 'svg'
      }).catch(console.error);
    }
  }, [spec]);

  if (!spec) {
    return (
      <div className="flex h-full w-full items-center justify-center rounded-lg border border-dashed border-border bg-muted/30 p-12 text-muted-foreground">
        <div className="text-center">
          <p className="text-lg font-medium">No Chart Generated Yet</p>
          <p className="text-sm">Enter a query to generate a visualization</p>
        </div>
      </div>
    );
  }

  return (
    <div className="relative h-full w-full overflow-hidden rounded-lg border border-border bg-card p-6 shadow-sm">
      <div ref={containerRef} className="h-full w-full" />
    </div>
  );
}
