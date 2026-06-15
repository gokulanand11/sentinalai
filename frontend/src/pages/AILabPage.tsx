import React, { useState, useEffect } from 'react';
import { 
  Cpu, 
  Send, 
  Terminal, 
  Search, 
  Zap, 
  Code,
  ShieldCheck,
  Bot
} from 'lucide-react';
import { Card, Badge } from '../components/UI';
import { aiAPI, logsAPI } from '../services/api';
import { Log, ChatMessage } from '../types';

const AILabPage: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    { role: 'assistant', content: 'Neural Core Online. I am Sentinel AI. How can I assist your security analysis today?' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [logs, setLogs] = useState<Log[]>([]);
  const [selectedLogId, setSelectedLogId] = useState<string>('');

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await logsAPI.list();
        setLogs(res.data);
      } catch (err) {
        console.error('Failed to fetch logs', err);
      }
    };
    fetchLogs();
  }, []);

  const handleSendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage: ChatMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const res = await aiAPI.chat(
        input, 
        selectedLogId || undefined, 
        messages.map(m => ({ role: m.role, content: m.content }))
      );
      
      setMessages(prev => [...prev, { role: 'assistant', content: res.data.response }]);
    } catch (err) {
      console.error('AI error', err);
      setMessages(prev => [...prev, { role: 'assistant', content: 'ERROR: Could not establish secure uplink to AI core.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="h-[calc(100vh-160px)] flex gap-8 animate-in zoom-in-95 duration-500">
      {/* AI Controls */}
      <div className="w-80 space-y-6 flex flex-col">
        <Card title="AI Parameters" icon={Cpu} className="flex-shrink-0">
          <div className="space-y-4">
            <div>
              <label className="text-[10px] uppercase font-bold text-slate-500 mb-2 block">Context Log</label>
              <select 
                value={selectedLogId}
                onChange={(e) => setSelectedLogId(e.target.value)}
                className="cyber-input py-2 text-xs"
              >
                <option value="">No context (General)</option>
                {logs.map(log => (
                  <option key={log.id} value={log.id}>{log.filename}</option>
                ))}
              </select>
            </div>
            
            <div className="pt-2">
              <label className="text-[10px] uppercase font-bold text-slate-500 mb-2 block">Capabilities</label>
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-xs text-emerald-400">
                  <ShieldCheck className="w-3 h-3" />
                  <span>Threat Signature Matching</span>
                </div>
                <div className="flex items-center gap-2 text-xs text-cyan-400">
                  <Zap className="w-3 h-3" />
                  <span>Pattern Recognition</span>
                </div>
                <div className="flex items-center gap-2 text-xs text-cyan-400">
                  <Code className="w-3 h-3" />
                  <span>Payload Analysis</span>
                </div>
              </div>
            </div>
          </div>
        </Card>

        <Card title="Analysis Tools" className="flex-1 overflow-y-auto">
          <div className="space-y-2">
            <button className="w-full text-left p-3 rounded-lg border border-slate-800 bg-slate-950/50 hover:border-cyan-500/50 transition-all group">
              <div className="flex items-center gap-2 mb-1">
                <Search className="w-3.5 h-3.5 text-cyan-400" />
                <span className="text-xs font-bold text-slate-200">Deep Scan</span>
              </div>
              <p className="text-[10px] text-slate-500 leading-tight">Run LLM-powered deep packet/log inspection for zero-day threats.</p>
            </button>
            
            <button className="w-full text-left p-3 rounded-lg border border-slate-800 bg-slate-950/50 hover:border-violet-500/50 transition-all group">
              <div className="flex items-center gap-2 mb-1">
                <Terminal className="w-3.5 h-3.5 text-violet-400" />
                <span className="text-xs font-bold text-slate-200">De-obfuscator</span>
              </div>
              <p className="text-[10px] text-slate-500 leading-tight">Normalize Base64, Hex, or obfuscated terminal commands.</p>
            </button>
          </div>
        </Card>
      </div>

      {/* Chat Terminal */}
      <div className="flex-1 flex flex-col glass-card border-slate-800 shadow-2xl relative">
        <div className="p-4 border-b border-slate-800 bg-slate-900/50 flex justify-between items-center">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-full bg-cyan-500/20 border border-cyan-500/30 flex items-center justify-center">
              <Bot className="w-5 h-5 text-cyan-400" />
            </div>
            <div>
              <p className="text-sm font-bold">Sentinel Assistant</p>
              <p className="text-[10px] text-emerald-500 flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                Quantum Link Active
              </p>
            </div>
          </div>
          <Badge variant="info">v1.2.0-Core</Badge>
        </div>

        <div className="flex-1 overflow-y-auto p-6 space-y-6 scrollbar-hide">
          {messages.map((m, i) => (
            <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`
                max-w-[80%] rounded-2xl p-4 text-sm leading-relaxed
                ${m.role === 'user' 
                  ? 'bg-cyan-600 text-white shadow-lg shadow-cyan-900/20' 
                  : 'bg-slate-800 text-slate-200 border border-slate-700'}
              `}>
                {m.content}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start">
              <div className="bg-slate-800 rounded-2xl p-4 flex gap-2 items-center">
                <div className="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce [animation-delay:-0.3s]" />
                <div className="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce [animation-delay:-0.15s]" />
                <div className="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce" />
              </div>
            </div>
          )}
        </div>

        <div className="p-4 bg-slate-950/50 border-t border-slate-800">
          <div className="relative">
            <input 
              type="text" 
              placeholder="Ask about threats, analyze logs, or request remediation..." 
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
              className="w-full bg-slate-900 border border-slate-700 rounded-xl pl-4 pr-12 py-3 text-sm focus:border-cyan-500 outline-none transition-all placeholder:text-slate-600"
            />
            <button 
              onClick={handleSendMessage}
              disabled={loading || !input.trim()}
              className="absolute right-2 top-1/2 -translate-y-1/2 p-2 bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white rounded-lg transition-all"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>
          <p className="text-[10px] text-slate-600 text-center mt-3">
            Sentinel AI may generate hallucinations. Always verify critical remediation steps manually.
          </p>
        </div>
      </div>
    </div>
  );
};

export default AILabPage;
