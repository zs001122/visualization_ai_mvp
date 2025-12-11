import { Button } from '@/components/ui/button';
import { Upload, FileJson, FileSpreadsheet, X } from 'lucide-react';
import { useRef, useState } from 'react';
import { toast } from 'sonner';

interface DataUploadProps {
  onDataLoaded: (data: any[], filename: string) => void;
  uploadedFile: string | null;
  onClearFile: () => void;
}

export default function DataUpload({ onDataLoaded, uploadedFile, onClearFile }: DataUploadProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleFileSelect = async (file: File) => {
    const fileName = file.name;
    const fileExt = fileName.split('.').pop()?.toLowerCase();

    if (!['json', 'csv'].includes(fileExt || '')) {
      toast.error('只支持 JSON 和 CSV 格式的文件');
      return;
    }

    try {
      const text = await file.text();
      let data: any[];

      if (fileExt === 'json') {
        const parsed = JSON.parse(text);
        data = Array.isArray(parsed) ? parsed : [parsed];
      } else if (fileExt === 'csv') {
        // 简单的 CSV 解析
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
        toast.error('不支持的文件格式');
        return;
      }

      onDataLoaded(data, fileName);
      toast.success(`成功加载 ${data.length} 条数据`);
    } catch (error) {
      console.error(error);
      toast.error('文件解析失败，请检查格式');
    }
  };

  const handleClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium">数据源</h3>
        {uploadedFile && (
          <Button
            variant="ghost"
            size="sm"
            onClick={onClearFile}
            className="h-7 px-2 text-xs"
          >
            <X className="h-3 w-3 mr-1" />
            清除上传
          </Button>
        )}
      </div>

      {uploadedFile ? (
        <div className="flex items-center gap-2 rounded-lg border border-primary bg-primary/5 p-3">
          <FileJson className="h-4 w-4 text-primary" />
          <span className="flex-1 truncate text-sm font-medium">{uploadedFile}</span>
        </div>
      ) : (
        <div
          className={`relative cursor-pointer rounded-lg border-2 border-dashed p-4 text-center transition-colors ${
            isDragging
              ? 'border-primary bg-primary/5'
              : 'border-muted-foreground/25 hover:border-primary hover:bg-muted/50'
          }`}
          onClick={handleClick}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".json,.csv"
            onChange={handleFileChange}
            className="hidden"
          />
          <div className="flex flex-col items-center gap-2">
            <Upload className="h-8 w-8 text-muted-foreground" />
            <div className="space-y-1">
              <p className="text-sm font-medium">上传数据文件</p>
              <p className="text-xs text-muted-foreground">
                支持 JSON、CSV 格式
              </p>
            </div>
          </div>
        </div>
      )}

      <div className="text-xs text-muted-foreground">
        {uploadedFile
          ? '✓ 将使用上传的数据进行可视化'
          : '拖拽文件到此处或点击上传'}
      </div>
    </div>
  );
}
