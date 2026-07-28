import React, { useState, useMemo, useEffect } from "react";
import {
  PieChart,
  RefreshCcw,
  Bell,
  Download,
  HeartPulse,
  User,
  Lock,
  Mail,
  BarChart3,
  ShieldAlert,
  CheckCircle2,
  AlertTriangle,
  Play,
  Shield,
  Activity,
  Settings,
  Sliders,
  MessageSquare,
  Phone,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";

const Monitoring: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("drift");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "drift",
        label: "RBAC Drift",
        icon: <RefreshCcw size={18} className="text-primary-600" />,
        streamlitName: "RBAC Drift",
      },
      {
        id: "tasks",
        label: "Task Monitoring",
        icon: <Play size={18} className="text-primary-600" />,
        streamlitName: "Task Monitoring",
      },
      {
        id: "alerts",
        label: "Alert Monitoring",
        icon: <Bell size={18} className="text-primary-600" />,
        streamlitName: "Alert Monitoring",
      },
      {
        id: "ingestion",
        label: "Data Ingestion",
        icon: <Download size={18} className="text-primary-600" />,
        streamlitName: "Data Ingestion",
      },
      {
        id: "trust",
        label: "Trust Center",
        icon: <HeartPulse size={18} className="text-primary-600" />,
        streamlitName: "Trust Center",
      },
      {
        id: "access",
        label: "Access History",
        icon: <User size={18} className="text-primary-600" />,
        streamlitName: "Access History",
      },
      {
        id: "login",
        label: "Login History",
        icon: <Lock size={18} className="text-primary-600" />,
        streamlitName: "Login History",
      },
      {
        id: "notifications",
        label: "Notifications",
        icon: <Mail size={18} className="text-primary-600" />,
        streamlitName: "Notifications",
      },
      {
        id: "config",
        label: "Configuration",
        icon: <Settings size={18} className="text-primary-600" />,
        streamlitName: "Configuration",
      },
      {
        id: "dashboard",
        label: "Dashboard",
        icon: <BarChart3 size={18} className="text-primary-600" />,
        streamlitName: "Dashboard",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["7_Monitoring"];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter(
      (tab) => pageSettings.tabs[tab.streamlitName] !== false,
    );
  }, [settings]);

  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  const renderContent = () => {
    switch (activeTab) {
      case "drift":
        return (
          <div className="space-y-6">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-xl font-bold dark:text-white flex items-center gap-2">
                    <RefreshCcw className="text-primary-600" size={24} />
                    RBAC Drift Detection
                  </h2>
                  <p className="text-sm text-gray-500 mt-1">
                    Comparing current state against security baseline
                  </p>
                </div>
                <button className="flex items-center gap-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-xl font-bold text-sm transition-all shadow-lg shadow-primary-200 dark:shadow-none">
                  <RefreshCcw size={16} />
                  Run Scan Now
                </button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div className="bg-amber-50 dark:bg-amber-900/20 p-6 rounded-2xl border border-amber-100 dark:border-amber-900/30">
                  <div className="flex items-center gap-3 text-amber-600 mb-2">
                    <ShieldAlert size={20} />
                    <span className="font-bold text-sm">Misconfigurations</span>
                  </div>
                  <p className="text-3xl font-black text-amber-700 dark:text-amber-500">
                    12
                  </p>
                  <p className="text-[10px] text-amber-600/60 mt-1">
                    +3 since last scan
                  </p>
                </div>
                <div className="bg-rose-50 dark:bg-rose-900/20 p-6 rounded-2xl border border-rose-100 dark:border-rose-900/30">
                  <div className="flex items-center gap-3 text-rose-600 mb-2">
                    <AlertTriangle size={20} />
                    <span className="font-bold text-sm">
                      Unauthorized Grants
                    </span>
                  </div>
                  <p className="text-3xl font-black text-rose-700 dark:text-rose-500">
                    4
                  </p>
                  <p className="text-[10px] text-rose-600/60 mt-1">
                    High priority items
                  </p>
                </div>
                <div className="bg-emerald-50 dark:bg-emerald-900/20 p-6 rounded-2xl border border-emerald-100 dark:border-emerald-900/30">
                  <div className="flex items-center gap-3 text-emerald-600 mb-2">
                    <CheckCircle2 size={20} />
                    <span className="font-bold text-sm">Compliance Score</span>
                  </div>
                  <p className="text-3xl font-black text-emerald-700 dark:text-emerald-500">
                    92%
                  </p>
                  <p className="text-[10px] text-emerald-600/60 mt-1">
                    Above target threshold
                  </p>
                </div>
              </div>

              <div className="overflow-hidden border border-gray-100 dark:border-gray-700 rounded-xl">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="bg-gray-50 dark:bg-gray-900 border-b border-gray-100 dark:border-gray-700">
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Object
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Type
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Issue
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Severity
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest text-right">
                        Action
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
                    {[
                      {
                        object: "ADMIN_ROLE",
                        type: "Role",
                        issue: "Shadow Admin Privileges",
                        severity: "Critical",
                      },
                      {
                        object: "SALES_DB",
                        type: "Database",
                        issue: "Public Access Enabled",
                        severity: "High",
                      },
                      {
                        object: "PII_WH",
                        type: "Warehouse",
                        issue: "Over-privileged User",
                        severity: "Medium",
                      },
                    ].map((row, i) => (
                      <tr
                        key={i}
                        className="hover:bg-gray-50 dark:hover:bg-gray-900/50 transition-colors"
                      >
                        <td className="px-6 py-4 text-sm font-bold dark:text-white">
                          {row.object}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-500">
                          {row.type}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-600 dark:text-gray-400">
                          {row.issue}
                        </td>
                        <td className="px-6 py-4">
                          <span
                            className={`px-2 py-1 rounded-md text-[10px] font-bold uppercase ${row.severity === "Critical" ? "bg-rose-100 text-rose-700" : row.severity === "High" ? "bg-amber-100 text-amber-700" : "bg-blue-100 text-blue-700"}`}
                          >
                            {row.severity}
                          </span>
                        </td>
                        <td className="px-6 py-4 text-right">
                          <button className="text-primary-600 hover:text-primary-700 font-bold text-xs transition-colors">
                            Remediate
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        );

      case "tasks":
        return (
          <div className="space-y-6">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-xl font-bold dark:text-white flex items-center gap-2">
                    <Play className="text-primary-600" size={24} />
                    Task Monitoring
                  </h2>
                  <p className="text-sm text-gray-500 mt-1">
                    Status and performance of scheduled background tasks
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
                <div className="p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                  <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                    Total Tasks
                  </p>
                  <p className="text-xl font-bold dark:text-white">24</p>
                </div>
                <div className="p-4 bg-emerald-50 dark:bg-emerald-900/20 rounded-xl border border-emerald-100 dark:border-emerald-900/30">
                  <p className="text-[10px] font-bold text-emerald-600 uppercase tracking-widest mb-1">
                    Succeeded
                  </p>
                  <p className="text-xl font-bold text-emerald-700 dark:text-emerald-500">
                    22
                  </p>
                </div>
                <div className="p-4 bg-rose-50 dark:bg-rose-900/20 rounded-xl border border-rose-100 dark:border-rose-900/30">
                  <p className="text-[10px] font-bold text-rose-600 uppercase tracking-widest mb-1">
                    Failed
                  </p>
                  <p className="text-xl font-bold text-rose-700 dark:text-rose-500">
                    1
                  </p>
                </div>
                <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-xl border border-blue-100 dark:border-blue-900/30">
                  <p className="text-[10px] font-bold text-blue-600 uppercase tracking-widest mb-1">
                    Running
                  </p>
                  <p className="text-xl font-bold text-blue-700 dark:text-blue-500">
                    1
                  </p>
                </div>
              </div>

              <div className="space-y-3">
                {[
                  {
                    name: "SEC_AUDIT_COLLECTOR",
                    status: "Succeeded",
                    duration: "45s",
                    next: "10m",
                  },
                  {
                    name: "DRIFT_DETECTION_ENGINE",
                    status: "Running",
                    duration: "2m 1s",
                    next: "Now",
                  },
                  {
                    name: "POLICY_ENFORCER",
                    status: "Failed",
                    duration: "12s",
                    next: "Manual",
                  },
                  {
                    name: "LOG_AGGREGATOR",
                    status: "Succeeded",
                    duration: "1m 30s",
                    next: "5m",
                  },
                ].map((task, i) => (
                  <div
                    key={i}
                    className="flex items-center justify-between p-4 hover:bg-gray-50 dark:hover:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 transition-colors group"
                  >
                    <div className="flex items-center gap-4">
                      <div
                        className={`p-2 rounded-lg ${task.status === "Succeeded" ? "bg-emerald-100 text-emerald-600" : task.status === "Running" ? "bg-blue-100 text-blue-600" : "bg-rose-100 text-rose-600"}`}
                      >
                        {task.status === "Succeeded" ? (
                          <CheckCircle2 size={18} />
                        ) : task.status === "Running" ? (
                          <Activity size={18} />
                        ) : (
                          <AlertTriangle size={18} />
                        )}
                      </div>
                      <div>
                        <p className="text-sm font-bold dark:text-white">
                          {task.name}
                        </p>
                        <p className="text-[10px] text-gray-500">
                          Duration: {task.duration} • Next run in {task.next}
                        </p>
                      </div>
                    </div>
                    <button className="text-primary-600 hover:text-primary-700 font-bold text-xs px-3 py-1 hover:bg-primary-50 dark:hover:bg-primary-900/20 rounded-lg transition-colors">
                      Logs
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </div>
        );

      case "alerts":
        return (
          <div className="space-y-6">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-xl font-bold dark:text-white flex items-center gap-2">
                    <Bell className="text-primary-600" size={24} />
                    Security Alerting
                  </h2>
                  <p className="text-sm text-gray-500 mt-1">
                    Managed notifications for policy violations and anomalous
                    activity
                  </p>
                </div>
              </div>

              <div className="space-y-4">
                {[
                  {
                    title: "Excessive Failed Logins",
                    category: "Auth",
                    severity: "Critical",
                    time: "5m ago",
                  },
                  {
                    title: "New Admin Role Created",
                    category: "RBAC",
                    severity: "High",
                    time: "1h ago",
                  },
                  {
                    title: "Unusual Data Export",
                    category: "Data",
                    severity: "Medium",
                    time: "3h ago",
                  },
                  {
                    title: "Network Policy Modified",
                    category: "Network",
                    severity: "High",
                    time: "1d ago",
                  },
                ].map((alert, i) => (
                  <div
                    key={i}
                    className="group flex items-start justify-between p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800 hover:border-primary-100 dark:hover:border-primary-900/30 transition-all"
                  >
                    <div className="flex gap-4">
                      <div
                        className={`mt-1 p-2 rounded-xl ${alert.severity === "Critical" ? "bg-rose-100 text-rose-600" : alert.severity === "High" ? "bg-amber-100 text-amber-600" : "bg-blue-100 text-blue-600"}`}
                      >
                        <ShieldAlert size={20} />
                      </div>
                      <div>
                        <h4 className="text-sm font-bold dark:text-white transition-colors uppercase tracking-tight">
                          {alert.title}
                        </h4>
                        <div className="flex items-center gap-3 mt-2">
                          <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest px-2 py-0.5 bg-gray-100 dark:bg-gray-800 rounded">
                            {alert.category}
                          </span>
                          <span className="text-[10px] text-gray-500">
                            {alert.time}
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="flex flex-col items-end gap-2">
                      <span
                        className={`text-[10px] font-bold uppercase ${alert.severity === "Critical" ? "text-rose-600" : alert.severity === "High" ? "text-amber-600" : "text-blue-600"}`}
                      >
                        {alert.severity}
                      </span>
                      <button className="text-[10px] font-bold px-3 py-1 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg shadow-sm hover:shadow-md transition-all">
                        Investigate
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        );

      case "ingestion":
        return (
          <div className="space-y-6">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-xl font-bold dark:text-white flex items-center gap-2">
                    <Download className="text-primary-600" size={24} />
                    Data Ingestion & Processing
                  </h2>
                  <p className="text-sm text-gray-500 mt-1">
                    Status of synchronization tasks and metadata ingestion
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                    Records Ingested
                  </p>
                  <p className="text-3xl font-bold dark:text-white">1.2M</p>
                  <p className="text-[10px] text-emerald-600 font-bold mt-1">
                    +50K last 24h
                  </p>
                </div>
                <div className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                    Pipeline Success
                  </p>
                  <p className="text-3xl font-bold text-emerald-600">100%</p>
                  <p className="text-[10px] text-emerald-600/60 mt-1">
                    All stages active
                  </p>
                </div>
                <div className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                    Last Run
                  </p>
                  <p className="text-3xl font-bold dark:text-white">2m</p>
                  <p className="text-[10px] text-gray-500 mt-1">Seconds ago</p>
                </div>
              </div>

              <div className="overflow-hidden border border-gray-100 dark:border-gray-700 rounded-xl">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="bg-gray-50 dark:bg-gray-900 border-b border-gray-100 dark:border-gray-700">
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Job
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Status
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Records
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Time
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
                    {[
                      {
                        job: "Audit Log Sync",
                        status: "Success",
                        records: "450K",
                        time: "15 min ago",
                      },
                      {
                        job: "Role Snapshot",
                        status: "Success",
                        records: "125K",
                        time: "1 hour ago",
                      },
                      {
                        job: "Privilege Scan",
                        status: "Running",
                        records: "3.2K",
                        time: "In progress",
                      },
                    ].map((job, i) => (
                      <tr
                        key={i}
                        className="hover:bg-gray-50 dark:hover:bg-gray-900/50 transition-colors"
                      >
                        <td className="px-6 py-4 text-sm font-bold dark:text-white uppercase tracking-tighter">
                          {job.job}
                        </td>
                        <td className="px-6 py-4">
                          <span
                            className={`px-2 py-1 rounded text-[10px] font-bold uppercase ${job.status === "Success" ? "bg-emerald-100 text-emerald-700" : "bg-primary-100 text-primary-700 animate-pulse"}`}
                          >
                            {job.status}
                          </span>
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-500">
                          {job.records}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-400">
                          {job.time}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        );

      case "trust":
        return (
          <div className="space-y-6">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-xl font-bold dark:text-white flex items-center gap-2">
                    <Shield className="text-primary-600" size={24} />
                    Snowflake Trust Center
                  </h2>
                  <p className="text-sm text-gray-500 mt-1">
                    Aggregated compliance findings and security posture
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-bold text-emerald-600 uppercase tracking-widest px-3 py-1 bg-emerald-100 rounded-full">
                    Secure
                  </span>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8">
                <div className="p-8 bg-gradient-to-br from-primary-600 to-indigo-600 rounded-2xl text-white shadow-sm">
                  <p className="text-primary-100 text-[10px] font-bold uppercase tracking-[0.2em] mb-4">
                    Postured Health
                  </p>
                  <p className="text-6xl font-bold mb-6 tracking-tighter">
                    94.8
                  </p>
                  <div className="space-y-3">
                    <div className="flex justify-between text-xs font-bold text-primary-100">
                      <span>Security Benchmarks</span>
                      <span>18/20 Passed</span>
                    </div>
                    <div className="w-full bg-white/20 h-2 rounded-full overflow-hidden">
                      <div
                        className="bg-white h-full"
                        style={{ width: "90%" }}
                      ></div>
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  {[
                    {
                      label: "Risk Findings",
                      value: "3",
                      sub: "Low priority",
                      color: "text-amber-600",
                    },
                    {
                      label: "Violations",
                      value: "0",
                      sub: "Compliant",
                      color: "text-emerald-600",
                    },
                    {
                      label: "Protected DBs",
                      value: "14",
                      sub: "100% coverage",
                      color: "text-blue-600",
                    },
                    {
                      label: "Active Policies",
                      value: "42",
                      sub: "Full audit",
                      color: "text-indigo-600",
                    },
                  ].map((stat, i) => (
                    <div
                      key={i}
                      className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800"
                    >
                      <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                        {stat.label}
                      </p>
                      <p className={`text-2xl font-bold ${stat.color}`}>
                        {stat.value}
                      </p>
                      <p className="text-[10px] text-gray-500 mt-1 uppercase font-bold">
                        {stat.sub}
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="space-y-4">
                <h3 className="text-sm font-bold dark:text-white uppercase tracking-widest text-gray-400">
                  Compliance Findings
                </h3>
                {[
                  {
                    finding: "Network Policy Enforcement",
                    status: "Compliant",
                    level: "Required",
                  },
                  {
                    finding: "MFA for Privileged Users",
                    status: "Partial",
                    level: "High",
                  },
                  {
                    finding: "Internal Masking Policies",
                    status: "Compliant",
                    level: "Required",
                  },
                ].map((finding, i) => (
                  <div
                    key={i}
                    className="flex items-center justify-between p-4 bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 hover:border-primary-100 transition-all"
                  >
                    <div className="flex items-center gap-3">
                      {finding.status === "Compliant" ? (
                        <CheckCircle2 className="text-emerald-500" size={18} />
                      ) : (
                        <AlertTriangle className="text-amber-500" size={18} />
                      )}
                      <span className="text-sm font-bold dark:text-white uppercase tracking-tighter">
                        {finding.finding}
                      </span>
                    </div>
                    <div className="flex items-center gap-4">
                      <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        {finding.level}
                      </span>
                      <span
                        className={`text-[10px] font-bold uppercase ${finding.status === "Compliant" ? "text-emerald-600" : "text-amber-600"}`}
                      >
                        {finding.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        );

      case "access":
        return (
          <div className="space-y-6">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-xl font-bold dark:text-white flex items-center gap-2">
                    <User className="text-primary-600" size={24} />
                    Access History & Changes
                  </h2>
                  <p className="text-sm text-gray-500 mt-1">
                    Audit log of role assignments and privilege grants
                  </p>
                </div>
              </div>

              <div className="overflow-hidden border border-gray-100 dark:border-gray-700 rounded-xl">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="bg-gray-50 dark:bg-gray-900 border-b border-gray-100 dark:border-gray-700">
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        User
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Action
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Details
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest text-right">
                        Time
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
                    {[
                      {
                        user: "john.doe",
                        action: "Role Added",
                        details: "ANALYST_READ",
                        time: "5m ago",
                      },
                      {
                        user: "jane.smith",
                        action: "Role Removed",
                        details: "ADMIN_FULL",
                        time: "30m ago",
                      },
                      {
                        user: "bob.jones",
                        action: "Grant Given",
                        details: "SCHEMA_MODIFY",
                        time: "2h ago",
                      },
                    ].map((row, i) => (
                      <tr
                        key={i}
                        className="hover:bg-gray-50 dark:hover:bg-gray-900/50 transition-colors"
                      >
                        <td className="px-6 py-4 text-sm font-bold dark:text-white">
                          {row.user}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-500 font-medium">
                          {row.action}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-400 font-mono text-[10px]">
                          {row.details}
                        </td>
                        <td className="px-6 py-4 text-right text-xs text-gray-400">
                          {row.time}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        );

      case "login":
        return (
          <div className="space-y-6">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-xl font-bold dark:text-white flex items-center gap-2">
                    <Lock className="text-primary-600" size={24} />
                    Login History & Sessions
                  </h2>
                  <p className="text-sm text-gray-500 mt-1">
                    Real-time authentication tracking and session management
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                <div className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800 flex items-center justify-between">
                  <div>
                    <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                      Active Sessions
                    </p>
                    <p className="text-4xl font-bold dark:text-white">47</p>
                  </div>
                  <Activity className="text-emerald-500" size={32} />
                </div>
                <div className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800 flex items-center justify-between">
                  <div>
                    <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                      Failed Logins (24h)
                    </p>
                    <p className="text-4xl font-bold text-rose-600">3</p>
                  </div>
                  <ShieldAlert className="text-rose-500" size={32} />
                </div>
              </div>

              <div className="overflow-hidden border border-gray-100 dark:border-gray-700 rounded-xl">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="bg-gray-50 dark:bg-gray-900 border-b border-gray-100 dark:border-gray-700">
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        User
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        IP Address
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                        Status
                      </th>
                      <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-widest text-right">
                        Time
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
                    {[
                      {
                        user: "john.doe",
                        ip: "10.0.1.50",
                        status: "Success",
                        time: "2m ago",
                      },
                      {
                        user: "jane.smith",
                        ip: "10.0.2.75",
                        status: "Success",
                        time: "15m ago",
                      },
                      {
                        user: "service-account",
                        ip: "10.0.3.100",
                        status: "Success",
                        time: "1h ago",
                      },
                    ].map((row, i) => (
                      <tr
                        key={i}
                        className="hover:bg-gray-50 dark:hover:bg-gray-900/50 transition-colors"
                      >
                        <td className="px-6 py-4 text-sm font-bold dark:text-white uppercase tracking-tighter">
                          {row.user}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-500 font-mono">
                          {row.ip}
                        </td>
                        <td className="px-6 py-4">
                          <span className="flex items-center gap-2 text-[10px] font-bold text-emerald-600 uppercase">
                            <CheckCircle2 size={12} />
                            {row.status}
                          </span>
                        </td>
                        <td className="px-6 py-4 text-right text-xs text-gray-400">
                          {row.time}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        );

      case "notifications":
        return (
          <div className="space-y-6">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-xl font-bold dark:text-white flex items-center gap-2">
                    <Mail className="text-primary-600" size={24} />
                    Alert Notifications
                  </h2>
                  <p className="text-sm text-gray-500 mt-1">
                    Configure your preferred notification channels
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {[
                  {
                    id: "email",
                    label: "Email Alerts",
                    icon: <Mail size={20} />,
                    enabled: true,
                    color: "text-blue-600",
                  },
                  {
                    id: "slack",
                    label: "Slack Notifications",
                    icon: <MessageSquare size={20} />,
                    enabled: true,
                    color: "text-purple-600",
                  },
                  {
                    id: "sms",
                    label: "SMS Alerts",
                    icon: <Phone size={20} />,
                    enabled: false,
                    color: "text-emerald-600",
                  },
                  {
                    id: "app",
                    label: "In-App Notifications",
                    icon: <Bell size={20} />,
                    enabled: true,
                    color: "text-amber-600",
                  },
                ].map((channel) => (
                  <div
                    key={channel.id}
                    className="flex items-center justify-between p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800"
                  >
                    <div className="flex items-center gap-4">
                      <div
                        className={`p-3 bg-white dark:bg-gray-800 rounded-xl shadow-sm ${channel.color}`}
                      >
                        {channel.icon}
                      </div>
                      <div>
                        <p className="text-sm font-bold dark:text-white">
                          {channel.label}
                        </p>
                        <p className="text-[10px] text-gray-500 uppercase font-bold tracking-widest">
                          {channel.enabled ? "Active" : "Inactive"}
                        </p>
                      </div>
                    </div>
                    <div className="relative inline-flex items-center cursor-pointer">
                      <input
                        type="checkbox"
                        defaultChecked={channel.enabled}
                        className="sr-only peer"
                      />
                      <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-primary-600"></div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        );

      case "config":
        return (
          <div className="space-y-6">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-xl font-bold dark:text-white flex items-center gap-2">
                    <Sliders className="text-primary-600" size={24} />
                    Monitoring & Scan Settings
                  </h2>
                  <p className="text-sm text-gray-500 mt-1">
                    Fine-tune scan frequency and data retention
                  </p>
                </div>
              </div>

              <div className="space-y-8 max-w-2xl">
                <div>
                  <div className="flex justify-between items-center mb-4">
                    <label className="text-sm font-bold dark:text-white uppercase tracking-widest">
                      Data Retention (Days)
                    </label>
                    <span className="px-3 py-1 bg-primary-50 dark:bg-primary-900/40 text-primary-600 text-xs font-bold rounded-lg">
                      30 Days
                    </span>
                  </div>
                  <input
                    type="range"
                    min="1"
                    max="90"
                    defaultValue="30"
                    className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-lg appearance-none cursor-pointer accent-primary-600"
                  />
                </div>

                <div>
                  <div className="flex justify-between items-center mb-4">
                    <label className="text-sm font-bold dark:text-white uppercase tracking-widest">
                      Alert Threshold (%)
                    </label>
                    <span className="px-3 py-1 bg-primary-50 dark:bg-primary-900/40 text-primary-600 text-xs font-bold rounded-lg">
                      80%
                    </span>
                  </div>
                  <input
                    type="range"
                    min="1"
                    max="100"
                    defaultValue="80"
                    className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-lg appearance-none cursor-pointer accent-primary-600"
                  />
                </div>

                <div>
                  <label className="block text-sm font-bold dark:text-white uppercase tracking-widest mb-4">
                    Scan Frequency
                  </label>
                  <div className="grid grid-cols-3 gap-4">
                    {["Hourly", "Daily", "Weekly"].map((freq) => (
                      <button
                        key={freq}
                        className={`px-4 py-3 rounded-xl border text-sm font-bold transition-all ${freq === "Daily" ? "bg-primary-600 text-white border-primary-600" : "bg-white dark:bg-gray-800 border-gray-100 dark:border-gray-700 dark:text-white hover:border-primary-200"}`}
                      >
                        {freq}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        );

      case "dashboard":
        return (
          <div className="space-y-8">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              {[
                {
                  label: "RBAC Drift",
                  value: "2 issues",
                  trend: "-1 ↓",
                  color: "text-amber-600",
                },
                {
                  label: "Active Alerts",
                  value: "5",
                  trend: "+1 ↑",
                  color: "text-rose-600",
                },
                {
                  label: "Health Score",
                  value: "94%",
                  trend: "+2% ↑",
                  color: "text-emerald-600",
                },
                {
                  label: "Compliance",
                  value: "96%",
                  trend: "=",
                  color: "text-blue-600",
                },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 group"
                >
                  <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                    {stat.label}
                  </p>
                  <p className={`text-2xl font-bold ${stat.color}`}>
                    {stat.value}
                  </p>
                  <p className="text-[10px] text-gray-500 mt-2 font-bold uppercase tracking-tight">
                    Trend: {stat.trend}
                  </p>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center justify-between mb-8">
                  <h3 className="text-lg font-bold dark:text-white">
                    Security Alerts Over Time
                  </h3>
                  <select className="text-[10px] font-bold uppercase tracking-widest border-none bg-gray-50 dark:bg-gray-900 rounded-lg focus:ring-0 px-4 py-2">
                    <option>Last 7 Days</option>
                    <option>Last 30 Days</option>
                  </select>
                </div>
                <div className="h-64 flex items-end gap-2 px-4">
                  {[40, 65, 30, 85, 45, 75, 50].map((h, i) => (
                    <div
                      key={i}
                      className="flex-1 bg-primary-100 dark:bg-primary-900/30 rounded-t-lg relative group transition-all"
                      style={{ height: `${h}%` }}
                    >
                      <div className="absolute -top-8 left-1/2 -translate-x-1/2 bg-gray-900 text-white text-[10px] font-bold px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
                        {h} Alerts
                      </div>
                    </div>
                  ))}
                </div>
                <div className="flex justify-between mt-4 px-4">
                  {["M", "T", "W", "T", "F", "S", "S"].map((d, i) => (
                    <span
                      key={i}
                      className="text-[10px] font-bold text-gray-400 uppercase"
                    >
                      {d}
                    </span>
                  ))}
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <h3 className="text-lg font-bold dark:text-white mb-6">
                  Recent Activity Log
                </h3>
                <div className="space-y-4">
                  {[
                    {
                      activity: "Drift Detected",
                      user: "System",
                      time: "2m ago",
                      type: "Security",
                    },
                    {
                      activity: "Policy Update",
                      user: "admin",
                      time: "15 min ago",
                      type: "Config",
                    },
                    {
                      activity: "Grant Revoked",
                      user: "interlock",
                      time: "1 hour ago",
                      type: "Access",
                    },
                    {
                      activity: "New Task Run",
                      user: "scheduler",
                      time: "2 hours ago",
                      type: "Task",
                    },
                  ].map((log, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800"
                    >
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-lg bg-white dark:bg-gray-800 shadow-sm flex items-center justify-center border border-gray-100 dark:border-gray-700">
                          <Activity size={14} className="text-primary-600" />
                        </div>
                        <div>
                          <p className="text-sm font-bold dark:text-white uppercase tracking-tight">
                            {log.activity}
                          </p>
                          <p className="text-[10px] text-gray-400 font-bold uppercase">
                            {log.user} • {log.time}
                          </p>
                        </div>
                      </div>
                      <span className="text-[10px] font-bold text-gray-300 uppercase tracking-widest">
                        {log.type}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        );

      default:
        return (
          <div className="flex flex-col items-center justify-center py-24 bg-gray-50 dark:bg-gray-900 rounded-3xl border border-dashed border-gray-200 dark:border-gray-800">
            <div className="w-20 h-20 bg-white dark:bg-gray-800 rounded-3xl shadow-sm flex items-center justify-center mb-6">
              <PieChart
                className="text-gray-200 dark:text-gray-700"
                size={40}
              />
            </div>
            <h3 className="text-xl font-bold dark:text-white mb-2 uppercase tracking-tighter">
              In Progress
            </h3>
            <p className="text-sm text-gray-500 max-w-sm text-center px-10 font-medium">
              The content for{" "}
              <span className="font-bold text-primary-600 uppercase">
                {activeTab}
              </span>{" "}
              is currently being prepared.
            </p>
          </div>
        );
    }
  };

  return (
    <div className="pb-12">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2 flex items-center gap-3">
          <PieChart className="text-primary-600" size={32} />
          Monitoring & Observability
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Real-time security drift detection, automated health scoring, and
          critical governance auditing.
        </p>
      </div>

      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-6 py-4 text-sm whitespace-nowrap border-b-2 transition-all duration-200 ${
              activeTab === tab.id
                ? "border-primary-600 text-primary-600"
                : "border-transparent text-gray-400 hover:text-gray-600 hover:border-gray-300"
            }`}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      <div className="min-h-[400px]">{renderContent()}</div>
    </div>
  );
};

export default Monitoring;
