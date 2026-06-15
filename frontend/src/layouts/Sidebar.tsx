import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Upload, AlertTriangle, MessageSquare, FileText, LogOut } from 'lucide-react';
import { useAuth } from '../hooks/useAuth.tsx';

export default function Sidebar() {
  const { logout } = useAuth();
  return (
    <aside className="w-64 bg-sentinel-card border-r border-sentinel-border flex flex-col">
      <div className="p-5 border-b border-sentinel-border">
        <h1 className="text-xl font-bold text-sentinel-primary tracking-tight">
          Sentinel AI
        </h1>
        <p className="text-xs text-sentinel-muted mt-1">Cybersecurity Platform</p>
      </div>
      <nav className="flex-1 p-3 space-y-1">
        {[
          { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
          { to: '/logs', icon: Upload, label: 'Log Upload' },
          { to: '/incidents', icon: AlertTriangle, label: 'Incidents' },
          { to: '/ai-chat', icon: MessageSquare, label: 'AI Assistant' },
          { to: '/reports', icon: FileText, label: 'Reports' },
        ].map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-sentinel-primary/20 text-sentinel-primary'
                  : 'text-sentinel-muted hover:text-sentinel-text hover:bg-sentinel-border/40'
              }`
            }
          >
            <item.icon size={18} />
            {item.label}
          </NavLink>
        ))}
      </nav>
      <div className="p-3 border-t border-sentinel-border">
        <button
          onClick={logout}
          className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-sentinel-muted hover:text-sentinel-danger hover:bg-red-500/10 transition-colors w-full"
        >
          <LogOut size={18} />
          Logout
        </button>
      </div>
    </aside>
  );
}
