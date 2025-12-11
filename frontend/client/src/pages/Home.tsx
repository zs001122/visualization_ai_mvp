import ChatInput from '@/components/ChatInput';
import ChartDisplay from '@/components/ChartDisplay';
import ProcessSteps, { Step } from '@/components/ProcessSteps';
import { useState } from 'react';
import axios from 'axios';
import { toast } from 'sonner';

// API Base URL
const API_BASE_URL = 'http://localhost:8888/api';
// 使用 V2 API (LangGraph 工作流)
const USE_V2_API = true;

export default function Home() {
  const [isLoading, setIsLoading] = useState(false);
  const [chartSpec, setChartSpec] = useState<any>(null);
  const [steps, setSteps] = useState<Step[]>([
    { name: 'Requirement Analysis', status: 'pending' },
    { name: 'Template Matching', status: 'pending' },
    { name: 'Data Processing', status: 'pending' },
    { name: 'Chart Generation', status: 'pending' },
  ]);

  const handleSend = async (query: string) => {
    setIsLoading(true);
    setChartSpec(null);
    
    // Reset steps
    setSteps([
      { name: 'Requirement Analysis', status: 'processing', description: 'Analyzing your query...' },
      { name: 'Template Matching', status: 'pending' },
      { name: 'Data Processing', status: 'pending' },
      { name: 'Chart Generation', status: 'pending' },
    ]);

    try {
      // 调用后端 API (支持 V1 和 V2)
      const endpoint = USE_V2_API ? '/chart/v2/generate_chart' : '/chart/generate_chart';
      const response = await axios.post(`${API_BASE_URL}${endpoint}`, {
        query: query,
        data_source: 'literature.json' // 默认数据源
      });

      const result = response.data;

      if (result.success) {
        // Simulate step progress for better UX (since MVP is too fast)
        updateStepsWithDelay(result);
      } else {
        toast.error(result.message || 'Failed to generate chart');
        setSteps(prev => prev.map(s => ({ ...s, status: 'failed' })));
        setIsLoading(false);
      }
    } catch (error) {
      console.error(error);
      toast.error('Network error or server unavailable');
      setSteps(prev => prev.map(s => s.status === 'processing' ? { ...s, status: 'failed', description: 'Connection failed' } : s));
      setIsLoading(false);
    }
  };

  // 处理 API 响应并更新步骤状态
  const updateStepsWithDelay = (result: any) => {
    const processSteps = result.process_steps || [];
    
    // 如果使用 V2 API，直接展示所有步骤（工作流已完成）
    if (USE_V2_API) {
      // 映射后端步骤到前端显示
      const stepMapping: { [key: string]: string } = {
        '需求分析': 'Requirement Analysis',
        '模板匹配': 'Template Matching',
        '数据处理': 'Data Processing',
        '图表生成': 'Chart Generation'
      };
      
      const updatedSteps = processSteps.map((step: any) => ({
        name: stepMapping[step.step_name] || step.step_name,
        status: step.status as 'success' | 'failed' | 'pending',
        description: step.description,
        result: step.result // 保存详细结果用于展示
      }));
      
      // 动画效果：逐步显示结果
      let delay = 0;
      updatedSteps.forEach((step: any, index: number) => {
        setTimeout(() => {
          setSteps(prev => {
            const newSteps = [...prev];
            newSteps[index] = { ...step, status: 'processing' };
            return newSteps;
          });
          
          setTimeout(() => {
            setSteps(prev => {
              const newSteps = [...prev];
              newSteps[index] = step;
              return newSteps;
            });
            
            // 最后一步完成时显示图表
            if (index === updatedSteps.length - 1) {
              setTimeout(() => {
                setChartSpec(result.chart_spec);
                setIsLoading(false);
                toast.success('Chart generated successfully!');
              }, 300);
            }
          }, 400);
        }, delay);
        delay += 800;
      });
    } else {
      // V1 API 的原有逻辑（模拟步骤）
      setTimeout(() => {
        setSteps(prev => [
          { name: 'Requirement Analysis', status: 'success', description: processSteps[0]?.description },
          { name: 'Template Matching', status: 'processing', description: 'Searching for best visualization...' },
          { name: 'Data Processing', status: 'pending' },
          { name: 'Chart Generation', status: 'pending' },
        ]);
        
        setTimeout(() => {
          setSteps(prev => [
            prev[0],
            { name: 'Template Matching', status: 'success', description: processSteps[1]?.description },
            { name: 'Data Processing', status: 'processing', description: 'Loading and cleaning data...' },
            { name: 'Chart Generation', status: 'pending' },
          ]);

          setTimeout(() => {
            setSteps(prev => [
              prev[0],
              prev[1],
              { name: 'Data Processing', status: 'success', description: processSteps[2]?.description },
              { name: 'Chart Generation', status: 'processing', description: 'Rendering chart...' },
            ]);

            setTimeout(() => {
              setSteps(prev => [
                prev[0],
                prev[1],
                prev[2],
                { name: 'Chart Generation', status: 'success', description: 'Visualization ready' },
              ]);
              setChartSpec(result.chart_spec);
              setIsLoading(false);
              toast.success('Chart generated successfully!');
            }, 800);
          }, 800);
        }, 800);
      }, 800);
    }
  };

  return (
    <div className="flex min-h-screen flex-col bg-background text-foreground">
      {/* Header */}
      <header className="sticky top-0 z-50 w-full border-b border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container flex h-14 items-center">
          <div className="mr-4 flex items-center gap-2 font-bold text-primary">
            <div className="h-6 w-6 rounded bg-primary"></div>
            <span>VisAI System</span>
          </div>
          <nav className="flex items-center gap-4 text-sm font-medium text-muted-foreground">
            <a href="#" className="text-foreground transition-colors hover:text-foreground">Workspace</a>
            <a href="/interactive" className="transition-colors hover:text-foreground">👨‍💻 Interactive Mode</a>
            <a href="#" className="transition-colors hover:text-foreground">Templates</a>
          </nav>
        </div>
      </header>

      <main className="container flex flex-1 flex-col gap-6 py-6 md:grid md:grid-cols-[350px_1fr] md:gap-8 md:py-8">
        {/* Left Sidebar: Chat & Process */}
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-4">
            <h2 className="text-xl font-semibold tracking-tight">Query</h2>
            <ChatInput onSend={handleSend} isLoading={isLoading} />
          </div>
          
          <div className="flex flex-col gap-4">
            <ProcessSteps steps={steps} />
          </div>

          <div className="rounded-lg border border-border bg-muted/20 p-4 text-sm text-muted-foreground">
            <p className="font-medium text-foreground">Try asking:</p>
            <ul className="mt-2 list-inside list-disc space-y-1">
              <li>"Show the trend of literature over years"</li>
              <li>"Compare the distribution of categories"</li>
            </ul>
          </div>
        </div>

        {/* Right Area: Visualization */}
        <div className="flex flex-col gap-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold tracking-tight">Visualization Result</h2>
            {chartSpec && (
              <span className="text-sm text-muted-foreground">Generated by Vega-Lite</span>
            )}
          </div>
          <div className="flex-1 min-h-[500px]">
            <ChartDisplay spec={chartSpec} />
          </div>
        </div>
      </main>
    </div>
  );
}
