import React, { useEffect, useState } from 'react';
import { 
  Activity, 
  AlertTriangle, 
  ShieldCheck, 
  FileWarning, 
  ArrowUpRight,
  Clock,
  ExternalLink
} from 'lucide-react';
import { Card, Badge, Button } from '../components/UI';
import { DashboardStats } from '../types';
import { dashboardAPI } from '../services/api';
import { useNavigate } from 'react-router-dom';

const DashboardPage: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
                 
  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await dashboardAPI.stats();
        setStats(res.data);
      } catch (err) {
        console.error('Failed to fetch stats', err);
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  if (loading) return (
    <div className="flex items-center justify-center h-full">
      <div className="w-12 h-12 border-4 border-cyan-500/20 border-t-cyan-500 rounded-full animate-spin" />
    </div>
  );

  const statCards = [
    { label: 'Total Logs', value: stats?.totalLogs || 0, icon: Activity, color: 'text-cyan-400' },
    { label: 'Suspicious Events', value: stats?.suspiciousEvents || 0, icon: AlertTriangle, color: 'text-amber-400' },
    { label: 'Critical Alerts', value: stats?.criticalAlerts || 0, icon: FileWarning, color: 'text-rose-500' },
    { label: 'Investigations', value: stats?.investigations || 0, icon: ShieldCheck, color: 'text-emerald-400' },
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-700">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
            System Overview
          </h1>
          <p className="text-slate-400 mt-1">Real-time threat landscape monitoring</p>
        </div>
        <div className="flex gap-3">
          <Button variant="outline" size="sm">Download Report</Button>
          <Button size="sm">System Scan</Button>
        </div>
      </div>

      {/* Stat Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((stat, i) => (
          <Card key={i} className="hover:border-slate-700 transition-colors">
            <div className="flex justify-between items-start">
              <div>
                <p className="text-sm text-slate-500 font-medium">{stat.label}</p>
                <p className="text-3xl font-bold mt-1">{stat.value}</p>
              </div>
              <div className={`p-2 rounded-lg bg-slate-950/50 border border-slate-800 ${stat.color}`}>
                <stat.icon className="w-6 h-6" />
              </div>
            </div>
            <div className="mt-4 flex items-center gap-1 text-xs text-emerald-400">
              <ArrowUpRight className="w-3 h-3" />
              <span>+12% from last week</span>
            </div>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Recent Incidents */}
        <Card title="Critical Incidents" icon={AlertTriangle} className="lg:col-span-2">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-left border-b border-slate-800">
                  <th className="pb-4 font-semibold text-slate-400 text-sm">Threat Type</th>
                  <th className="pb-4 font-semibold text-slate-400 text-sm">Severity</th>
                  <th className="pb-4 font-semibold text-slate-400 text-sm">Risk Score</th>
                  <th className="pb-4 font-semibold text-slate-400 text-sm">Detected</th>
                  <th className="pb-4 font-semibold text-slate-400 text-sm">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/50">
                {stats?.recentIncidents?.map((incident) => (
                  <tr key={incident.id} className="group hover:bg-slate-800/30 transition-colors">
                    <td className="py-4 truncate max-w-[200px]">
                      <span className="font-medium text-slate-200">{incident.threatType}</span>
                      <p className="text-xs text-slate-500 truncate mt-1">{incident.description}</p>
                    </td>
                    <td className="py-4">
                      <Badge variant={incident.severity === 'critical' || incident.severity === 'high' ? 'danger' : 'warning'}>
                        {incident.severity}
                      </Badge>
                    </td>
                    <td className="py-4">
                      <div className="flex items-center gap-2">
                        <div className="w-16 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                          <div 
                            className={`h-full rounded-full ${incident.riskScore && incident.riskScore > 0.7 ? 'bg-rose-500' : 'bg-amber-500'}`} 
                            style={{ width: `${(incident.riskScore || 0) * 100}%` }}
                          />
                        </div>
                        <span className="text-xs font-mono">{Math.round((incident.riskScore || 0) * 100)}%</span>
                      </div>
                    </td>
                    <td className="py-4 text-xs text-slate-500">
                      <div className="flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        {new Date(incident.createdAt || '').toLocaleTimeString()}
                      </div>
                    </td>
                    <td className="py-4 text-right">
                      <button 
                        onClick={() => navigate(`/incidents`)}
                        className="p-1 px-2 text-xs bg-slate-800 hover:bg-slate-700 rounded border border-slate-700 transition-colors"
                      >
                        Investigate
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>

        {/* Recent Logs */}
        <Card title="Raw Log Stream" icon={FileWarning}>
          <div className="space-y-4">
            {stats?.recentLogs?.map((log) => (
              <div key={log.id} className="flex items-center justify-between p-3 rounded-lg bg-slate-950/50 border border-slate-800 hover:border-cyan-500/30 transition-all cursor-pointer group">
                <div className="flex items-center gap-3 overflow-hidden">
                  <div className="p-2 bg-slate-900 rounded border border-slate-800 group-hover:border-cyan-500/50">
                    <Activity className="w-4 h-4 text-cyan-400" />
                  </div>
                  <div className="overflow-hidden">
                    <p className="text-sm font-medium truncate">{log.filename}</p>
                    <p className="text-[10px] text-slate-500 uppercase tracking-wider">{log.lineCount} lines</p>
                  </div>
                </div>
                <ExternalLink className="w-4 h-4 text-slate-600 group-hover:text-cyan-400" />
              </div>
            ))}
            <Button variant="outline" className="w-full text-xs mt-2" onClick={() => navigate('/logs')}>
              View All Logs
            </Button>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default DashboardPage;

