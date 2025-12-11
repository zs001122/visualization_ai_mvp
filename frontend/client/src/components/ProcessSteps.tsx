import { CheckCircle2, Circle, Loader2, XCircle } from 'lucide-react';
import { cn } from '@/lib/utils';

export interface Step {
  name: string;
  status: 'pending' | 'processing' | 'success' | 'failed';
  description?: string;
  result?: any; // 详细结果数据
}

interface ProcessStepsProps {
  steps: Step[];
}

export default function ProcessSteps({ steps }: ProcessStepsProps) {
  return (
    <div className="w-full space-y-4 rounded-lg border border-border bg-card p-6 shadow-sm">
      <h3 className="text-lg font-semibold tracking-tight">Processing Pipeline</h3>
      <div className="relative space-y-6 pl-2">
        {/* Vertical Line */}
        <div className="absolute left-[15px] top-2 h-[calc(100%-16px)] w-[2px] bg-muted" />

        {steps.map((step, index) => (
          <div key={index} className="relative flex items-start gap-4">
            {/* Icon */}
            <div className="relative z-10 flex h-8 w-8 items-center justify-center rounded-full bg-background ring-4 ring-background">
              {step.status === 'success' && (
                <CheckCircle2 className="h-6 w-6 text-primary" />
              )}
              {step.status === 'processing' && (
                <Loader2 className="h-6 w-6 animate-spin text-primary" />
              )}
              {step.status === 'failed' && (
                <XCircle className="h-6 w-6 text-destructive" />
              )}
              {step.status === 'pending' && (
                <Circle className="h-6 w-6 text-muted-foreground" />
              )}
            </div>

            {/* Content */}
            <div className="flex-1 pt-1">
              <div className="flex items-center justify-between">
                <p className={cn(
                  "font-medium leading-none",
                  step.status === 'pending' && "text-muted-foreground",
                  step.status === 'processing' && "text-primary",
                  step.status === 'success' && "text-foreground",
                  step.status === 'failed' && "text-destructive"
                )}>
                  {step.name}
                </p>
                {step.status === 'processing' && (
                  <span className="text-xs text-muted-foreground animate-pulse">Processing...</span>
                )}
              </div>
              {step.description && (
                <p className="mt-1 text-sm text-muted-foreground">
                  {step.description}
                </p>
              )}
              
              {/* 显示详细结果 */}
              {step.result && step.status === 'success' && (
                <div className="mt-2 rounded-md bg-muted/50 p-2 text-xs">
                  {/* 需求分析结果 */}
                  {step.name === 'Requirement Analysis' && step.result.intent && (
                    <div className="space-y-1">
                      <div><span className="font-medium">Intent:</span> <span className="text-primary">{step.result.intent}</span></div>
                      {step.result.entities && step.result.entities.length > 0 && (
                        <div><span className="font-medium">Entities:</span> {step.result.entities.join(', ')}</div>
                      )}
                    </div>
                  )}
                  
                  {/* 模板匹配结果 */}
                  {step.name === 'Template Matching' && step.result.chart_type && (
                    <div className="space-y-1">
                      <div><span className="font-medium">Chart Type:</span> <span className="text-primary">{step.result.chart_type}</span></div>
                      {step.result.template_name && (
                        <div className="truncate"><span className="font-medium">Template:</span> {step.result.template_name}</div>
                      )}
                      {step.result.confidence !== undefined && (
                        <div><span className="font-medium">Confidence:</span> {(step.result.confidence * 100).toFixed(0)}%</div>
                      )}
                    </div>
                  )}
                  
                  {/* 数据处理结果 */}
                  {step.name === 'Data Processing' && step.result.row_count !== undefined && (
                    <div className="space-y-1">
                      <div><span className="font-medium">Rows:</span> <span className="text-primary">{step.result.row_count}</span></div>
                      {step.result.code && (
                        <div className="mt-1 max-h-20 overflow-y-auto rounded bg-background/50 p-1.5 font-mono text-[10px]">
                          {step.result.code}
                        </div>
                      )}
                    </div>
                  )}
                  
                  {/* 图表生成结果 */}
                  {step.name === 'Chart Generation' && step.result.method && (
                    <div className="space-y-1">
                      <div><span className="font-medium">Method:</span> <span className="text-primary">{step.result.method}</span></div>
                      {step.result.reasoning && (
                        <div className="text-muted-foreground italic">{step.result.reasoning}</div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
