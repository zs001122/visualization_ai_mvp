import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { ArrowRight, Edit2, Check, X } from 'lucide-react';
import { useState } from 'react';

export interface StepData {
  title: string;
  description: string;
  output: any;
  editable: boolean;
}

interface StepPageProps {
  step: StepData;
  stepNumber: number;
  totalSteps: number;
  onNext: (modifiedOutput?: any) => void;
  onBack: () => void;
  canGoBack: boolean;
  isProcessing?: boolean;
}

export default function StepPage({
  step,
  stepNumber,
  totalSteps,
  onNext,
  onBack,
  canGoBack,
  isProcessing = false,
}: StepPageProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [editedOutput, setEditedOutput] = useState(
    typeof step.output === 'string' ? step.output : JSON.stringify(step.output, null, 2)
  );

  const handleEdit = () => {
    setIsEditing(true);
  };

  const handleSave = () => {
    try {
      const parsed = JSON.parse(editedOutput);
      setIsEditing(false);
      onNext(parsed);
    } catch (error) {
      alert('JSON 格式错误，请检查');
    }
  };

  const handleCancel = () => {
    setEditedOutput(
      typeof step.output === 'string' ? step.output : JSON.stringify(step.output, null, 2)
    );
    setIsEditing(false);
  };

  const renderOutput = () => {
    if (!step.output) {
      return (
        <div className="flex items-center justify-center rounded-lg border border-dashed border-muted-foreground/30 bg-muted/20 p-8 text-muted-foreground">
          <p>等待处理中...</p>
        </div>
      );
    }

    if (isEditing) {
      return (
        <div className="space-y-3">
          <Textarea
            value={editedOutput}
            onChange={(e) => setEditedOutput(e.target.value)}
            className="min-h-[300px] font-mono text-xs"
          />
          <div className="flex gap-2">
            <Button size="sm" onClick={handleSave}>
              <Check className="h-4 w-4 mr-1" />
              保存修改
            </Button>
            <Button size="sm" variant="outline" onClick={handleCancel}>
              <X className="h-4 w-4 mr-1" />
              取消
            </Button>
          </div>
        </div>
      );
    }

    // 根据步骤类型显示结构化输出
    return (
      <div className="space-y-3">
        {/* 需求分析结果 */}
        {step.title === '需求分析' && step.output.intent && (
          <div className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">意图</div>
                <div className="mt-2 text-lg font-semibold text-primary">{step.output.intent}</div>
              </div>
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">实体</div>
                <div className="mt-2 flex flex-wrap gap-2">
                  {step.output.entities?.map((entity: string, idx: number) => (
                    <span key={idx} className="rounded-full bg-primary/10 px-3 py-1 text-sm font-medium text-primary">
                      {entity}
                    </span>
                  ))}
                </div>
              </div>
            </div>
            {step.output.chart_type_suggestions && (
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">推荐图表类型</div>
                <div className="mt-2 flex flex-wrap gap-2">
                  {step.output.chart_type_suggestions.map((type: string, idx: number) => (
                    <span key={idx} className="rounded bg-muted px-3 py-1 text-sm">
                      {type}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* 模板匹配结果 */}
        {step.title === '模板匹配' && step.output.chart_type && (
          <div className="space-y-4">
            <div className="grid gap-4 md:grid-cols-3">
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">图表类型</div>
                <div className="mt-2 text-lg font-semibold text-primary">{step.output.chart_type}</div>
              </div>
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">模板名称</div>
                <div className="mt-2 truncate text-sm">{step.output.template_name || 'N/A'}</div>
              </div>
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">置信度</div>
                <div className="mt-2 text-lg font-semibold">
                  {step.output.confidence !== undefined ? `${(step.output.confidence * 100).toFixed(0)}%` : 'N/A'}
                </div>
              </div>
            </div>
            {step.output.reasoning && (
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">匹配原因</div>
                <div className="mt-2 text-sm">{step.output.reasoning}</div>
              </div>
            )}
          </div>
        )}

        {/* 数据处理结果 */}
        {step.title === '数据处理' && step.output.row_count !== undefined && (
          <div className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">数据行数</div>
                <div className="mt-2 text-lg font-semibold text-primary">{step.output.row_count}</div>
              </div>
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">字段数</div>
                <div className="mt-2 text-lg font-semibold">{step.output.columns?.length || 0}</div>
              </div>
            </div>
            {step.output.columns && (
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">数据字段</div>
                <div className="mt-2 flex flex-wrap gap-2">
                  {step.output.columns.map((col: string, idx: number) => (
                    <span key={idx} className="rounded bg-muted px-2 py-1 font-mono text-xs">
                      {col}
                    </span>
                  ))}
                </div>
              </div>
            )}
            {step.output.sample_data && step.output.sample_data.length > 0 && (
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">样例数据</div>
                <div className="mt-2 max-h-[200px] overflow-auto rounded bg-muted/30 p-2">
                  <pre className="font-mono text-xs">
                    {JSON.stringify(step.output.sample_data, null, 2)}
                  </pre>
                </div>
              </div>
            )}
            {step.output.code && (
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">处理代码</div>
                <div className="mt-2 rounded bg-muted/30 p-3">
                  <pre className="font-mono text-xs">{step.output.code}</pre>
                </div>
              </div>
            )}
          </div>
        )}

        {/* 图表生成结果 */}
        {step.title === '图表生成' && step.output.method && (
          <div className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">生成方法</div>
                <div className="mt-2 text-lg font-semibold text-primary">{step.output.method}</div>
              </div>
            </div>
            {step.output.reasoning && (
              <div className="rounded-lg border border-border bg-card p-4">
                <div className="text-sm font-medium text-muted-foreground">生成说明</div>
                <div className="mt-2 text-sm">{step.output.reasoning}</div>
              </div>
            )}
            <div className="rounded-lg border border-border bg-card p-4">
              <div className="text-sm font-medium text-muted-foreground">图表规约</div>
              <div className="mt-2 max-h-[300px] overflow-auto rounded bg-muted/30 p-2">
                <pre className="font-mono text-xs">
                  {JSON.stringify(step.output.chart_spec, null, 2)}
                </pre>
              </div>
            </div>
          </div>
        )}

        {/* 通用JSON显示 */}
        {!['需求分析', '模板匹配', '数据处理', '图表生成'].includes(step.title) && (
          <div className="rounded-lg border border-border bg-muted/30 p-4">
            <pre className="max-h-[400px] overflow-auto text-xs">
              {typeof step.output === 'string'
                ? step.output
                : JSON.stringify(step.output, null, 2)}
            </pre>
          </div>
        )}
        
        {step.editable && (
          <Button size="sm" variant="outline" onClick={handleEdit}>
            <Edit2 className="h-4 w-4 mr-1" />
            编辑结果
          </Button>
        )}
      </div>
    );
  };

  return (
    <div className="flex h-full flex-col">
      {/* Header */}
      <div className="border-b border-border bg-card p-6">
        <div className="flex items-center justify-between">
          <div className="space-y-1">
            <div className="flex items-center gap-3">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-sm font-bold text-primary-foreground">
                {stepNumber}
              </span>
              <h2 className="text-2xl font-bold">{step.title}</h2>
            </div>
            <p className="ml-11 text-sm text-muted-foreground">{step.description}</p>
          </div>
          <div className="text-sm text-muted-foreground">
            步骤 {stepNumber} / {totalSteps}
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto p-6">
        <div className="mx-auto max-w-4xl space-y-6">
          <div>
            <h3 className="mb-3 text-lg font-semibold">步骤输出</h3>
            {renderOutput()}
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="border-t border-border bg-card p-6">
        <div className="flex justify-between">
          <Button
            variant="outline"
            onClick={onBack}
            disabled={!canGoBack || isProcessing}
          >
            上一步
          </Button>
          <Button
            onClick={() => onNext()}
            disabled={isProcessing || !step.output}
          >
            {isProcessing ? '处理中...' : stepNumber === totalSteps ? '完成' : '下一步'}
            {!isProcessing && stepNumber < totalSteps && (
              <ArrowRight className="ml-2 h-4 w-4" />
            )}
          </Button>
        </div>
      </div>
    </div>
  );
}
