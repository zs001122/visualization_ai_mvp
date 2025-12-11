import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { toast } from 'sonner';
import axios from 'axios';
import ChartDisplay from '@/components/ChartDisplay';
import { ArrowLeft, Send, Upload, FileJson, CheckCircle2, Circle, ArrowRight } from 'lucide-react';

const API_BASE_URL = 'http://localhost:8888/api';

type WorkflowStep = 'input' | 'analysis' | 'template' | 'data' | 'chart' | 'result';

interface Message {
  role: 'user' | 'assistant' | 'system';
  content: string;
  data?: any;
}

export default function Interactive() {
  // 工作流状态
  const [currentStep, setCurrentStep] = useState<WorkflowStep>('input');
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputText, setInputText] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);

  // 数据状态
  const [uploadedData, setUploadedData] = useState<any[] | null>(null);
  const [uploadedFilename, setUploadedFilename] = useState<string | null>(null);
  const [selectedDataset, setSelectedDataset] = useState<string>('literature.json');

  // 步骤结果
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [templateResult, setTemplateResult] = useState<any>(null);
  const [dataResult, setDataResult] = useState<any>(null);
  const [chartSpec, setChartSpec] = useState<any>(null);

  const steps = [
    { key: 'input', label: '对话区', icon: Circle },
    { key: 'analysis', label: '需求理解', icon: Circle },
    { key: 'template', label: '模板匹配', icon: Circle },
    { key: 'data', label: '数据处理', icon: Circle },
    { key: 'result', label: '结果生成', icon: Circle },
  ];

  const handleSendMessage = async () => {
    if (!inputText.trim()) {
      toast.error('请输入查询问题');
      return;
    }

    // 添加用户消息
    const userMessage: Message = {
      role: 'user',
      content: inputText,
    };
    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsProcessing(true);

    try {
      // 执行需求分析
      setCurrentStep('analysis');
      console.log('发送需求分析请求:', inputText);
      
      const analysisResp = await axios.post(`${API_BASE_URL}/interactive/step/analysis`, {
        query: inputText,
        data_source: uploadedFilename || selectedDataset,
        uploaded_data: uploadedData,
      });

      console.log('需求分析响应:', analysisResp.data);

      if (!analysisResp.data.success) {
        throw new Error('需求分析失败');
      }

      const analysis = analysisResp.data.output;
      console.log('分析结果:', analysis);
      setAnalysisResult(analysis);
      
      setMessages(prev => {
        const newMessages: Message[] = [...prev, {
          role: 'assistant' as const,
          content: `我理解您的需求是：**${analysis.intent}**\n\n相关实体：${analysis.entities?.join('、') || '无'}`,
          data: analysis,
        }];
        console.log('更新后的消息列表:', newMessages);
        return newMessages;
      });

      // 自动进入下一步：模板匹配
      console.log('准备执行模板匹配');
      setTimeout(() => executeTemplateMatching(analysis), 500);
    } catch (error: any) {
      console.error('需求分析错误:', error);
      toast.error(error.message || '处理失败');
      setIsProcessing(false);
    }
  };

  const executeTemplateMatching = async (analysis: any) => {
    setCurrentStep('template');
    
    try {
      const templateResp = await axios.post(`${API_BASE_URL}/interactive/step/template_matching`, {
        query: messages[messages.length - 1]?.content || '',
        data_source: uploadedFilename || selectedDataset,
        uploaded_data: uploadedData,
        previous_output: analysis,
      });

      if (!templateResp.data.success) {
        throw new Error('模板匹配失败');
      }

      const template = templateResp.data.output;
      setTemplateResult(template);

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `已为您匹配最佳图表类型：**${template.chart_type}**

置信度：${(template.confidence * 100).toFixed(0)}%

${template.reasoning}`,
        data: template,
      }]);

      // 自动进入下一步：数据处理
      setTimeout(() => executeDataProcessing(template), 500);
    } catch (error: any) {
      toast.error(error.message || '模板匹配失败');
      setIsProcessing(false);
    }
  };

  const executeDataProcessing = async (template: any) => {
    setCurrentStep('data');
    
    try {
      const dataResp = await axios.post(`${API_BASE_URL}/interactive/step/data_processing`, {
        query: messages[messages.length - 1]?.content || '',
        data_source: uploadedFilename || selectedDataset,
        uploaded_data: uploadedData,
        previous_output: template,
      });

      if (!dataResp.data.success) {
        throw new Error('数据处理失败');
      }

      const data = dataResp.data.output;
      setDataResult(data);

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `数据处理完成！\n\n数据行数：${data.row_count}\n字段：${data.columns?.join('、') || '无'}`,
        data: data,
      }]);

      // 自动进入最后一步：图表生成
      setTimeout(() => executeChartGeneration(data), 500);
    } catch (error: any) {
      toast.error(error.message || '数据处理失败');
      setIsProcessing(false);
    }
  };

  const executeChartGeneration = async (data: any) => {
    setCurrentStep('result');
    
    try {
      const chartResp = await axios.post(`${API_BASE_URL}/interactive/step/chart_generation`, {
        query: messages[messages.length - 1]?.content || '',
        data_source: uploadedFilename || selectedDataset,
        uploaded_data: uploadedData,
        previous_output: data,
      });

      if (!chartResp.data.success) {
        throw new Error('图表生成失败');
      }

      const chart = chartResp.data.output;
      setChartSpec(chart.chart_spec);

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `✅ 图表生成成功！\n\n生成方法：${chart.method}`,
        data: chart,
      }]);

      toast.success('图表生成成功！');
    } catch (error: any) {
      toast.error(error.message || '图表生成失败');
    } finally {
      setIsProcessing(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    try {
      const text = await file.text();
      let data: any[];

      if (file.name.endsWith('.json')) {
        const parsed = JSON.parse(text);
        data = Array.isArray(parsed) ? parsed : [parsed];
      } else if (file.name.endsWith('.csv')) {
        const lines = text.split('\n').filter(line => line.trim());
        const headers = lines[0].split(',').map(h => h.trim());
        data = lines.slice(1).map(line => {
          const values = line.split(',').map(v => v.trim());
          const obj: any = {};
          headers.forEach((header, i) => {
            obj[header] = values[i];
          });
          return obj;
        });
      } else {
        toast.error('只支持 JSON 和 CSV 格式');
        return;
      }

      setUploadedData(data);
      setUploadedFilename(file.name);
      toast.success(`成功加载 ${data.length} 条数据`);
    } catch (error) {
      toast.error('文件解析失败');
    }
  };

  const handleReset = () => {
    setCurrentStep('input');
    setMessages([]);
    setAnalysisResult(null);
    setTemplateResult(null);
    setDataResult(null);
    setChartSpec(null);
  };

  const getStepStatus = (stepKey: string) => {
    const stepIndex = steps.findIndex(s => s.key === stepKey);
    const currentIndex = steps.findIndex(s => s.key === currentStep);
    
    if (stepIndex < currentIndex) return 'completed';
    if (stepIndex === currentIndex) return 'active';
    return 'pending';
  };

  return (
    <div className="flex min-h-screen flex-col bg-background">
      {/* Header */}
      <header className="sticky top-0 z-50 w-full border-b border-border bg-background/95 backdrop-blur">
        <div className="container flex h-14 items-center">
          <div className="mr-4 flex items-center gap-2 font-bold text-primary">
            <div className="h-6 w-6 rounded bg-primary"></div>
            <span>智能可视化图表生成系统</span>
          </div>
          <nav className="flex items-center gap-4 text-sm font-medium text-muted-foreground">
            <a href="/" className="transition-colors hover:text-foreground">← 返回首页</a>
          </nav>
        </div>
      </header>

      {/* Steps Indicator */}
      <div className="border-b border-border bg-card">
        <div className="container py-4">
          <div className="flex items-center justify-between">
            {steps.map((step, index) => {
              const status = getStepStatus(step.key);
              const Icon = status === 'completed' ? CheckCircle2 : step.icon;
              
              return (
                <div key={step.key} className="flex items-center">
                  <div className="flex items-center gap-2">
                    <div className={`flex h-8 w-8 items-center justify-center rounded-full ${
                      status === 'completed' ? 'bg-primary text-primary-foreground' :
                      status === 'active' ? 'bg-primary text-primary-foreground' :
                      'bg-muted text-muted-foreground'
                    }`}>
                      <Icon className="h-4 w-4" />
                    </div>
                    <span className={`text-sm font-medium ${
                      status === 'active' ? 'text-foreground' : 'text-muted-foreground'
                    }`}>
                      {step.label}
                    </span>
                  </div>
                  {index < steps.length - 1 && (
                    <ArrowRight className="mx-4 h-4 w-4 text-muted-foreground" />
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex flex-1">
        {/* Left Panel - Conversation */}
        <div className="flex w-1/2 flex-col border-r border-border">
          <div className="flex-1 overflow-auto p-6">
            <div className="space-y-4">
              {/* Welcome Message */}
              {messages.length === 0 && (
                <div className="rounded-lg border border-border bg-muted/30 p-6">
                  <h3 className="mb-2 text-lg font-semibold">👋 欢迎使用智能可视化生成系统</h3>
                  <p className="text-sm text-muted-foreground">
                    请描述您想要生成的图表需求，系统将自动为您分析、匹配模板并生成可视化图表。
                  </p>
                  <div className="mt-4 space-y-2">
                    <p className="text-sm font-medium">示例：</p>
                    <ul className="list-inside list-disc space-y-1 text-sm text-muted-foreground">
                      <li>展示近几年文献的年份分布趋势</li>
                      <li>比较各类别的文献数量</li>
                      <li>显示作者发表文献的数量分布</li>
                    </ul>
                  </div>
                </div>
              )}

              {/* Messages */}
              {messages.map((msg, index) => (
                <div
                  key={index}
                  className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div className={`max-w-[80%] rounded-lg p-4 ${
                    msg.role === 'user'
                      ? 'bg-primary text-primary-foreground'
                      : 'border border-border bg-card'
                  }`}>
                    <div className="whitespace-pre-wrap text-sm">
                      {msg.content.split('**').map((part, i) => 
                        i % 2 === 0 ? part : <strong key={i}>{part}</strong>
                      )}
                    </div>
                  </div>
                </div>
              ))}

              {/* Processing Indicator */}
              {isProcessing && (
                <div className="flex justify-start">
                  <div className="rounded-lg border border-border bg-card p-4">
                    <div className="flex items-center gap-2 text-sm text-muted-foreground">
                      <div className="h-2 w-2 animate-bounce rounded-full bg-primary"></div>
                      <div className="h-2 w-2 animate-bounce rounded-full bg-primary" style={{ animationDelay: '0.1s' }}></div>
                      <div className="h-2 w-2 animate-bounce rounded-full bg-primary" style={{ animationDelay: '0.2s' }}></div>
                      <span className="ml-2">处理中...</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Input Area */}
          <div className="border-t border-border bg-card p-4">
            <div className="space-y-3">
              {/* File Upload */}
              <div className="flex items-center gap-2">
                <Button variant="outline" size="sm" className="relative">
                  <Upload className="h-4 w-4 mr-2" />
                  上传数据
                  <input
                    type="file"
                    accept=".json,.csv"
                    onChange={handleFileUpload}
                    className="absolute inset-0 cursor-pointer opacity-0"
                  />
                </Button>
                {uploadedFilename && (
                  <div className="flex items-center gap-1 text-xs text-muted-foreground">
                    <FileJson className="h-3 w-3" />
                    {uploadedFilename}
                  </div>
                )}
              </div>

              {/* Text Input */}
              <div className="flex gap-2">
                <Textarea
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  placeholder="描述您的可视化需求..."
                  className="min-h-[60px] resize-none"
                  disabled={isProcessing}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSendMessage();
                    }
                  }}
                />
                <Button
                  onClick={handleSendMessage}
                  disabled={!inputText.trim() || isProcessing}
                  className="shrink-0"
                >
                  <Send className="h-4 w-4" />
                </Button>
              </div>
            </div>
          </div>
        </div>

        {/* Right Panel - Results */}
        <div className="flex w-1/2 flex-col">
          <div className="flex-1 overflow-auto p-6">
            {currentStep === 'input' && (
              <div className="flex h-full items-center justify-center text-muted-foreground">
                <div className="text-center">
                  <p className="text-sm">结果将显示在这里</p>
                </div>
              </div>
            )}

            {currentStep === 'analysis' && analysisResult && (
              <div className="space-y-4">
                <h3 className="text-lg font-semibold">需求分析结果</h3>
                <div className="grid gap-4">
                  <div className="rounded-lg border border-border bg-card p-4">
                    <div className="text-sm font-medium text-muted-foreground">意图</div>
                    <div className="mt-2 text-lg font-semibold text-primary">{analysisResult.intent}</div>
                  </div>
                  <div className="rounded-lg border border-border bg-card p-4">
                    <div className="text-sm font-medium text-muted-foreground">识别实体</div>
                    <div className="mt-2 flex flex-wrap gap-2">
                      {analysisResult.entities?.map((entity: string, idx: number) => (
                        <span key={idx} className="rounded-full bg-primary/10 px-3 py-1 text-sm font-medium text-primary">
                          {entity}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {currentStep === 'template' && templateResult && (
              <div className="space-y-4">
                <h3 className="text-lg font-semibold">模板匹配结果</h3>
                <div className="grid gap-4">
                  <div className="rounded-lg border border-border bg-card p-4">
                    <div className="text-sm font-medium text-muted-foreground">图表类型</div>
                    <div className="mt-2 text-lg font-semibold text-primary">{templateResult.chart_type}</div>
                  </div>
                  <div className="rounded-lg border border-border bg-card p-4">
                    <div className="text-sm font-medium text-muted-foreground">置信度</div>
                    <div className="mt-2 text-lg font-semibold">
                      {(templateResult.confidence * 100).toFixed(0)}%
                    </div>
                  </div>
                  <div className="rounded-lg border border-border bg-card p-4">
                    <div className="text-sm font-medium text-muted-foreground">匹配原因</div>
                    <div className="mt-2 text-sm">{templateResult.reasoning}</div>
                  </div>
                </div>
              </div>
            )}

            {currentStep === 'data' && dataResult && (
              <div className="space-y-4">
                <h3 className="text-lg font-semibold">数据处理结果</h3>
                <div className="grid gap-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div className="rounded-lg border border-border bg-card p-4">
                      <div className="text-sm font-medium text-muted-foreground">数据行数</div>
                      <div className="mt-2 text-2xl font-bold text-primary">{dataResult.row_count}</div>
                    </div>
                    <div className="rounded-lg border border-border bg-card p-4">
                      <div className="text-sm font-medium text-muted-foreground">字段数</div>
                      <div className="mt-2 text-2xl font-bold">{dataResult.columns?.length || 0}</div>
                    </div>
                  </div>
                  <div className="rounded-lg border border-border bg-card p-4">
                    <div className="text-sm font-medium text-muted-foreground">数据字段</div>
                    <div className="mt-2 flex flex-wrap gap-2">
                      {dataResult.columns?.map((col: string, idx: number) => (
                        <span key={idx} className="rounded bg-muted px-2 py-1 font-mono text-xs">
                          {col}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {currentStep === 'result' && chartSpec && (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold">生成结果</h3>
                  <Button variant="outline" size="sm" onClick={handleReset}>
                    <ArrowLeft className="mr-2 h-4 w-4" />
                    重新开始
                  </Button>
                </div>
                <div className="rounded-lg border border-border bg-card p-4">
                  <ChartDisplay spec={chartSpec} />
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

