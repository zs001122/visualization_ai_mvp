import { useEffect, useState } from 'react';
import { Button } from '@/components/ui/button';
import { Database, ChevronDown } from 'lucide-react';
import axios from 'axios';
import { toast } from 'sonner';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';

interface DataSource {
  name: string;
  filename: string;
  description: string;
}

interface DatasetSelectorProps {
  selectedDataset: string | null;
  onDatasetSelect: (dataset: string) => void;
  disabled?: boolean;
}

const API_BASE_URL = 'http://localhost:8888/api';

export default function DatasetSelector({ 
  selectedDataset, 
  onDatasetSelect,
  disabled = false 
}: DatasetSelectorProps) {
  const [dataSources, setDataSources] = useState<DataSource[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadDataSources();
  }, []);

  const loadDataSources = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE_URL}/chart/v2/data_sources`);
      setDataSources(response.data.data_sources || []);
    } catch (error) {
      console.error('Failed to load data sources:', error);
      toast.error('加载数据源列表失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-3">
      <h3 className="text-sm font-medium">选择数据集</h3>
      
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button
            variant="outline"
            className="w-full justify-between"
            disabled={disabled || loading}
          >
            <div className="flex items-center gap-2">
              <Database className="h-4 w-4" />
              <span className="truncate">
                {selectedDataset || '选择数据集...'}
              </span>
            </div>
            <ChevronDown className="h-4 w-4 opacity-50" />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent className="w-[300px]">
          <DropdownMenuItem onClick={() => onDatasetSelect('all')}>
            <div className="flex flex-col items-start">
              <span className="font-medium">全部数据集</span>
              <span className="text-xs text-muted-foreground">使用所有可用的数据集</span>
            </div>
          </DropdownMenuItem>
          {dataSources.map((source) => (
            <DropdownMenuItem
              key={source.filename}
              onClick={() => onDatasetSelect(source.filename)}
            >
              <div className="flex flex-col items-start">
                <span className="font-medium">{source.name}</span>
                <span className="text-xs text-muted-foreground">{source.description}</span>
              </div>
            </DropdownMenuItem>
          ))}
        </DropdownMenuContent>
      </DropdownMenu>

      {selectedDataset && (
        <div className="text-xs text-muted-foreground">
          ✓ 已选择: {selectedDataset}
        </div>
      )}
    </div>
  );
}
