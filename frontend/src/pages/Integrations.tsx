import React, { useState, useMemo, useEffect } from "react";
import {
  Link2,
  Bell,
  BarChart2,
  Shield,
  Anchor,
  Key,
  Scroll,
  Globe,
  CheckCircle,
  Settings,
  ClipboardList,
  RefreshCcw,
  AlertTriangle,
  ShieldCheck,
  Lock,
  RefreshCw,
  Activity,
  Play,
  Settings2,
  ChevronRight,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";

const Integrations: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("notifications");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "notifications",
        label: "Notifications",
        icon: <Bell size={18} className="text-primary-600" />,
        streamlitName: "Notifications",
      },
      {
        id: "data-tools",
        label: "Data Tools",
        icon: <BarChart2 size={18} className="text-primary-600" />,
        streamlitName: "Data Tools",
      },
      {
        id: "idp",
        label: "Identity Providers",
        icon: <Shield size={18} className="text-primary-600" />,
        streamlitName: "Identity Providers",
      },
      {
        id: "webhooks",
        label: "Custom Webhooks",
        icon: <Anchor size={18} className="text-primary-600" />,
        streamlitName: "Custom Webhooks",
      },
      {
        id: "credentials",
        label: "Credentials",
        icon: <Key size={18} className="text-primary-600" />,
        streamlitName: "Credentials",
      },
      {
        id: "certificates",
        label: "Keys & Certificates",
        icon: <Scroll size={18} className="text-primary-600" />,
        streamlitName: "Keys & Certificates",
      },
      {
        id: "network-rules",
        label: "Network Rules",
        icon: <Globe size={18} className="text-primary-600" />,
        streamlitName: "Network Rules",
      },
      {
        id: "testing",
        label: "Testing",
        icon: <CheckCircle size={18} className="text-primary-600" />,
        streamlitName: "Testing",
      },
      {
        id: "config",
        label: "Configuration",
        icon: <Settings size={18} className="text-primary-600" />,
        streamlitName: "Configuration",
      },
      {
        id: "audit",
        label: "Audit Log",
        icon: <ClipboardList size={18} className="text-primary-600" />,
        streamlitName: "Audit Log",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["8_Integrations"];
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
          <Link2 className="text-primary-600" size={32} />
          External Integrations
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Connect InterLock to external tools, notifications, and identity
          providers.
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
        {activeTab === "notifications" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Bell size={24} />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Notification Channels
                </h3>
              </div>
              <div className="space-y-4">
                {[
                  {
                    name: "Slack",
                    status: "Connected",
                    desc: "#security-alerts channel",
                  },
                  {
                    name: "Email",
                    status: "Enabled",
                    desc: "security-team@company.com",
                  },
                  {
                    name: "Microsoft Teams",
                    status: "Not Configured",
                    desc: "Connect for real-time webhooks",
                  },
                ].map((channel, i) => (
                  <div
                    key={i}
                    className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl"
                  >
                    <div>
                      <p className="font-bold text-sm dark:text-white">
                        {channel.name}
                      </p>
                      <p className="text-xs text-gray-500">{channel.desc}</p>
                    </div>
                    <span
                      className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${channel.status === "Not Configured" ? "bg-gray-200 text-gray-500" : "bg-green-100 text-green-600"}`}
                    >
                      {channel.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <h3 className="text-lg font-bold mb-4 dark:text-white">
                Alert Sensitivity
              </h3>
              <div className="space-y-6">
                <div>
                  <div className="flex justify-between mb-2">
                    <span className="text-xs font-bold text-gray-500 uppercase">
                      Critical Violations
                    </span>
                    <span className="text-xs font-bold text-primary-600">
                      Immediate
                    </span>
                  </div>
                  <div className="h-2 w-full bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div className="h-full bg-primary-500 w-full" />
                  </div>
                </div>
                <div>
                  <div className="flex justify-between mb-2">
                    <span className="text-xs font-bold text-gray-500 uppercase">
                      Daily Digest
                    </span>
                    <span className="text-xs font-bold text-primary-600">
                      8:00 AM UTC
                    </span>
                  </div>
                  <div className="h-2 w-full bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div className="h-full bg-primary-500 w-[60%]" />
                  </div>
                </div>
                <button className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 transition-all">
                  Update Preferences
                </button>
              </div>
            </div>
          </div>
        )}

        {activeTab === "notifications" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Bell size={24} />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Notification Channels
                </h3>
              </div>

              <div className="mb-6">
                <label className="block text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-2">
                  Primary Integration
                </label>
                <select className="w-full bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 dark:text-white">
                  <option>Slack</option>
                  <option>Microsoft Teams</option>
                  <option>Email (SMTP)</option>
                </select>
              </div>

              <div className="space-y-4">
                <div className="p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-700">
                  <h4 className="text-xs font-bold dark:text-white mb-4">
                    Connection Parameters
                  </h4>
                  <div className="space-y-3">
                    <input
                      type="text"
                      placeholder="Workspace URL"
                      className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 text-xs outline-none focus:ring-2 focus:ring-primary-500/20"
                    />
                    <input
                      type="text"
                      placeholder="Channel (#alerts)"
                      className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 text-xs outline-none focus:ring-2 focus:ring-primary-500/20"
                    />
                    <input
                      type="password"
                      placeholder="Webhook URL"
                      className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 text-xs outline-none focus:ring-2 focus:ring-primary-500/20"
                    />
                  </div>
                </div>
                <button className="w-full py-2 bg-primary-50 dark:bg-primary-900/20 text-primary-600 font-bold rounded-lg text-xs hover:bg-primary-100 transition-all">
                  Test Connection
                </button>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <h3 className="text-lg font-bold mb-4 dark:text-white">
                Integration Health
              </h3>
              <div className="grid grid-cols-1 gap-4 mb-6">
                {[
                  {
                    label: "Status",
                    value: "Connected",
                    color: "text-emerald-600",
                  },
                  {
                    label: "Last Used",
                    value: "2 mins ago",
                    color: "text-primary-600",
                  },
                  {
                    label: "Volume (30d)",
                    value: "247 alerts",
                    color: "text-gray-900 dark:text-white",
                  },
                ].map((stat, i) => (
                  <div
                    key={i}
                    className="flex justify-between items-center p-4 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl"
                  >
                    <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                      {stat.label}
                    </span>
                    <span className={`text-sm font-black ${stat.color}`}>
                      {stat.value}
                    </span>
                  </div>
                ))}
              </div>
              <button className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 transition-all">
                Save Notification Config
              </button>
            </div>
          </div>
        )}

        {activeTab === "data-tools" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <BarChart2 size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Data Tool Integrations
                </h3>
                <p className="text-sm text-gray-500">
                  Sync roles and metadata with external transformation and BI
                  tools
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="space-y-6">
                <div>
                  <label className="block text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-2">
                    Select Tool
                  </label>
                  <select className="w-full bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 dark:text-white">
                    <option>dbt Cloud</option>
                    <option>Tableau</option>
                    <option>Matillion</option>
                    <option>Looker</option>
                  </select>
                </div>

                <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <h4 className="text-xs font-bold dark:text-white mb-4">
                    Job & Sync Options
                  </h4>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <span className="text-xs text-gray-500">
                        Auto-create dbt roles
                      </span>
                      <div className="w-8 h-4 bg-primary-500 rounded-full cursor-pointer relative">
                        <div className="absolute right-1 top-1 w-2 h-2 bg-white rounded-full" />
                      </div>
                    </div>
                    <button className="w-full py-2 bg-primary-600 text-white font-bold rounded-lg text-xs hover:bg-primary-700 transition-all">
                      Trigger Manual Job Run
                    </button>
                  </div>
                </div>
              </div>

              <div className="bg-gray-50 dark:bg-gray-900 p-8 rounded-2xl border border-gray-100 dark:border-gray-800">
                <h4 className="text-sm font-bold dark:text-white mb-6">
                  Synchronization Stats
                </h4>
                <div className="space-y-6">
                  <div className="flex justify-between items-end">
                    <div>
                      <p className="text-[10px] font-bold text-gray-400 uppercase mb-1">
                        Last Sync
                      </p>
                      <p className="text-sm font-black dark:text-white">
                        1 hour ago
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="text-[10px] font-bold text-gray-400 uppercase mb-1">
                        Success Rate
                      </p>
                      <p className="text-sm font-black text-emerald-600">
                        45/45 (100%)
                      </p>
                    </div>
                  </div>
                  <div className="h-2 w-full bg-white dark:bg-gray-800 rounded-full overflow-hidden">
                    <div className="h-full bg-emerald-500 w-full" />
                  </div>
                  <button className="w-full py-3 border-2 border-primary-600 text-primary-600 font-bold rounded-xl hover:bg-primary-50 transition-all">
                    View Sync Logs
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "idp" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Shield size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Identity Provider (IdP)
                </h3>
                <p className="text-sm text-gray-500">
                  SSO management and automated SCIM provisioning
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              {[
                { label: "Azure Entra ID", status: "Active", icon: "🔵" },
                { label: "Okta", status: "Standby", icon: "🔘" },
                { label: "SCIM v2.0", status: "Enabled", icon: "⚡" },
              ].map((idp, i) => (
                <div
                  key={i}
                  className={`p-6 rounded-2xl border transition-all ${idp.status === "Active" ? "bg-primary-50 dark:bg-primary-900/20 border-primary-100 dark:border-primary-800" : "bg-gray-50 dark:bg-gray-900 border-gray-100 dark:border-gray-800"}`}
                >
                  <div className="text-2xl mb-2">{idp.icon}</div>
                  <p className="text-sm font-bold dark:text-white">
                    {idp.label}
                  </p>
                  <p
                    className={`text-[10px] font-bold uppercase mt-1 ${idp.status === "Active" ? "text-primary-600" : "text-gray-400"}`}
                  >
                    {idp.status}
                  </p>
                </div>
              ))}
            </div>

            <div className="bg-gray-100 dark:bg-gray-900/50 rounded-2xl p-6">
              <div className="flex flex-col md:flex-row gap-8">
                <div className="flex-1 space-y-4">
                  <h4 className="text-xs font-bold text-gray-400 uppercase">
                    Sync Settings
                  </h4>
                  <div className="space-y-3">
                    <div className="flex items-center gap-3">
                      <div className="w-4 h-4 rounded border border-primary-500 bg-primary-500 flex items-center justify-center text-white text-[10px]">
                        ✓
                      </div>
                      <span className="text-xs dark:text-gray-300">
                        Auto-sync users from directory
                      </span>
                    </div>
                    <div className="flex items-center gap-3">
                      <div className="w-4 h-4 rounded border border-primary-500 bg-primary-500 flex items-center justify-center text-white text-[10px]">
                        ✓
                      </div>
                      <span className="text-xs dark:text-gray-300">
                        Map groups to Snowflake functional roles
                      </span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center">
                  <button className="px-8 py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all flex items-center gap-2">
                    <Shield size={18} />
                    Sync Azure Directory
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "webhooks" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Anchor size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Custom Webhooks
                </h3>
                <p className="text-sm text-gray-500">
                  Configure event-driven triggers and integration endpoints
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="space-y-6">
                <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <h4 className="text-xs font-bold dark:text-white mb-4 uppercase tracking-widest">
                    Webhook Builder
                  </h4>
                  <div className="space-y-4">
                    <input
                      type="text"
                      placeholder="Webhook Name (e.g., role_change_notifier)"
                      className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-2 text-sm outline-none focus:ring-2 focus:ring-primary-500/20"
                    />
                    <input
                      type="text"
                      placeholder="Target URL (https://api.company.com/webhooks)"
                      className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-2 text-sm outline-none focus:ring-2 focus:ring-primary-500/20"
                    />
                    <select className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-2 text-sm outline-none focus:ring-2 focus:ring-primary-500/20">
                      <option>Bearer Token</option>
                      <option>API Key</option>
                      <option>OAuth 2.0</option>
                      <option>None</option>
                    </select>
                    <textarea
                      placeholder="JSON Body Template..."
                      className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-2 text-xs font-mono h-24 outline-none focus:ring-2 focus:ring-primary-500/20"
                      defaultValue='{"role":+"{{role}}",+"user":+"{{user}}",+"timestamp":+"{{timestamp}}"}'
                    />
                    <button className="w-full py-2 bg-primary-50 dark:bg-primary-900/20 text-primary-600 font-bold rounded-lg text-xs hover:bg-primary-100 transition-all">
                      Test Webhook Delivery
                    </button>
                    <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all">
                      Save Webhook
                    </button>
                  </div>
                </div>
              </div>

              <div className="space-y-6">
                <h4 className="text-sm font-bold dark:text-white mb-4">
                  Event Triggers
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {[
                    { label: "Role Created", active: true },
                    { label: "Role Modified", active: true },
                    { label: "Role Deleted", active: false },
                    { label: "User Provisioned", active: true },
                    { label: "User Deprovisioned", active: false },
                    { label: "SoD Exception", active: true },
                    { label: "Alert Raised", active: true },
                  ].map((trigger, i) => (
                    <div
                      key={i}
                      className="flex items-center gap-3 p-3 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800"
                    >
                      <div
                        className={`w-4 h-4 rounded border flex items-center justify-center text-[10px] ${trigger.active ? "bg-primary-500 border-primary-500 text-white" : "bg-white dark:bg-gray-800 border-gray-300"}`}
                      >
                        {trigger.active && "✓"}
                      </div>
                      <span className="text-xs font-medium dark:text-gray-300">
                        {trigger.label}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "credentials" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Key size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Credential Management
                </h3>
                <p className="text-sm text-gray-500">
                  Secure storage and automated rotation for integration secrets
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800 overflow-hidden">
                <h4 className="p-6 text-xs font-bold dark:text-white uppercase border-b border-gray-100 dark:border-gray-800">
                  Active Credentials
                </h4>
                <div className="divide-y divide-gray-100 dark:divide-gray-800">
                  {[
                    {
                      name: "slack_webhook",
                      type: "Webhook",
                      status: "Active",
                      color: "text-emerald-500",
                    },
                    {
                      name: "dbt_api_token",
                      type: "API Token",
                      status: "Active",
                      color: "text-emerald-500",
                    },
                    {
                      name: "tableau_api_key",
                      type: "API Token",
                      status: "35 days left",
                      color: "text-amber-500",
                    },
                    {
                      name: "okta_token",
                      type: "API Token",
                      status: "EXPIRED",
                      color: "text-rose-500",
                    },
                  ].map((cred, i) => (
                    <div
                      key={i}
                      className="px-6 py-4 flex justify-between items-center hover:bg-white dark:hover:bg-gray-800 transition-colors"
                    >
                      <div>
                        <p className="text-sm font-bold dark:text-white font-mono">
                          {cred.name}
                        </p>
                        <p className="text-[10px] text-gray-400">{cred.type}</p>
                      </div>
                      <span
                        className={`text-[10px] font-black uppercase ${cred.color}`}
                      >
                        {cred.status}
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="space-y-6">
                <div className="p-6 bg-rose-50 dark:bg-rose-900/10 rounded-2xl border border-rose-100 dark:border-rose-900/30">
                  <div className="flex items-center gap-3 mb-2">
                    <AlertTriangle className="text-rose-600" size={20} />
                    <h4 className="font-bold text-rose-900 dark:text-rose-400">
                      Rotation Alert
                    </h4>
                  </div>
                  <p className="text-xs text-rose-800 dark:text-rose-500">
                    The <strong>okta_token</strong> has expired and{" "}
                    <strong>tableau_api_key</strong> needs rotation in 35 days.
                  </p>
                </div>

                <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <h4 className="text-xs font-bold dark:text-white uppercase mb-4">
                    Rotate Secret
                  </h4>
                  <select className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-2 text-sm outline-none mb-4">
                    <option>okta_token</option>
                    <option>tableau_api_key</option>
                  </select>
                  <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all flex items-center justify-center gap-2">
                    <RefreshCcw size={16} />
                    Rotate Selected Credential
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "audit" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <ClipboardList size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Integration Audit Log
                </h3>
                <p className="text-sm text-gray-500">
                  History of all secret access, API calls, and configuration
                  changes
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 mb-8">
              <div className="lg:col-span-3">
                <div className="bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800 overflow-hidden">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-white dark:bg-gray-800 text-gray-400 uppercase font-bold border-b border-gray-100 dark:border-gray-800">
                      <tr>
                        <th className="px-6 py-4">Timestamp</th>
                        <th className="px-6 py-4">Event</th>
                        <th className="px-6 py-4">Integration</th>
                        <th className="px-6 py-4">status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                      {[
                        {
                          time: "2026-06-05 10:30",
                          event: "Credential accessed",
                          integration: "Slack",
                          status: "Success",
                        },
                        {
                          time: "2026-06-05 10:15",
                          event: "Integration called",
                          integration: "dbt Cloud",
                          status: "Success",
                        },
                        {
                          time: "2026-06-05 09:45",
                          event: "Token rotated",
                          integration: "Azure Entra",
                          status: "Success",
                        },
                        {
                          time: "2026-06-05 09:00",
                          event: "Config changed",
                          integration: "Teams",
                          status: "Success",
                        },
                      ].map((log, i) => (
                        <tr
                          key={i}
                          className="hover:bg-white dark:hover:bg-gray-800 transition-colors"
                        >
                          <td className="px-6 py-4 font-mono text-gray-400">
                            {log.time}
                          </td>
                          <td className="px-6 py-4 font-bold dark:text-white">
                            {log.event}
                          </td>
                          <td className="px-6 py-4 text-gray-500">
                            {log.integration}
                          </td>
                          <td className="px-6 py-4">
                            <span className="px-2 py-0.5 bg-emerald-100 text-emerald-600 rounded-full font-bold uppercase text-[10px]">
                              {log.status}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="space-y-6">
                <div className="p-6 bg-white dark:bg-gray-800 border border-gray-100 dark:border-gray-700 rounded-2xl shadow-sm">
                  <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-4">
                    Filters
                  </h4>
                  <div className="space-y-4">
                    <select className="w-full bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-2 text-xs focus:outline-none">
                      <option>All Events</option>
                      <option>Credential Access</option>
                      <option>API Calls</option>
                      <option>Rotations</option>
                    </select>
                    <div className="space-y-2">
                      <p className="text-[10px] text-gray-400 font-bold uppercase">
                        Date Range
                      </p>
                      <div className="p-2 bg-gray-50 dark:bg-gray-900 rounded-lg text-xs dark:text-gray-300">
                        Last 30 Days
                      </div>
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-1 gap-4">
                  {[
                    {
                      label: "Total Events",
                      value: "847",
                      color: "text-primary-600",
                    },
                    {
                      label: "Success Rate",
                      value: "99.8%",
                      color: "text-emerald-600",
                    },
                  ].map((stat, i) => (
                    <div
                      key={i}
                      className="p-4 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl"
                    >
                      <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                        {stat.label}
                      </p>
                      <p className={`text-xl font-black ${stat.color}`}>
                        {stat.value}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "network-rules" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Globe size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Network Rules
                </h3>
                <p className="text-sm text-gray-500">
                  External access configuration and egress traffic policies
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="space-y-6">
                <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <h4 className="text-xs font-bold dark:text-white mb-4 uppercase tracking-widest">
                    Egress Destinations
                  </h4>
                  <textarea
                    className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-3 text-xs font-mono h-32 outline-none mb-4"
                    defaultValue={
                      "api.slack.com\napi.dbt.com\ntableau.company.com\napi.okta.com"
                    }
                  />
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-[10px] font-bold text-gray-400 uppercase mb-2">
                        Ports
                      </label>
                      <div className="flex flex-wrap gap-2">
                        {[443, 80, 8443].map((port) => (
                          <span
                            key={port}
                            className="px-2 py-1 bg-primary-600 text-white text-[10px] font-bold rounded"
                          >
                            :{port}
                          </span>
                        ))}
                      </div>
                    </div>
                    <div>
                      <label className="block text-[10px] font-bold text-gray-400 uppercase mb-2">
                        Protocols
                      </label>
                      <div className="flex flex-wrap gap-2">
                        {["HTTPS"].map((p) => (
                          <span
                            key={p}
                            className="px-2 py-1 bg-primary-600 text-white text-[10px] font-bold rounded"
                          >
                            {p}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
                <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all">
                  Apply Network Rules
                </button>
              </div>

              <div className="space-y-6">
                <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <h4 className="text-xs font-bold dark:text-white mb-4 uppercase tracking-widest">
                    Active Rule Enforcement
                  </h4>
                  <div className="space-y-4">
                    {[
                      { name: "slack_api_access", dest: "api.slack.com" },
                      { name: "dbt_api_access", dest: "api.dbt.com" },
                      {
                        name: "tableau_api_access",
                        dest: "tableau.company.com",
                      },
                    ].map((rule, i) => (
                      <div
                        key={i}
                        className="flex justify-between items-center p-3 bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700"
                      >
                        <div>
                          <p className="text-xs font-bold dark:text-white">
                            {rule.name}
                          </p>
                          <p className="text-[10px] text-gray-400 font-mono">
                            {rule.dest}
                          </p>
                        </div>
                        <span className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse" />
                      </div>
                    ))}
                  </div>
                </div>

                <div className="p-6 bg-white dark:bg-gray-800 border-2 border-dashed border-gray-200 dark:border-gray-700 rounded-2xl">
                  <p className="text-[10px] font-bold text-gray-400 uppercase mb-2 text-center">
                    Rate Limit Threshold
                  </p>
                  <div className="h-2 bg-gray-100 dark:bg-gray-900 rounded-full mb-4 overflow-hidden">
                    <div className="h-full bg-primary-500 w-[20%]" />
                  </div>
                  <p className="text-center text-xs font-bold dark:text-white">
                    100 req/min{" "}
                    <span className="text-gray-400 font-normal">
                      per destination
                    </span>
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "certificates" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <ShieldCheck size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Keys & Certificates
                </h3>
                <p className="text-sm text-gray-500">
                  Manage private keys, RSA key pairs, and TLS certificates
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="space-y-6">
                <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <h4 className="text-xs font-bold dark:text-white mb-4 uppercase tracking-widest">
                    Key Pair Management
                  </h4>
                  <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all flex items-center justify-center gap-2 mb-6">
                    <Lock size={18} />
                    Generate RSA 2048 Key Pair
                  </button>

                  <div className="space-y-4">
                    <p className="text-[10px] font-bold text-gray-400 uppercase">
                      Active Key Pairs
                    </p>
                    <div className="divide-y divide-gray-100 dark:divide-gray-800">
                      {[
                        {
                          id: "KEY-001",
                          created: "2026-03-15",
                          status: "Active",
                          usage: "2 apps",
                        },
                        {
                          id: "KEY-002",
                          created: "2026-04-20",
                          status: "Active",
                          usage: "1 app",
                        },
                        {
                          id: "KEY-003",
                          created: "2026-05-10",
                          status: "Staging",
                          usage: "Rotation",
                        },
                      ].map((key, i) => (
                        <div
                          key={i}
                          className="py-3 flex justify-between items-center text-xs"
                        >
                          <div>
                            <span className="font-mono font-bold dark:text-white">
                              {key.id}
                            </span>
                            <span className="text-gray-400 ml-2">
                              ({key.created})
                            </span>
                          </div>
                          <div className="flex items-center gap-3">
                            <span className="text-gray-500">{key.usage}</span>
                            <span
                              className={`font-bold uppercase text-[10px] ${key.status === "Active" ? "text-emerald-500" : "text-amber-500"}`}
                            >
                              {key.status}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              <div className="space-y-6">
                <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <h4 className="text-xs font-bold dark:text-white mb-4 uppercase tracking-widest">
                    TLS Certificates
                  </h4>
                  <div className="space-y-4 mb-6">
                    {[
                      {
                        domain: "slack.company.com",
                        days: 0,
                        status: "EXPIRED",
                      },
                      {
                        domain: "dbt.company.com",
                        days: 256,
                        status: "Active",
                      },
                      {
                        domain: "tableau.company.com",
                        days: 210,
                        status: "Active",
                      },
                    ].map((cert, i) => (
                      <div
                        key={i}
                        className="flex justify-between items-center p-3 bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700"
                      >
                        <div>
                          <p className="text-xs font-bold dark:text-white">
                            {cert.domain}
                          </p>
                          <p
                            className={`text-[10px] ${cert.days === 0 ? "text-rose-500" : "text-gray-400"}`}
                          >
                            {cert.days === 0
                              ? "Expired today"
                              : `${cert.days} days remaining`}
                          </p>
                        </div>
                        <span
                          className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${cert.status === "Active" ? "bg-emerald-100 text-emerald-600" : "bg-rose-100 text-rose-600"}`}
                        >
                          {cert.status}
                        </span>
                      </div>
                    ))}
                  </div>
                  <button className="w-full py-2 bg-primary-50 dark:bg-primary-900/20 text-primary-600 font-bold rounded-lg text-xs hover:bg-primary-100 transition-all flex items-center justify-center gap-2">
                    <RefreshCw size={14} />
                    Auto-Renew Expired Certificates
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "testing" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Activity size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Integration Testing
                </h3>
                <p className="text-sm text-gray-500">
                  Validate connectivity and verify endpoint configuration
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
              <div className="lg:col-span-1 space-y-6">
                <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <label className="block text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-2">
                    Integration
                  </label>
                  <select className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-2 text-sm outline-none mb-4">
                    <option>Slack</option>
                    <option>dbt Cloud</option>
                    <option>Tableau</option>
                    <option>Azure Entra</option>
                  </select>
                  <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all flex items-center justify-center gap-2">
                    <Play size={16} />
                    Run Connectivity Test
                  </button>
                </div>

                <div className="space-y-4">
                  {[
                    {
                      label: "Status",
                      value: "Healthy",
                      color: "text-emerald-500",
                    },
                    {
                      label: "Latency",
                      value: "245ms",
                      color: "text-primary-600",
                    },
                  ].map((stat, i) => (
                    <div
                      key={i}
                      className="p-4 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl"
                    >
                      <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                        {stat.label}
                      </p>
                      <p className={`text-xl font-black ${stat.color}`}>
                        {stat.value}
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="lg:col-span-2">
                <div className="bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800 overflow-hidden">
                  <h4 className="p-6 text-xs font-bold dark:text-white uppercase border-b border-gray-100 dark:border-gray-800">
                    Integration Test History
                  </h4>
                  <table className="w-full text-left text-xs">
                    <thead className="bg-white dark:bg-gray-800 text-gray-400 uppercase font-bold border-b border-gray-100 dark:border-gray-800">
                      <tr>
                        <th className="px-6 py-4">Integration</th>
                        <th className="px-6 py-4">Timestamp</th>
                        <th className="px-6 py-4">Latency</th>
                        <th className="px-6 py-4">Result</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                      {[
                        {
                          name: "Slack",
                          time: "10:30 AM",
                          latency: "245ms",
                          status: "Pass",
                        },
                        {
                          name: "dbt Cloud",
                          time: "09:15 AM",
                          latency: "420ms",
                          status: "Pass",
                        },
                        {
                          name: "Tableau",
                          time: "Yesterday",
                          latency: "380ms",
                          status: "Pass",
                        },
                        {
                          name: "Azure Entra",
                          time: "Yesterday",
                          latency: "310ms",
                          status: "Pass",
                        },
                      ].map((test, i) => (
                        <tr
                          key={i}
                          className="hover:bg-white dark:hover:bg-gray-800 transition-colors"
                        >
                          <td className="px-6 py-4 font-bold dark:text-white">
                            {test.name}
                          </td>
                          <td className="px-6 py-4 text-gray-400">
                            {test.time}
                          </td>
                          <td className="px-6 py-4 font-mono text-gray-500">
                            {test.latency}
                          </td>
                          <td className="px-6 py-4">
                            <span className="px-2 py-0.5 bg-emerald-100 text-emerald-600 rounded-full font-bold uppercase text-[10px]">
                              Pass
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "config" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Settings2 size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Wizard Configuration
                </h3>
                <p className="text-sm text-gray-500">
                  Step-by-step setup for new integration types
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
              <div className="lg:col-span-1 space-y-6">
                <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                  <div className="flex flex-col gap-4 mb-8">
                    {[
                      { step: 1, label: "Select Type", complete: true },
                      { step: 2, label: "Configure", active: true },
                      { step: 3, label: "Test Connection" },
                      { step: 4, label: "Advanced Settings" },
                      { step: 5, label: "Finish" },
                    ].map((step, i) => (
                      <div key={i} className="flex items-center gap-3">
                        <div
                          className={`w-6 h-6 rounded-full flex items-center justify-center text-[10px] font-bold ${step.complete ? "bg-emerald-500 text-white" : step.active ? "bg-primary-600 text-white" : "bg-gray-200 dark:bg-gray-700 text-gray-400"}`}
                        >
                          {step.complete ? "✓" : step.step}
                        </div>
                        <span
                          className={`text-xs font-bold ${step.active ? "text-primary-600" : "text-gray-400"}`}
                        >
                          {step.label}
                        </span>
                      </div>
                    ))}
                  </div>

                  <div className="space-y-4">
                    <label className="block text-[10px] font-bold text-gray-400 uppercase">
                      Integration Type
                    </label>
                    <select className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-2 text-sm outline-none">
                      <option>Slack</option>
                      <option>Microsoft Teams</option>
                      <option>dbt Cloud</option>
                      <option>Azure Entra ID</option>
                    </select>
                    <input
                      type="password"
                      placeholder="API Token / Connection URL"
                      className="w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-2 text-sm outline-none"
                    />
                    <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all flex items-center justify-center gap-2">
                      Save & Continue
                      <ChevronRight size={16} />
                    </button>
                  </div>
                </div>
              </div>

              <div className="lg:col-span-2">
                <div className="bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800 overflow-hidden">
                  <h4 className="p-6 text-xs font-bold dark:text-white uppercase border-b border-gray-100 dark:border-gray-800">
                    Status Dashboard
                  </h4>
                  <table className="w-full text-left text-xs">
                    <thead className="bg-white dark:bg-gray-800 text-gray-400 uppercase font-bold border-b border-gray-100 dark:border-gray-800">
                      <tr>
                        <th className="px-6 py-4">Integration</th>
                        <th className="px-6 py-4">Status</th>
                        <th className="px-6 py-4">Last Success</th>
                        <th className="px-6 py-4 text-right">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                      {[
                        {
                          name: "Slack",
                          status: "Connected",
                          time: "2 min ago",
                        },
                        {
                          name: "dbt Cloud",
                          status: "Connected",
                          time: "1 hour ago",
                        },
                        {
                          name: "Tableau",
                          status: "Configured",
                          time: "4 hours ago",
                        },
                        {
                          name: "Okta",
                          status: "Connected",
                          time: "30 min ago",
                        },
                      ].map((status, i) => (
                        <tr
                          key={i}
                          className="hover:bg-white dark:hover:bg-gray-800 transition-colors"
                        >
                          <td className="px-6 py-4 font-bold dark:text-white">
                            {status.name}
                          </td>
                          <td className="px-6 py-4">
                            <span
                              className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${status.status === "Connected" ? "bg-emerald-100 text-emerald-600" : "bg-amber-100 text-amber-600"}`}
                            >
                              {status.status}
                            </span>
                          </td>
                          <td className="px-6 py-4 text-gray-500">
                            {status.time}
                          </td>
                          <td className="px-6 py-4 text-right">
                            <button className="text-primary-600 font-bold hover:underline">
                              Edit
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Integrations;
