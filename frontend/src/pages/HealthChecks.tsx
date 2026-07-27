import React, { useState, useMemo, useEffect } from "react";
import {
  Activity,
  Shield,
  Clock,
  Zap,
  Globe,
  HardDrive,
  BarChart3,
  Search,
  AlertCircle,
  CheckCircle,
  Settings,
  RefreshCw,
  UserCheck,
  List,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";

const HealthChecks: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("dormancy");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "dormancy",
        label: "Dormancy Sweeper",
        icon: <Clock size={18} className="text-primary-600" />,
        streamlitName: "Dormancy Sweeper",
      },
      {
        id: "privilege",
        label: "Privilege Footprint",
        icon: <Shield size={18} className="text-primary-600" />,
        streamlitName: "Privilege Footprint",
      },
      {
        id: "future-grants",
        label: "Future Grants",
        icon: <Zap size={18} className="text-primary-600" />,
        streamlitName: "Future Grants",
      },
      {
        id: "network",
        label: "Network Perimeter",
        icon: <Globe size={18} className="text-primary-600" />,
        streamlitName: "Network Perimeter",
      },
      {
        id: "resource",
        label: "Resource Auditor",
        icon: <HardDrive size={18} className="text-primary-600" />,
        streamlitName: "Resource Auditor",
      },
      {
        id: "dashboard",
        label: "Health Dashboard",
        icon: <BarChart3 size={18} className="text-primary-600" />,
        streamlitName: "Health Dashboard",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["4_Health_Checks"];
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

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2 flex items-center gap-3">
          <Activity className="text-primary-600" size={32} />
          Health Checks
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Automated scans for account hygiene, dormant roles, and security
          privilege footprint.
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

      <div className="space-y-8">
        {activeTab === "dormancy" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                  <Clock size={24} className="text-primary-600" />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Dormancy Configuration
                </h3>
              </div>
              <div className="space-y-6">
                <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg text-sm text-blue-700 dark:text-blue-300 border border-blue-100 dark:border-blue-800/50">
                  <p className="font-semibold mb-1">Audit Logic:</p>
                  <ul className="list-disc list-inside space-y-1 opacity-80">
                    <li>Identifies users inactive for X days</li>
                    <li>Flags roles with zero queries for Y days</li>
                    <li>Highlights stale service account credentials</li>
                  </ul>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Inactivity Threshold (Days)
                  </label>
                  <input
                    type="number"
                    defaultValue={90}
                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                  />
                </div>
                <button className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2">
                  <RefreshCw size={18} />
                  Scan Inactive Identities
                </button>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                  <List size={24} className="text-primary-600" />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Scan Results
                </h3>
              </div>
              <div className="flex flex-col items-center justify-center py-20 text-gray-400 dark:text-gray-500 bg-gray-50/50 dark:bg-gray-900/30 rounded-xl border-2 border-dashed border-gray-100 dark:border-gray-800">
                <UserCheck size={48} className="mb-3 opacity-20" />
                <p className="font-medium">No active scan results</p>
                <p className="text-xs mt-1">
                  Configure threshold and click scan to see dormant entities.
                </p>
              </div>
            </div>
          </div>
        )}

        {activeTab === "privilege" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                  <Shield size={24} className="text-primary-600" />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">
                    High-Privilege Footprint Tracker
                  </h3>
                  <p className="text-sm text-gray-500">
                    Monitoring ACCOUNTADMIN and SECURITYADMIN distribution
                  </p>
                </div>
              </div>
              <button className="px-6 py-2.5 bg-primary-600 hover:bg-primary-700 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center gap-2">
                <RefreshCw size={18} />
                Scan Privilege Distribution
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              {[
                {
                  label: "Admin Roles",
                  value: "4",
                  sub: "Users with AccountAdmin",
                  color: "text-amber-600",
                },
                {
                  label: "Oversized Roles",
                  value: "12",
                  sub: "Excessive permissions",
                  color: "text-rose-600",
                },
                {
                  label: "Consolidation Ratio",
                  value: "82%",
                  sub: "Role usage efficiency",
                  color: "text-emerald-600",
                },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800"
                >
                  <p className="text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">
                    {stat.label}
                  </p>
                  <p className={`text-2xl font-black ${stat.color}`}>
                    {stat.value}
                  </p>
                  <p className="text-[10px] text-gray-400 mt-1">{stat.sub}</p>
                </div>
              ))}
            </div>

            <div className="p-4 bg-amber-50 dark:bg-amber-900/20 rounded-lg text-sm text-amber-700 dark:text-amber-300 border border-amber-100 dark:border-amber-800/50 mb-6">
              <div className="flex gap-3">
                <AlertCircle className="shrink-0" size={18} />
                <p>
                  <strong>Warning:</strong> Multiple users identified with
                  direct ACCOUNTADMIN grants without MFA enabled. It is
                  recommended to enforce MFA for all high-privilege roles.
                </p>
              </div>
            </div>
          </div>
        )}

        {activeTab === "future-grants" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-6">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                <Zap size={24} className="text-primary-600" />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Future Grants Alignment
                </h3>
                <p className="text-sm text-gray-500">
                  Ensuring new database objects inherit correct permissions
                </p>
              </div>
            </div>
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 border border-gray-100 dark:border-gray-700 rounded-lg bg-gray-50/50 dark:bg-gray-900/30">
                  <h4 className="font-bold text-sm mb-2">Schema Coverage</h4>
                  <div className="h-2 w-full bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div className="h-full bg-primary-500 w-[94%]" />
                  </div>
                  <p className="text-[10px] text-gray-500 mt-2">
                    94% of schemas have future grants defined for managed roles.
                  </p>
                </div>
                <div className="p-4 border border-gray-100 dark:border-gray-700 rounded-lg bg-gray-50/50 dark:bg-gray-900/30">
                  <h4 className="font-bold text-sm mb-2">Misalignment Risk</h4>
                  <div className="h-2 w-full bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div className="h-full bg-rose-500 w-[12%]" />
                  </div>
                  <p className="text-[10px] text-gray-500 mt-2">
                    12 schemas found with manually overridden grants.
                  </p>
                </div>
              </div>
              <button className="w-full py-3 border-2 border-dashed border-gray-200 dark:border-gray-700 hover:border-primary-500 text-gray-500 hover:text-primary-600 font-semibold rounded-xl transition-all flex items-center justify-center gap-2">
                <Search size={18} />
                Audit Grant Alignment
              </button>
            </div>
          </div>
        )}

        {activeTab === "network" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                  <Globe size={24} className="text-primary-600" />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Network Perimeter Audit
                </h3>
              </div>
              <div className="space-y-4">
                {[
                  { label: "Active Policies", value: "3" },
                  { label: "Public Shares", value: "1" },
                  { label: "Blocked Geographies", value: "14" },
                ].map((item, i) => (
                  <div
                    key={i}
                    className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-900 rounded-lg border border-gray-100 dark:border-gray-800"
                  >
                    <span className="text-sm font-medium dark:text-gray-300">
                      {item.label}
                    </span>
                    <span className="text-sm font-bold text-primary-600">
                      {item.value}
                    </span>
                  </div>
                ))}
                <button className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 text-white font-semibold rounded-lg transition-all flex items-center justify-center gap-2">
                  <Shield size={18} />
                  Run External Exposure Scan
                </button>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
              <h4 className="text-lg font-bold mb-4 dark:text-white">
                Blocked External Access
              </h4>
              <div className="space-y-3">
                {[
                  {
                    ip: "192.168.1.1",
                    reason: "Unrecognized source",
                    time: "2 mins ago",
                  },
                  {
                    ip: "45.12.3.99",
                    reason: "High risk subnet",
                    time: "14 mins ago",
                  },
                  {
                    ip: "103.44.21.5",
                    reason: "Failed auth cascade",
                    time: "1 hour ago",
                  },
                ].map((attempt, i) => (
                  <div
                    key={i}
                    className="flex items-center justify-between text-xs p-2 border-b border-gray-50 dark:border-gray-800"
                  >
                    <span className="font-mono text-gray-500">
                      {attempt.ip}
                    </span>
                    <span className="text-rose-500 font-medium">
                      {attempt.reason}
                    </span>
                    <span className="text-gray-400">{attempt.time}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === "resource" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                <HardDrive size={24} className="text-primary-600" />
              </div>
              <h3 className="text-xl font-bold dark:text-white">
                Resource Auditor
              </h3>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="space-y-4">
                <h4 className="text-sm font-bold text-gray-500 uppercase">
                  Warehouse Efficiency
                </h4>
                <div className="p-6 bg-emerald-50/50 dark:bg-emerald-900/10 rounded-xl border border-emerald-100 dark:border-emerald-800/50">
                  <p className="text-3xl font-black text-emerald-600">92%</p>
                  <p className="text-xs text-emerald-700 dark:text-emerald-400 font-medium mt-1">
                    Optimization Score
                  </p>
                </div>
                <p className="text-xs text-gray-500">
                  Your warehouses are currently configured for high efficiency
                  with minimal auto-resume wastage.
                </p>
              </div>
              <div className="space-y-4">
                <h4 className="text-sm font-bold text-gray-500 uppercase">
                  Actions Required
                </h4>
                <div className="space-y-2">
                  <div className="flex items-center gap-3 p-3 bg-rose-50 dark:bg-rose-900/20 rounded-lg text-xs text-rose-700 dark:text-rose-300">
                    <AlertCircle size={14} />
                    <span>
                      WAREHOUSE_X: High idle-time detected (4.2 credits/day)
                    </span>
                  </div>
                  <div className="flex items-center gap-3 p-3 bg-amber-50 dark:bg-amber-900/20 rounded-lg text-xs text-amber-700 dark:text-amber-300">
                    <Settings size={14} />
                    <span>Enable Auto-Suspend for DATA_LOAD_WH</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "dashboard" && (
          <div className="space-y-8">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              {[
                {
                  label: "Overall Score",
                  value: "88/100",
                  icon: <Activity className="text-primary-600" />,
                  trend: "+4%",
                },
                {
                  label: "Open Issues",
                  value: "14",
                  icon: <AlertCircle className="text-rose-500" />,
                  trend: "-2",
                },
                {
                  label: "Auto-Remedied",
                  value: "142",
                  icon: <CheckCircle className="text-emerald-500" />,
                  trend: "+12",
                },
                {
                  label: "Next Scan",
                  value: "2h 14m",
                  icon: <Clock className="text-blue-500" />,
                  trend: "Scheduled",
                },
              ].map((metric, i) => (
                <div
                  key={i}
                  className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700"
                >
                  <div className="flex items-center justify-between mb-4">
                    <div className="p-2 bg-gray-50 dark:bg-gray-900 rounded-lg">
                      {metric.icon}
                    </div>
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-gray-100 dark:bg-gray-700 text-gray-500">
                      {metric.trend}
                    </span>
                  </div>
                  <p className="text-xs font-bold text-gray-500 uppercase tracking-widest">
                    {metric.label}
                  </p>
                  <p className="text-2xl font-black dark:text-white">
                    {metric.value}
                  </p>
                </div>
              ))}
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-8">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                  <BarChart3 size={24} className="text-primary-600" />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Security Posture Timeline
                </h3>
              </div>
              <div className="h-64 flex items-end gap-2 px-4 border-b border-l border-gray-100 dark:border-gray-800">
                {[65, 72, 68, 84, 88, 85, 92, 88].map((h, i) => (
                  <div
                    key={i}
                    className="flex-1 bg-primary-100 dark:bg-primary-900/30 rounded-t-lg transition-all hover:bg-primary-500 group relative"
                    style={{ height: `${h}%` }}
                  >
                    <div className="absolute -top-8 left-1/2 -translate-x-1/2 bg-gray-900 text-white text-[10px] py-1 px-2 rounded opacity-0 group-hover:opacity-100 transition-opacity">
                      {h}%
                    </div>
                  </div>
                ))}
              </div>
              <div className="flex justify-between mt-4 text-[10px] text-gray-400 font-bold uppercase tracking-widest px-4">
                <span>Jun 2026</span>
                <span>Jul 2026</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default HealthChecks;
