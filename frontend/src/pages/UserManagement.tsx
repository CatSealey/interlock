import React, { useState, useMemo, useEffect } from "react";
import {
  Users,
  UserPlus,
  UserCheck,
  UserMinus,
  ShieldCheck,
  Globe,
  Key,
  Briefcase,
  Search,
  Mail,
  Building,
  Plus,
  CheckCircle,
  AlertCircle,
  User,
  Ticket,
  Lock,
  RefreshCcw,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";

const UserManagement: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("provisioning");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "provisioning",
        label: "User Provisioning",
        icon: <UserPlus size={18} className="text-primary-600" />,
        streamlitName: "User Provisioning",
      },
      {
        id: "roles",
        label: "Role Assignment",
        icon: <UserCheck size={18} className="text-primary-600" />,
        streamlitName: "Role Assignment",
      },
      {
        id: "offboarding",
        label: "User Offboarding",
        icon: <UserMinus size={18} className="text-primary-600" />,
        streamlitName: "User Offboarding",
      },
      {
        id: "auth-policies",
        label: "Auth Policies",
        icon: <ShieldCheck size={18} className="text-primary-600" />,
        streamlitName: "Authentication Policies",
      },
      {
        id: "network-policies",
        label: "Network Policies",
        icon: <Globe size={18} className="text-primary-600" />,
        streamlitName: "Network Policies",
      },
      {
        id: "credentials",
        label: "Credentials",
        icon: <Key size={18} className="text-primary-600" />,
        streamlitName: "Credentials",
      },
      {
        id: "partner",
        label: "Partner Access",
        icon: <Briefcase size={18} className="text-primary-600" />,
        streamlitName: "Partner Access",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["5_User_Management"];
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
          <Users className="text-primary-600" size={32} />
          User Management
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Provisioning, role assignment, and offboarding workflows for Snowflake
          users.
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
        {activeTab === "provisioning" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <UserPlus size={24} />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Provision New User
                </h3>
              </div>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Login Name
                  </label>
                  <input
                    type="text"
                    placeholder="j.doe"
                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      First Name
                    </label>
                    <input
                      type="text"
                      placeholder="John"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Last Name
                    </label>
                    <input
                      type="text"
                      placeholder="Doe"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Email Address
                  </label>
                  <div className="relative">
                    <Mail
                      className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
                      size={16}
                    />
                    <input
                      type="email"
                      placeholder="john.doe@company.com"
                      className="w-full pl-10 pr-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Initial Role
                  </label>
                  <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white">
                    <option>ANALYST_RO</option>
                    <option>DEVELOPER_RW</option>
                    <option>DATA_ENGINEER</option>
                  </select>
                </div>
                <button className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 transition-all flex items-center justify-center gap-2">
                  <Plus size={18} />
                  Provision User
                </button>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Building size={24} />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  SCIM / SSO Health
                </h3>
              </div>
              <div className="space-y-6">
                <div className="p-4 bg-emerald-50 dark:bg-emerald-900/20 rounded-xl border border-emerald-100 dark:border-emerald-800/50 flex items-center gap-4">
                  <div className="p-2 bg-white dark:bg-gray-800 rounded-full text-emerald-600">
                    <CheckCircle size={20} />
                  </div>
                  <div>
                    <p className="text-sm font-bold text-emerald-800 dark:text-emerald-400">
                      Okta Connection Active
                    </p>
                    <p className="text-[10px] text-emerald-700 dark:text-emerald-500 uppercase font-bold tracking-widest">
                      Last Sync: 4 mins ago
                    </p>
                  </div>
                </div>
                <div className="space-y-4">
                  <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest px-1">
                    Recent Auto-Provisioning
                  </h4>
                  {[
                    {
                      user: "a.miller@corp.com",
                      time: "12m ago",
                      action: "Created",
                    },
                    {
                      user: "s.jones@corp.com",
                      time: "1h ago",
                      action: "Role Update",
                    },
                    {
                      user: "t.wilson@corp.com",
                      time: "3h ago",
                      action: "Created",
                    },
                  ].map((sync, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between text-xs p-3 border-b border-gray-50 dark:border-gray-800"
                    >
                      <span className="font-medium dark:text-gray-300">
                        {sync.user}
                      </span>
                      <div className="text-right">
                        <p className="text-primary-600 font-bold uppercase text-[9px]">
                          {sync.action}
                        </p>
                        <p className="text-gray-400">{sync.time}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "roles" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <UserCheck size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">
                    InterLock Role Orchestration
                  </h3>
                  <p className="text-sm text-gray-500">
                    Managing user across functional and database roles
                  </p>
                </div>
              </div>
              <div className="flex gap-2">
                <button className="px-6 py-2.5 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 transition-all flex items-center gap-2">
                  <Search size={18} />
                  Find User
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              {[
                { label: "Total Managed Users", value: "412", trend: "+14" },
                { label: "Functional Role Map", value: "28", trend: "Active" },
                { label: "Access Roles", value: "142", trend: "Inherited" },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800"
                >
                  <p className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-1">
                    {stat.label}
                  </p>
                  <p className="text-2xl font-black dark:text-white">
                    {stat.value}
                  </p>
                  <p className="text-[10px] text-primary-600 font-bold mt-1 uppercase">
                    {stat.trend}
                  </p>
                </div>
              ))}
            </div>

            <div className="bg-gray-50 dark:bg-gray-950 rounded-2xl p-8 border border-gray-100 dark:border-gray-900 text-center">
              <div className="w-16 h-16 bg-white dark:bg-gray-800 rounded-2xl flex items-center justify-center border border-gray-200 dark:border-gray-700 mb-4 shadow-sm">
                <User size={32} className="text-gray-300" />
              </div>
              <h4 className="font-bold dark:text-white mb-2">
                Select a user to begin orchestration
              </h4>
              <p className="text-sm text-gray-500 dark:text-gray-400 max-w-sm mb-6">
                Search for a login name above to modify their Snowflake role
                hierarchy.
              </p>
            </div>
          </div>
        )}

        {activeTab === "offboarding" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-rose-50 dark:bg-rose-900/30 rounded-lg text-rose-600">
                <UserMinus size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Secure Offboarding Workflow
                </h3>
                <p className="text-sm text-gray-500">
                  Atomic de-provisioning and ownership transfer
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="space-y-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Select User to Offboard
                  </label>
                  <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-rose-500/20 dark:text-white">
                    <option>Choose a user...</option>
                    <option>a.smith@corp.com</option>
                    <option>b.jones@corp.com</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Offboarding Date
                  </label>
                  <input
                    type="date"
                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-rose-500/20 dark:text-white"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Offboarding Reason
                  </label>
                  <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-rose-500/20 dark:text-white">
                    <option>Resignation</option>
                    <option>Termination</option>
                    <option>Transfer</option>
                    <option>Retirement</option>
                    <option>Other</option>
                  </select>
                </div>
                <div className="flex items-center gap-3 p-4 bg-rose-50 dark:bg-rose-900/10 rounded-xl border border-rose-100 dark:border-rose-900/50">
                  <AlertCircle className="text-rose-600" size={20} />
                  <p className="text-xs text-rose-800 dark:text-rose-400 font-medium">
                    This action will revoke all roles and ownership across the
                    entire Snowflake account.
                  </p>
                </div>
                <button className="w-full py-3 bg-rose-600 hover:bg-rose-700 text-white font-bold rounded-xl shadow-lg shadow-rose-500/20 transition-all flex items-center justify-center gap-2">
                  <UserMinus size={18} />
                  Initiate Offboarding
                </button>
              </div>

              <div className="bg-gray-50 dark:bg-gray-900/50 rounded-2xl p-6 border border-gray-100 dark:border-gray-800">
                <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-6">
                  Offboarding Checklist
                </h4>
                <div className="space-y-4">
                  {[
                    {
                      label: "Revoke account role assignments",
                      status: "Pending",
                    },
                    {
                      label: "Disable database account login",
                      status: "Pending",
                    },
                    {
                      label: "Revoke authentication tokens",
                      status: "Pending",
                    },
                    {
                      label: "Remove network policy overrides",
                      status: "Pending",
                    },
                    {
                      label: "Audit log all actions performed",
                      status: "Pending",
                    },
                    {
                      label: "Notify security stakeholders",
                      status: "Pending",
                    },
                  ].map((item, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between p-3 bg-white dark:bg-gray-800 rounded-lg border border-gray-100 dark:border-gray-700"
                    >
                      <span className="text-sm dark:text-gray-300 font-medium">
                        {item.label}
                      </span>
                      <span className="text-[10px] font-bold text-gray-400 uppercase">
                        {item.status}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "auth-policies" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <ShieldCheck size={24} />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Authentication Control
                </h3>
              </div>
              <div className="space-y-6">
                {[
                  {
                    label: "Enforce MFA",
                    desc: "Require Duo/Okta MFA for all users",
                    enabled: true,
                  },
                  {
                    label: "SSO Only Access",
                    desc: "Disable standard username/password login",
                    enabled: false,
                  },
                  {
                    label: "Session Persistence",
                    desc: "Limit web-session duration to 4 hours",
                    enabled: true,
                  },
                ].map((policy, i) => (
                  <div
                    key={i}
                    className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900 rounded-xl"
                  >
                    <div>
                      <p className="text-sm font-bold dark:text-white">
                        {policy.label}
                      </p>
                      <p className="text-[10px] text-gray-500">{policy.desc}</p>
                    </div>
                    <div
                      className={`w-12 h-6 rounded-full transition-colors relative cursor-pointer ${policy.enabled ? "bg-primary-600" : "bg-gray-300"}`}
                    >
                      <div
                        className={`absolute top-1 w-4 h-4 bg-white rounded-full transition-all ${policy.enabled ? "left-7" : "left-1"}`}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <h4 className="text-lg font-bold mb-4 dark:text-white">
                Auth Method Distribution
              </h4>
              <div className="space-y-4">
                {[
                  { method: "Okta / SAML", count: "382 users", percent: 92 },
                  {
                    method: "Key-Pair Auth",
                    count: "24 service users",
                    percent: 6,
                  },
                  { method: "Standard Auth", count: "6 users", percent: 2 },
                ].map((stat, i) => (
                  <div key={i}>
                    <div className="flex justify-between text-xs mb-1 font-bold">
                      <span className="text-gray-500">{stat.method}</span>
                      <span className="text-primary-600">{stat.count}</span>
                    </div>
                    <div className="h-1.5 w-full bg-gray-100 dark:bg-gray-900 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-primary-500"
                        style={{ width: `${stat.percent}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === "network-policies" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center justify-between mb-8">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Globe size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">
                    User-Specific Network Rules
                  </h3>
                  <p className="text-sm text-gray-500">
                    Overriding account-level egress for privileged identities
                  </p>
                </div>
              </div>
              <button className="px-4 py-2 border border-gray-200 dark:border-gray-700 rounded-xl text-sm font-bold dark:text-white hover:bg-gray-50 transition-all">
                Add Global Exclusion
              </button>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead>
                  <tr className="text-[10px] font-bold text-gray-400 uppercase tracking-widest border-b border-gray-50 dark:border-gray-800">
                    <th className="px-4 py-3">User</th>
                    <th className="px-4 py-3">Restriction Type</th>
                    <th className="px-4 py-3">Allowed CIDR</th>
                    <th className="px-4 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
                  {[
                    {
                      user: "S_PROD_DEPLOY",
                      type: "IP_WHITE_LIST",
                      cidr: "10.2.0.0/16",
                      status: "Active",
                    },
                    {
                      user: "T_DEV_LEAD",
                      type: "VPC_ENDPOINT",
                      cidr: "vpce-0xa22...",
                      status: "Active",
                    },
                  ].map((row, i) => (
                    <tr key={i} className="text-sm">
                      <td className="px-4 py-4 font-bold dark:text-white">
                        {row.user}
                      </td>
                      <td className="px-4 py-4 text-gray-500 font-mono text-xs">
                        {row.type}
                      </td>
                      <td className="px-4 py-4 text-gray-500 font-mono text-xs">
                        {row.cidr}
                      </td>
                      <td className="px-4 py-4">
                        <span className="px-2 py-0.5 bg-green-100 text-green-700 text-[10px] font-bold rounded-full">
                          {row.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {activeTab === "partner" && (
          <div className="space-y-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-8">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Briefcase size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Partner & Contractor Access
                  </h3>
                  <p className="text-sm text-gray-500">
                    Time-based access for external entities
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {[
                  {
                    company: "Acme Corp",
                    contact: "contact@acme.com",
                    level: "ReadOnly",
                    expiry: "2024-12-31",
                  },
                  {
                    company: "Globex",
                    contact: "admin@globex.io",
                    level: "Contributor",
                    expiry: "2024-10-15",
                  },
                  {
                    company: "Soylent",
                    contact: "dev@soylent.co",
                    level: "FullAccess",
                    expiry: "2024-09-01",
                  },
                ].map((partner, i) => (
                  <div
                    key={i}
                    className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800"
                  >
                    <div className="flex justify-between items-start mb-4">
                      <div>
                        <h4 className="font-bold dark:text-white">
                          {partner.company}
                        </h4>
                        <p className="text-[10px] text-gray-500">
                          {partner.contact}
                        </p>
                      </div>
                      <span className="px-2 py-0.5 bg-primary-100 text-primary-700 text-[10px] font-bold rounded-full">
                        ACTIVE
                      </span>
                    </div>
                    <div className="grid grid-cols-2 gap-4 mb-4">
                      <div className="p-3 bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700">
                        <p className="text-[9px] font-bold text-gray-400 uppercase">
                          Access Level
                        </p>
                        <p className="text-sm font-bold text-primary-600">
                          {partner.level}
                        </p>
                      </div>
                      <div className="p-3 bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700">
                        <p className="text-[9px] font-bold text-gray-400 uppercase">
                          Expires
                        </p>
                        <p className="text-sm font-bold text-rose-600">
                          {partner.expiry}
                        </p>
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <button className="flex-1 py-2 text-xs font-bold text-gray-600 dark:text-gray-400 hover:bg-white dark:hover:bg-gray-800 rounded-lg transition-all">
                        Edit
                      </button>
                      <button className="flex-1 py-2 text-xs font-bold text-primary-600 hover:bg-white dark:hover:bg-gray-800 rounded-lg transition-all">
                        Extend
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <h3 className="text-xl font-bold dark:text-white mb-6">
                Establish New Partnership
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Company Name
                    </label>
                    <input
                      type="text"
                      placeholder="Acme Corp"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Contact Email
                    </label>
                    <input
                      type="email"
                      placeholder="contact@acme.com"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none"
                    />
                  </div>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Access Level
                    </label>
                    <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none">
                      <option>ReadOnly</option>
                      <option>Contributor</option>
                      <option>FullAccess</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Duration (Days)
                    </label>
                    <input
                      type="number"
                      defaultValue={30}
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none"
                    />
                  </div>
                </div>
              </div>
              <button className="mt-8 w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all">
                Establish Partnership
              </button>
            </div>
          </div>
        )}

        {activeTab === "credentials" && (
          <div className="space-y-8">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                    <Key size={24} />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    API Keys
                  </h3>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Select User
                    </label>
                    <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white">
                      <option>S_PROD_DEPLOY</option>
                      <option>T_DEV_LEAD</option>
                      <option>M.SMITH</option>
                    </select>
                  </div>
                  <button className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 transition-all flex items-center justify-center gap-2">
                    <Key size={18} />
                    Generate New API Key
                  </button>
                  <div className="p-4 bg-blue-50 dark:bg-blue-900/10 rounded-xl border border-blue-100 dark:border-blue-900/50">
                    <p className="text-xs text-blue-800 dark:text-blue-400">
                      Active API keys for this user will appear here after
                      generation.
                    </p>
                  </div>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                    <Ticket size={24} />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    PAT Tokens
                  </h3>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Select User
                    </label>
                    <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white">
                      <option>M.SMITH</option>
                      <option>T_DEV_LEAD</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Expiration (Days)
                    </label>
                    <input
                      type="number"
                      defaultValue={90}
                      min={1}
                      max={365}
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none"
                    />
                  </div>
                  <button className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 transition-all flex items-center justify-center gap-2">
                    <Ticket size={18} />
                    Create PAT Token
                  </button>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                    <Lock size={24} />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    SCIM Tokens
                  </h3>
                </div>
                <p className="text-sm text-gray-500 mb-6 font-medium">
                  Used for identity provisioning and deprovisioning via external
                  IDPs.
                </p>
                <div className="flex gap-4">
                  <button className="flex-1 py-3 bg-primary-600 text-white font-bold rounded-xl hover:bg-primary-700 transition-all shadow-lg shadow-primary-500/20">
                    Generate Token
                  </button>
                  <button className="flex-1 py-3 border border-gray-200 dark:border-gray-700 dark:text-white font-bold rounded-xl hover:bg-gray-50 dark:hover:bg-gray-700 transition-all">
                    Rotate Token
                  </button>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                    <RefreshCcw size={24} />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Rotation Policies
                  </h3>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Global Policy
                    </label>
                    <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none">
                      <option>90 days (Recommended)</option>
                      <option>30 days</option>
                      <option>60 days</option>
                      <option>180 days</option>
                      <option>Manual Only</option>
                    </select>
                  </div>
                  <div className="flex items-center gap-3">
                    <input
                      type="checkbox"
                      defaultChecked
                      className="w-4 h-4 rounded text-primary-600 focus:ring-primary-500"
                    />
                    <span className="text-sm text-gray-600 dark:text-gray-400 font-medium">
                      Auto-notify users 7 days before expiry
                    </span>
                  </div>
                  <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all">
                    Apply Rotation Policy
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default UserManagement;
