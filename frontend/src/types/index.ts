export interface LoginCredentials {
  email: string;
  password: string;
}

export interface User {
  id: string;
  name: string;
  email: string;
  role: 'admin' | 'security_analyst';
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Log {
  id: string;
  filename: string;
  content: string;
  fileType: string;
  uploadedBy?: string;
  uploadedAt: string;
  fileSize: number;
  lineCount: number;
  severity?: string;
  eventType?: string;
}

export interface Incident {
  id: string;
  severity: string;
  description: string;
  riskScore: number;
  threatType: string;
  sourceIp?: string;
  logId?: string;
  timeline: TimelineEntry[];
  recommendations: string[];
  aiAnalysis?: string;
  status: string;
  assignedTo?: string;
  createdAt: string;
  updatedAt: string;
}

export interface TimelineEntry {
  timestamp: string;
  event: string;
  severity: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  incidentId?: string;
}

export interface DashboardStats {
  totalLogs: number;
  suspiciousEvents: number;
  criticalAlerts: number;
  investigations: number;
  recentLogs: Log[];
  recentIncidents: Incident[];
}
