import React, { useEffect, useState } from 'react';
import { 
  ShieldAlert, 
  Search, 
  Filter, 
  Eye, 
  CheckCircle, 
  Clock,
  User as UserIcon,
  TrendingUp,
  X
} from 'lucide-react';
import { Card, Badge, Button } from '../components/UI';
import { Incident } from '../types';
import { incidentsAPI } from '../services/api';

const IncidentsPage: React.FC = () => {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  const fetchIncidents = async () => {
    try {
      const res = await incidentsAPI.list();
      setIncidents(res.data);
    } catch (err) {
      console.error('Failed to fetch incidents', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIncidents();
  }, []);

  const handleUpdateStatus = async (id: string, status: string) => {
    try {
      await incidentsAPI.updateStatus(id, status);
      await fetchIncidents();
      if (selectedIncident?.id === id) {
        setSelectedIncident({...selectedIncident, status: status});
      }
    } catch (err) {
      console.error('Failed to update status', err);
    }
  };

  const filteredIncidents = incidents.filter(i => 
    i.threatType.toLowerCase().includes(searchTerm.toLowerCase()) || 
    i.description.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-8 animate-in slide-in-from-right-4 duration-500">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
            Incident Response
          </h1>
          <p className="text-slate-400 mt-1">Manage and resolve security threats</p>
        </div>
        
        <div className="flex gap-4">
          <Button variant="outline" className="gap-2">
            <TrendingUp className="w-4 h-4" />
            Threat Intelligence
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-4 gap-8 items-start">
        {/* Incident List */}
        <Card className="xl:col-span-3">
          <div className="flex items-center gap-4 mb-6">
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
              <input 
                type="text" 
                placeholder="Search by threat type or description..." 
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="cyber-input pl-10"
              />
            </div>
            <Button variant="outline"><Filter className="w-4 h-4" /></Button>
          </div>

          {loading ? (
            <div className="py-20 flex justify-center">
              <div className="w-10 h-10 border-2 border-cyan-500/20 border-t-cyan-500 rounded-full animate-spin" />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="text-left border-b border-slate-800">
                    <th className="pb-4 font-semibold text-slate-400 text-sm">Incident Details</th>
                    <th className="pb-4 font-semibold text-slate-400 text-sm">Severity</th>
                    <th className="pb-4 font-semibold text-slate-400 text-sm">Status</th>
                    <th className="pb-4 font-semibold text-slate-400 text-sm">Risk Score</th>
                    <th className="pb-4 font-semibold text-slate-400 text-sm">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/50">
                  {filteredIncidents.map((incident) => (
                    <tr 
                      key={incident.id} 
                      className={`group hover:bg-slate-800/30 transition-colors cursor-pointer ${selectedIncident?.id === incident.id ? 'bg-cyan-500/5' : ''}`}
                      onClick={() => setSelectedIncident(incident)}
                    >
                      <td className="py-4">
                        <div className="flex items-center gap-3">
                          <div className={`w-2 h-12 rounded-full ${incident.severity === 'critical' ? 'bg-rose-500' : incident.severity === 'high' ? 'bg-orange-500' : 'bg-cyan-500'}`} />
                          <div>
                            <span className="font-semibold text-slate-200 block">{incident.threatType}</span>
                            <p className="text-xs text-slate-500 truncate max-w-[250px] mt-0.5">{incident.description}</p>
                          </div>
                        </div>
                      </td>
                      <td className="py-4">
                        <Badge variant={incident.severity === 'critical' || incident.severity === 'high' ? 'danger' : 'warning'}>
                          {incident.severity}
                        </Badge>
                      </td>
                      <td className="py-4">
                        <div className="flex items-center gap-2 text-xs capitalize">
                          {incident.status === 'resolved' ? <CheckCircle className="w-3 h-3 text-emerald-400" /> : <Clock className="w-3 h-3 text-amber-400" />}
                          {incident.status}
                        </div>
                      </td>
                      <td className="py-4 font-mono text-sm">
                        {Math.round(incident.riskScore * 100)}%
                      </td>
                      <td className="py-4">
                        <Button variant="outline" size="sm" className="p-2"><Eye className="w-4 h-4" /></Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        {/* Incident Detail / Sidebar */}
        <div className="space-y-6">
          {selectedIncident ? (
            <Card className="border-cyan-500/30 animate-in slide-in-from-right-4">
              <div className="flex justify-between items-start mb-6">
                <div>
                  <h3 className="text-xl font-bold">Details</h3>
                  <p className="text-xs text-slate-500 mt-1">ID: ...{selectedIncident.id.slice(-8)}</p>
                </div>
                <button onClick={() => setSelectedIncident(null)} className="p-1 hover:bg-slate-800 rounded"><X className="w-4 h-4" /></button>
              </div>

              <div className="space-y-6">
                <div>
                  <label className="text-[10px] uppercase tracking-widest text-slate-500 font-bold block mb-1">Status</label>
                  <select 
                    value={selectedIncident.status}
                    onChange={(e) => handleUpdateStatus(selectedIncident.id, e.target.value)}
                    className="cyber-input py-1.5 text-xs"
                  >
                    <option value="open">Open</option>
                    <option value="investigating">Investigating</option>
                    <option value="resolved">Resolved</option>
                    <option value="closed">Closed</option>
                  </select>
                </div>

                <div>
                  <label className="text-[10px] uppercase tracking-widest text-slate-500 font-bold block mb-2">AI Diagnosis</label>
                  <div className="p-3 bg-slate-950 border border-slate-800 rounded-lg text-xs leading-relaxed text-slate-300">
                    {selectedIncident.aiAnalysis || "No AI analysis performed yet."}
                  </div>
                </div>

                <div>
                  <label className="text-[10px] uppercase tracking-widest text-slate-500 font-bold block mb-2">Recommendations</label>
                  <div className="space-y-2">
                    {selectedIncident.recommendations.map((rec, i) => (
                      <div key={i} className="flex gap-2 text-xs text-slate-400">
                        <div className="w-1.5 h-1.5 rounded-full bg-cyan-500 mt-1.5 flex-shrink-0" />
                        <span>{rec}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="pt-4 border-t border-slate-800 space-y-4">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500">Source IP</span>
                    <span className="font-mono text-cyan-400">{selectedIncident.sourceIp || 'N/A'}</span>
                  </div>
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500">Assigned To</span>
                    <div className="flex items-center gap-1">
                      <UserIcon className="w-3 h-3" />
                      <span>{selectedIncident.assignedTo || 'Unassigned'}</span>
                    </div>
                  </div>
                </div>
              </div>
            </Card>
          ) : (
            <Card className="text-center py-12 border-dashed border-slate-800 opacity-50">
              <ShieldAlert className="w-10 h-10 text-slate-700 mx-auto mb-4" />
              <p className="text-sm text-slate-500">Select an incident to view details and start investigation</p>
            </Card>
          )}

          <Card title="Quick Stats" icon={TrendingUp}>
            <div className="space-y-4">
              <div className="flex justify-between items-center text-sm">
                <span className="text-slate-400">Avg Resolution Time</span>
                <span className="text-slate-200">2.4h</span>
              </div>
              <div className="flex justify-between items-center text-sm">
                <span className="text-slate-400">Threat Density</span>
                <span className="text-emerald-400">Low</span>
              </div>
              <div className="w-full h-2 bg-slate-800 rounded-full mt-4 overflow-hidden">
                <div className="w-3/4 h-full bg-cyan-500 shadow-[0_0_10px_rgba(6,182,212,0.5)]" />
              </div>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default IncidentsPage;

