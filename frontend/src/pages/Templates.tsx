import React, { useState, useMemo, useEffect } from "react";
import {
  FileText,
  BookOpen,
  Building,
  Search,
  Book,
  PenTool,
  Lock,
  Clock,
  CheckCircle,
  GraduationCap,
  Activity,
  ClipboardList,
  ExternalLink,
  Users,
  CheckSquare,
  PlayCircle,
  DownloadCloud,
  Calendar,
  History,
  ShieldAlert,
  Award,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";

const Templates: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("library");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "library",
        label: "Template Library",
        icon: <BookOpen size={18} className="text-primary-600" />,
        streamlitName: "Template Library",
      },
      {
        id: "sector",
        label: "Sector Guidance",
        icon: <Building size={18} className="text-primary-600" />,
        streamlitName: "Sector Guidance",
      },
      {
        id: "review",
        label: "Access Review",
        icon: <Search size={18} className="text-primary-600" />,
        streamlitName: "Access Review",
      },
      {
        id: "register",
        label: "Role Register",
        icon: <Book size={18} className="text-primary-600" />,
        streamlitName: "Role Register",
      },
      {
        id: "requests",
        label: "Change Requests",
        icon: <PenTool size={18} className="text-primary-600" />,
        streamlitName: "Change Requests",
      },
      {
        id: "approvals",
        label: "Bespoke Approvals",
        icon: <Lock size={18} className="text-primary-600" />,
        streamlitName: "Bespoke Approvals",
      },
      {
        id: "compliance",
        label: "Compliance Docs",
        icon: <CheckCircle size={18} className="text-primary-600" />,
        streamlitName: "Compliance Docs",
      },
      {
        id: "best-practices",
        label: "Best Practices",
        icon: <GraduationCap size={18} className="text-primary-600" />,
        streamlitName: "Best Practices",
      },
      {
        id: "training",
        label: "Training",
        icon: <GraduationCap size={18} className="text-primary-600" />,
        streamlitName: "Training",
      },
      {
        id: "audit",
        label: "Audit Trail",
        icon: <ClipboardList size={18} className="text-primary-600" />,
        streamlitName: "Audit Trail",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["11_Governance_Templates"];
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
          <FileText className="text-primary-600" size={32} />
          Governance Templates
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Pre-defined security blueprints and sector-specific guidance library.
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
        {activeTab === "library" && (
          <div className="space-y-8">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {[
                {
                  title: "Standard RBAC",
                  desc: "Standardised functional and access roles.",
                  tags: ["RBAC", "Access"],
                  type: "Security",
                },
                {
                  title: "SOX Compliance",
                  desc: "Financial controls and audit frameworks.",
                  tags: ["SOX", "Audit"],
                  type: "Compliance",
                },
                {
                  title: "Data Masking",
                  desc: "Pre-defined PII protection policies.",
                  tags: ["PII", "CLS"],
                  type: "Privacy",
                },
              ].map((tmpl, i) => (
                <div
                  key={i}
                  className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 hover:border-primary-500/50 transition-all group"
                >
                  <div className="flex justify-between items-start mb-4">
                    <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                      <FileText size={20} />
                    </div>
                    <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                      {tmpl.type}
                    </span>
                  </div>
                  <h4 className="font-bold text-lg dark:text-white mb-2">
                    {tmpl.title}
                  </h4>
                  <p className="text-sm text-gray-500 dark:text-gray-400 mb-6">
                    {tmpl.desc}
                  </p>
                  <div className="flex flex-wrap gap-2 mb-6">
                    {tmpl.tags.map((tag, j) => (
                      <span
                        key={j}
                        className="px-2 py-0.5 bg-gray-50 dark:bg-gray-900 text-[10px] font-bold text-gray-400 rounded-md border border-gray-100 dark:border-gray-800"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                  <button className="w-full py-2 bg-gray-900 dark:bg-primary-600 text-white text-sm font-bold rounded-xl hover:bg-black dark:hover:bg-primary-700 transition-all">
                    Apply Template
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === "sector" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Building size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Sector-Specific Guidance
                </h3>
                <p className="text-sm text-gray-500">
                  Compliance frameworks tailored to your industry
                </p>
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="space-y-6">
                <h4 className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                  Select Industry
                </h4>
                <div className="grid grid-cols-2 gap-3">
                  {[
                    "Financial Services",
                    "Healthcare",
                    "Critical Infra",
                    "Public Sector",
                  ].map((sector) => (
                    <button
                      key={sector}
                      className="p-4 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl text-sm font-bold text-gray-600 dark:text-gray-300 hover:border-primary-500 transition-all text-left"
                    >
                      {sector}
                    </button>
                  ))}
                </div>
              </div>
              <div className="p-6 bg-primary-50 dark:bg-primary-900/20 rounded-2xl border border-primary-100 dark:border-primary-800/50">
                <h4 className="font-bold dark:text-white mb-4 flex items-center gap-2">
                  <CheckCircle size={18} className="text-primary-600" />
                  Health Check Focus
                </h4>
                <ul className="space-y-3">
                  {[
                    "Enforced MFA for all Admin accounts",
                    "Bi-annual access review lifecycle",
                    "Data residency pinning verification",
                    "Encryption-at-rest key rotation",
                  ].map((item, i) => (
                    <li
                      key={i}
                      className="flex gap-3 text-sm text-gray-600 dark:text-gray-400"
                    >
                      <div className="w-1.5 h-1.5 bg-primary-500 rounded-full mt-1.5 shrink-0" />
                      {item}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )}

        {activeTab === "register" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Book size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">
                    InterLock Role Register
                  </h3>
                  <p className="text-sm text-gray-500">
                    The authoritative source for all managed functional roles
                  </p>
                </div>
              </div>
              <div className="flex gap-2">
                <div className="relative">
                  <Search
                    className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
                    size={16}
                  />
                  <input
                    type="text"
                    placeholder="Filter roles..."
                    className="pl-10 pr-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white text-sm"
                  />
                </div>
              </div>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead>
                  <tr className="text-[10px] font-bold text-gray-400 uppercase tracking-widest border-b border-gray-50 dark:border-gray-800">
                    <th className="px-4 py-3">Role Name</th>
                    <th className="px-4 py-3">Business Owner</th>
                    <th className="px-4 py-3">Usage Priority</th>
                    <th className="px-4 py-3">Last Attested</th>
                    <th className="px-4 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
                  {[
                    {
                      name: "FR_FINANCE_ANALYST",
                      owner: "Sarah Chen",
                      priority: "P1 - High",
                      date: "2 days ago",
                      status: "Verified",
                    },
                    {
                      name: "FR_MARKETING_RO",
                      owner: "Marko Rossi",
                      priority: "P3 - Low",
                      date: "1 month ago",
                      status: "Pending Review",
                    },
                    {
                      name: "FR_DATA_SCIENCE_ELT",
                      owner: "Elena Vance",
                      priority: "P2 - Med",
                      date: "1 week ago",
                      status: "Verified",
                    },
                  ].map((row, i) => (
                    <tr
                      key={i}
                      className="text-sm group hover:bg-gray-50 dark:hover:bg-gray-900/40 transition-colors"
                    >
                      <td className="px-4 py-4 font-bold dark:text-white">
                        {row.name}
                      </td>
                      <td className="px-4 py-4 dark:text-gray-300">
                        {row.owner}
                      </td>
                      <td className="px-4 py-4">
                        <span
                          className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${row.priority.includes("P1") ? "bg-rose-100 text-rose-700" : "bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400"}`}
                        >
                          {row.priority}
                        </span>
                      </td>
                      <td className="px-4 py-4 text-gray-500">{row.date}</td>
                      <td className="px-4 py-4">
                        <span
                          className={`flex items-center gap-1.5 text-[10px] font-bold ${row.status === "Verified" ? "text-emerald-600" : "text-amber-600"}`}
                        >
                          <div
                            className={`w-1.5 h-1.5 rounded-full ${row.status === "Verified" ? "bg-emerald-600" : "bg-amber-600"}`}
                          />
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

        {activeTab === "requests" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <PenTool size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Role Change Requests
                </h3>
                <p className="text-sm text-gray-500">
                  Submit and track modifications to the InterLock role hierarchy
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
              <div className="space-y-6">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-2">
                      Request Type
                    </label>
                    <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white text-sm">
                      <option>New Functional Role</option>
                      <option>Modify Inheritance</option>
                      <option>Deprecate Role</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-2">
                      Priority
                    </label>
                    <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white text-sm">
                      <option>Standard</option>
                      <option>Urgent</option>
                      <option>Critical (Production Blocked)</option>
                    </select>
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-2">
                    Justification
                  </label>
                  <textarea
                    rows={4}
                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white text-sm"
                    placeholder="Explain the business need for this change..."
                  ></textarea>
                </div>
                <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all">
                  Submit Request
                </button>
              </div>

              <div className="space-y-6">
                <h4 className="text-[10px] font-bold text-gray-400 uppercase tracking-widest px-1">
                  Active Requests
                </h4>
                {[
                  {
                    id: "REQ-1024",
                    title: "Add DATA_SCIENTIST_PROD",
                    status: "In Review",
                    date: "Oct 24",
                  },
                  {
                    id: "REQ-1021",
                    title: "Revoke ANALYST Inheritance",
                    status: "Approved",
                    date: "Oct 21",
                  },
                ].map((req, i) => (
                  <div
                    key={i}
                    className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800"
                  >
                    <div>
                      <p className="text-xs font-bold dark:text-white">
                        {req.title}
                      </p>
                      <p className="text-[10px] text-gray-500">
                        #{req.id} • {req.date}
                      </p>
                    </div>
                    <span
                      className={`px-2 py-0.5 rounded-full text-[9px] font-black uppercase ${req.status === "Approved" ? "bg-emerald-100 text-emerald-700" : "bg-amber-100 text-amber-700"}`}
                    >
                      {req.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === "compliance" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <CheckCircle size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Compliance Documentation
                </h3>
                <p className="text-sm text-gray-500">
                  Auto-generated evidence for security audits
                </p>
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[
                {
                  name: "SOC2 Type II Report",
                  id: "SOC2-2024-Q3",
                  date: "Generated Oct 15",
                },
                {
                  name: "ISO 27001 Access Map",
                  id: "ISO-AM-V4",
                  date: "Generated Oct 10",
                },
                {
                  name: "GDPR Data Residency",
                  id: "GDPR-DR-24",
                  date: "Generated Oct 01",
                },
              ].map((doc, i) => (
                <div
                  key={i}
                  className="p-6 border border-gray-100 dark:border-gray-700 rounded-2xl hover:border-primary-500/50 transition-all cursor-pointer group"
                >
                  <FileText
                    className="text-gray-400 group-hover:text-primary-600 mb-4 transition-colors"
                    size={32}
                  />
                  <h4 className="text-sm font-bold dark:text-white mb-1">
                    {doc.name}
                  </h4>
                  <p className="text-[10px] text-gray-400 mb-4">
                    {doc.id} • {doc.date}
                  </p>
                  <div className="flex items-center gap-2 text-primary-600 text-[10px] font-bold uppercase">
                    <ExternalLink size={12} />
                    Download PDF
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === "review" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Search size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Quarterly Access Review
                  </h3>
                  <p className="text-sm text-gray-500">
                    Recertification program for all privileged access
                  </p>
                </div>
              </div>
              <div className="flex gap-3">
                <select className="px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none text-sm dark:text-white font-medium">
                  <option>Q4 2024 (Active)</option>
                  <option>Q3 2024 (Completed)</option>
                </select>
                <button className="px-6 py-2 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all text-sm">
                  Generate Checklist
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
              {[
                {
                  label: "Total Reviews",
                  value: "412",
                  icon: <Users size={16} className="text-blue-600" />,
                },
                {
                  label: "Approved",
                  value: "385",
                  icon: <CheckCircle size={16} className="text-emerald-600" />,
                },
                {
                  label: "Pending",
                  value: "18",
                  icon: <Clock size={16} className="text-amber-600" />,
                },
                {
                  label: "Revoked",
                  value: "9",
                  icon: <ShieldAlert size={16} className="text-rose-600" />,
                },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 flex items-center gap-3"
                >
                  <div className="p-2 bg-white dark:bg-gray-800 rounded-lg shadow-sm">
                    {stat.icon}
                  </div>
                  <div>
                    <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                      {stat.label}
                    </p>
                    <p className="text-lg font-black dark:text-white">
                      {stat.value}
                    </p>
                  </div>
                </div>
              ))}
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead>
                  <tr className="text-[10px] font-bold text-gray-400 uppercase tracking-widest border-b border-gray-50 dark:border-gray-800">
                    <th className="px-4 py-3">User</th>
                    <th className="px-4 py-3">Department</th>
                    <th className="px-4 py-3">Manager</th>
                    <th className="px-4 py-3">Roles Under Review</th>
                    <th className="px-4 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
                  {[
                    {
                      user: "john.smith",
                      dept: "Finance",
                      manager: "sarah.davis",
                      roles: "ADMIN__BESPOKE__01",
                      status: "Approved",
                    },
                    {
                      user: "jane.doe",
                      dept: "Data",
                      manager: "david.wilson",
                      roles: "DATA__ENG__PROD",
                      status: "Approved",
                    },
                    {
                      user: "bob.johnson",
                      dept: "Analytics",
                      manager: "emily.martin",
                      roles: "ANALYST__LEGACY",
                      status: "Pending",
                    },
                  ].map((row, i) => (
                    <tr
                      key={i}
                      className="text-sm border-0 group hover:bg-gray-50 dark:hover:bg-gray-900/40 transition-colors"
                    >
                      <td className="px-4 py-4 font-bold dark:text-white">
                        {row.user}
                      </td>
                      <td className="px-4 py-4 text-gray-500">{row.dept}</td>
                      <td className="px-4 py-4 text-gray-500">{row.manager}</td>
                      <td className="px-4 py-4 font-mono text-xs dark:text-gray-400">
                        {row.roles}
                      </td>
                      <td className="px-4 py-4">
                        <span
                          className={`px-2 py-0.5 rounded text-[10px] font-bold ${row.status === "Approved" ? "bg-emerald-100 text-emerald-700" : "bg-amber-100 text-amber-700"}`}
                        >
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

        {activeTab === "approvals" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Lock size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Bespoke Privilege Approvals
                </h3>
                <p className="text-sm text-gray-500">
                  Form for custom role exceptions and business justification
                </p>
              </div>
            </div>

            <div className="space-y-8">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-2">
                    User Email
                  </label>
                  <input
                    type="text"
                    placeholder="user@company.com"
                    className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-2">
                    Duration (Days)
                  </label>
                  <input
                    type="number"
                    defaultValue={30}
                    max={90}
                    className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-2">
                  Privilege Requirements
                </label>
                <textarea
                  rows={3}
                  placeholder="Describe the specific grants required..."
                  className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                ></textarea>
              </div>

              <div>
                <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-2">
                  Business Justification
                </label>
                <textarea
                  rows={3}
                  placeholder="Explain why standard roles are insufficient..."
                  className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                ></textarea>
              </div>

              <div className="p-6 bg-slate-50 dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800">
                <h4 className="text-xs font-bold text-gray-400 uppercase mb-4">
                  Approval Signatures
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  {["Business Owner", "Compliance", "CISO"].map((role) => (
                    <div key={role} className="space-y-3">
                      <p className="text-sm font-bold dark:text-white">
                        {role}
                      </p>
                      <div className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          className="w-4 h-4 rounded text-primary-600"
                        />
                        <span className="text-xs text-gray-500">
                          Assign Signature
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <button className="w-full py-4 bg-primary-600 text-white font-bold rounded-2xl shadow-xl shadow-primary-500/20 hover:bg-primary-700 transition-all">
                Submit Bespoke Request
              </button>
            </div>
          </div>
        )}

        {activeTab === "best-practices" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <GraduationCap size={24} />
              </div>
              <h3 className="text-xl font-bold dark:text-white">
                Governance Best Practices
              </h3>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[
                {
                  title: "Least Privilege Model",
                  time: "12 min read",
                  icon: <ShieldAlert size={18} />,
                },
                {
                  title: "Zero Trust in Snowflake",
                  time: "15 min read",
                  icon: <Lock size={18} />,
                },
                {
                  title: "SCIM Automation Guide",
                  time: "8 min read",
                  icon: <PenTool size={18} />,
                },
                {
                  title: "Data Sovereignty Patterns",
                  time: "20 min read",
                  icon: <Building size={18} />,
                },
                {
                  title: "Incident Response SOPs",
                  time: "10 min read",
                  icon: <Activity size={18} />,
                },
                {
                  title: "Audit-Ready Blueprints",
                  time: "18 min read",
                  icon: <CheckCircle size={18} />,
                },
              ].map((bp, i) => (
                <div
                  key={i}
                  className="p-6 border border-gray-100 dark:border-gray-700 rounded-2xl hover:border-primary-500/50 transition-all cursor-pointer group"
                >
                  <div className="p-2 bg-gray-50 dark:bg-gray-900 rounded-lg text-gray-400 group-hover:text-primary-600 w-fit mb-4 transition-colors">
                    {bp.icon}
                  </div>
                  <h4 className="font-bold dark:text-white mb-1">{bp.title}</h4>
                  <p className="text-[10px] text-gray-500 font-bold uppercase tracking-widest">
                    {bp.time}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === "training" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Award size={24} />
              </div>
              <h3 className="text-xl font-bold dark:text-white">
                Governance Training & Certification
              </h3>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
              <div className="space-y-6">
                <h4 className="text-sm font-bold dark:text-white border-l-4 border-primary-600 pl-4">
                  Onboarding Checklist
                </h4>
                <div className="space-y-4">
                  {[
                    "RBAC Naming Conventions & Standards",
                    "RLS Policy Design & Implementation",
                    "Conflict-of-Interest (SoD) Management",
                    "Audit Evidence Generation",
                  ].map((task, i) => (
                    <div
                      key={i}
                      className="flex items-center gap-3 p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl"
                    >
                      <CheckSquare size={18} className="text-emerald-500" />
                      <span className="text-sm font-medium dark:text-gray-300">
                        {task}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="space-y-6">
                <h4 className="text-sm font-bold dark:text-white border-l-4 border-amber-500 pl-4">
                  Interactive Sessions
                </h4>
                <div className="space-y-3">
                  {[
                    {
                      title: "Level 1: Compliance Basics",
                      dur: "45m",
                      icon: <PlayCircle />,
                    },
                    {
                      title: "Level 2: Advanced Guardrails",
                      dur: "60m",
                      icon: <PlayCircle />,
                    },
                  ].map((session, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between p-4 border border-gray-100 dark:border-gray-700 rounded-xl hover:bg-gray-50 dark:hover:bg-gray-900/40 transition-all cursor-pointer"
                    >
                      <div className="flex items-center gap-3">
                        <div className="text-primary-600">{session.icon}</div>
                        <span className="text-sm font-bold dark:text-white">
                          {session.title}
                        </span>
                      </div>
                      <span className="text-[10px] text-gray-400 font-black uppercase">
                        {session.dur}
                      </span>
                    </div>
                  ))}
                </div>
                <div className="p-6 bg-primary-600 rounded-2xl text-white">
                  <h5 className="font-bold mb-2">Ready for Certification?</h5>
                  <p className="text-xs text-primary-100 mb-4 opacity-80">
                    Complete the 30-question governance fundamentals exam to
                    earn your badge.
                  </p>
                  <button className="w-full py-2 bg-white text-primary-600 font-bold rounded-lg text-xs hover:bg-primary-50 transition-all">
                    Start Exam
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "audit" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <History size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Governance Audit Trail
                  </h3>
                  <p className="text-sm text-gray-500">
                    Immutable record of all security-impacting modifications
                  </p>
                </div>
              </div>
              <div className="flex gap-2">
                <button className="p-2 text-gray-400 hover:text-gray-600 transition-all">
                  <DownloadCloud size={20} />
                </button>
                <button className="flex items-center gap-2 px-4 py-2 border border-gray-200 dark:border-gray-700 rounded-xl text-sm font-bold dark:text-white">
                  <Calendar size={16} />
                  Past 30 Days
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
              {[
                {
                  label: "Total Events",
                  value: "1,248",
                  icon: <History size={16} className="text-blue-600" />,
                },
                {
                  label: "Policy Changes",
                  value: "24",
                  icon: <ShieldAlert size={16} className="text-amber-600" />,
                },
                {
                  label: "Role Mods",
                  value: "156",
                  icon: <PenTool size={16} className="text-emerald-600" />,
                },
                {
                  label: "Failed Ops",
                  value: "3",
                  icon: <Award size={16} className="text-rose-600" />,
                },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800"
                >
                  <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                    {stat.label}
                  </p>
                  <p className="text-lg font-black dark:text-white">
                    {stat.value}
                  </p>
                </div>
              ))}
            </div>

            <div className="space-y-0.5">
              {[
                {
                  time: "10:30 AM",
                  user: "john.smith",
                  action: "Assigned role DATA_ENG_PROD to alice.williams",
                  level: "Security",
                },
                {
                  time: "09:15 AM",
                  user: "jane.doe",
                  action: "Created Bespoke Role Exception #1284",
                  level: "Governance",
                },
                {
                  time: "Yesterday",
                  user: "SYSTEM",
                  action: "Automated Revocation: Expired Secret for DEV_SVC",
                  level: "Critical",
                },
              ].map((event, i) => (
                <div
                  key={i}
                  className="flex items-center gap-6 p-4 hover:bg-gray-50 dark:hover:bg-gray-900/40 border-b border-gray-50 dark:border-gray-800 transition-all"
                >
                  <span className="text-[10px] font-mono text-gray-400 w-16 uppercase">
                    {event.time}
                  </span>
                  <div className="flex-1">
                    <p className="text-sm font-bold dark:text-white">
                      {event.action}
                    </p>
                    <p className="text-[10px] text-gray-500">
                      Actor: <span className="font-mono">{event.user}</span>
                    </p>
                  </div>
                  <span
                    className={`px-2 py-0.5 rounded text-[8px] font-black uppercase tracking-widest ${event.level === "Critical" ? "bg-rose-100 text-rose-700" : "bg-gray-100 dark:bg-gray-700 text-gray-400"}`}
                  >
                    {event.level}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Templates;
