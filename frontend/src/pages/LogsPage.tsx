import React, { useEffect, useState } from 'react';
import { 
  FileUp, 
  Search, 
  FileText, 
  Trash2, 
  Download,
  AlertCircle,
  ChevronRight,
  Filter
} from 'lucide-react';
import { Card, Badge, Button } from '../components/UI';
import { Log } from '../types';
import { logsAPI } from '../services/api';

const LogsPage: React.FC = () => {
  const [logs, setLogs] = useState<Log[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');

  const fetchLogs = async () => {
    try {
      const res = await logsAPI.list();
      setLogs(res.data);
    } catch (err) {
      console.error('Failed to fetch logs', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, []);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    try {
      await logsAPI.upload(file);
      await fetchLogs();
    } catch (err) {
      console.error('Upload failed', err);
      alert('Failed to upload log file');
    } finally {
      setUploading(false);
    }
  };

  const filteredLogs = logs.filter(log => 
    log.filename.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-8 animate-in slide-in-from-bottom-4 duration-500">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
            Log Management
          </h1>
          <p className="text-slate-400 mt-1">Ingest and browse security telemetry</p>
        </div>
        
        <div className="flex gap-4">
          <div className="relative">
            <input 
              type="file" 
              id="file-upload" 
              className="hidden" 
              onChange={handleFileUpload}
              accept=".log,.txt,.csv,.json"
            />
            <label 
              htmlFor="file-upload" 
              className={`
                flex items-center gap-2 px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white rounded-lg cursor-pointer transition-all shadow-lg shadow-cyan-900/20
                ${uploading ? 'opacity-50 cursor-not-allowed' : ''}
              `}
            >
              <FileUp className={`w-4 h-4 ${uploading ? 'animate-bounce' : ''}`} />
              {uploading ? 'Ingesting...' : 'Upload Log'}
            </label>
          </div>
        </div>
      </div>

      <Card>
        <div className="flex items-center gap-4 mb-6">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
            <input 
              type="text" 
              placeholder="Search by filename..." 
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="cyber-input pl-10"
            />
          </div>
          <Button variant="outline"><Filter className="w-4 h-4" /></Button>
        </div>

        {loading ? (
          <div className="py-20 flex flex-col items-center gap-4">
            <div className="w-10 h-10 border-2 border-cyan-500/20 border-t-cyan-500 rounded-full animate-spin" />
            <p className="text-slate-500 text-sm animate-pulse">Syncing log vault...</p>
          </div>
        ) : filteredLogs.length === 0 ? (
          <div className="py-20 text-center glass-card bg-slate-900/20 border-dashed border-slate-800">
            <FileText className="w-12 h-12 text-slate-700 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-slate-300">No logs found</h3>
            <p className="text-slate-500 mt-1">Start by uploading a system or network log file</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
            {filteredLogs.map((log) => (
              <div 
                key={log.id} 
                className="glass-card group hover:border-cyan-500/30 transition-all duration-300"
              >
                <div className="p-5 border-b border-slate-800 flex justify-between items-start">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-slate-950 rounded-lg flex items-center justify-center border border-slate-800 group-hover:border-cyan-500/50 transition-colors">
                      <FileText className="w-5 h-5 text-cyan-400" />
                    </div>
                    <div className="overflow-hidden">
                      <h4 className="font-semibold text-slate-200 truncate pr-2" title={log.filename}>
                        {log.filename}
                      </h4>
                      <p className="text-[10px] text-slate-500 uppercase tracking-widest">
                        {log.fileType} &bull; {(log.fileSize / 1024).toFixed(1)} KB
                      </p>
                    </div>
                  </div>
                  <Badge variant="info">{log.lineCount} Lines</Badge>
                </div>
                
                <div className="p-5 bg-slate-950/30 text-xs text-slate-500 flex justify-between items-center">
                  <div className="flex items-center gap-1">
                    <AlertCircle className="w-3 h-3" />
                    {new Date(log.uploadedAt).toLocaleDateString()}
                  </div>
                  <div className="flex gap-2">
                    <button className="p-1.5 hover:text-cyan-400 transition-colors"><Download className="w-4 h-4" /></button>
                    <button className="p-1.5 hover:text-rose-400 transition-colors"><Trash2 className="w-4 h-4" /></button>
                  </div>
                </div>

                <div className="p-3 border-t border-slate-800/50">
                  <button className="w-full py-2 flex items-center justify-center gap-2 text-xs font-semibold text-slate-400 hover:text-cyan-400 transition-colors">
                    Analyze with AI <ChevronRight className="w-3 h-3" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
};

export default LogsPage;

