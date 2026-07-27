import React, { useState, useMemo, useEffect } from "react";
import {
  Rocket,
  ClipboardList,
  Download,
  FileText,
  Play,
  Trash2,
  Building,
  CheckCircle,
  AlertTriangle,
  Activity,
  Database,
  Key,
  Users,
  ChevronRight,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";

const Migration: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("assessment");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "assessment",
        label: "Assessment",
        icon: <ClipboardList size={18} className="text-primary-600" />,
        streamlitName: "Assessment",
      },
      {
        id: "import",
        label: "Import & Normalize",
        icon: <Download size={18} className="text-primary-600" />,
        streamlitName: "Import & Normalize",
      },
      {
        id: "plan",
        label: "Plan & Dry Run",
        icon: <FileText size={18} className="text-primary-600" />,
        streamlitName: "Plan & Dry Run",
      },
      {
        id: "execution",
        label: "Staged Execution",
        icon: <Play size={18} className="text-primary-600" />,
        streamlitName: "Staged Execution",
      },
      {
        id: "cleanup",
        label: "Cleanup",
        icon: <Trash2 size={18} className="text-primary-600" />,
        streamlitName: "Cleanup",
      },
      {
        id: "sector",
        label: "Sector-Specific",
        icon: <Building size={18} className="text-primary-600" />,
        streamlitName: "Sector-Specific",
      },
      {
        id: "post-migration",
        label: "Post-Migration",
        icon: <CheckCircle size={18} className="text-primary-600" />,
        streamlitName: "Post-Migration",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["10_Migration_Studio"];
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
          <Rocket className="text-primary-600" size={32} />
          Migration Studio
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Automated tools for RBAC normalization and migration from legacy
          structures.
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
        {activeTab === "assessment" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <ClipboardList size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Legacy RBAC Assessment
                </h3>
                <p className="text-sm text-gray-500">
                  Scan existing Snowflake environment for normalization
                  opportunities
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              {[
                {
                  label: "Legacy Roles",
                  value: "154",
                  trend: "+12%",
                  color: "text-amber-600",
                },
                {
                  label: "Redundant Grants",
                  value: "1,240",
                  trend: "High",
                  color: "text-rose-600",
                },
                {
                  label: "Normalization Score",
                  value: "42%",
                  trend: "Low",
                  color: "text-blue-600",
                },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800"
                >
                  <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                    {stat.label}
                  </p>
                  <p className={`text-2xl font-black ${stat.color}`}>
                    {stat.value}
                  </p>
                  <p className="text-[10px] text-gray-500 mt-2">
                    Trend: {stat.trend}
                  </p>
                </div>
              ))}
            </div>

            <div className="p-6 bg-primary-50 dark:bg-primary-900/20 rounded-2xl border border-primary-100 dark:border-primary-800/50">
              <h4 className="font-bold dark:text-white mb-4">
                Assessment Findings
              </h4>
              <div className="space-y-4">
                {[
                  'Detected 85 roles with+"ADMIN" suffix needing functional mapping.',
                  "Identified 12 instances of circular role inheritance.",
                  "Found 400+ grants directly to users instead of functional roles.",
                ].map((finding, i) => (
                  <div
                    key={i}
                    className="flex gap-3 text-sm text-gray-600 dark:text-gray-400"
                  >
                    <div className="w-1.5 h-1.5 bg-primary-500 rounded-full mt-1.5 shrink-0" />
                    {finding}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === "import" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Download size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Import & Normalize
                </h3>
                <p className="text-sm text-gray-500">
                  Map legacy roles to InterLock functional standards
                </p>
              </div>
            </div>

            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="p-6 border border-gray-100 dark:border-gray-700 rounded-2xl">
                  <h4 className="text-xs font-bold text-gray-400 uppercase mb-4">
                    Legacy Source
                  </h4>
                  <div className="p-4 bg-gray-50 dark:bg-gray-900 rounded-xl mb-4">
                    <p className="text-sm font-bold dark:text-white">
                      LEGACY_SALES_MANAGER_PROD
                    </p>
                    <p className="text-[10px] text-gray-500">
                      Created: 2022-04-12 • Members: 14
                    </p>
                  </div>
                  <ChevronRight className="text-gray-300 my-2" />
                  <div className="p-4 bg-primary-50 dark:bg-primary-900/20 border border-primary-100 dark:border-primary-800/50 rounded-xl">
                    <p className="text-sm font-bold text-primary-600 uppercase">
                      FR_SALES_MANAGER
                    </p>
                  </div>
                </div>

                <div className="space-y-4">
                  <div className="p-4 bg-blue-50 dark:bg-blue-900/10 rounded-xl border border-blue-100 dark:border-blue-900/50">
                    <h5 className="text-[10px] font-bold text-blue-600 uppercase mb-2">
                      Normalization Logic
                    </h5>
                    <p className="text-xs text-blue-800 dark:text-blue-400">
                      Apply standard InterLock naming conventions and collapse
                      redundant intermediary roles.
                    </p>
                  </div>
                  <div className="flex flex-col gap-2">
                    <label className="text-[10px] font-bold text-gray-400 uppercase">
                      Target Hierarchy
                    </label>
                    <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none text-sm dark:text-white">
                      <option>Functional (FR_)</option>
                      <option>Access (AR_)</option>
                      <option>Service (SR_)</option>
                    </select>
                  </div>
                  <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all">
                    Map Role
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "plan" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <FileText size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Migration Plan & Dry Run
                </h3>
                <p className="text-sm text-gray-500">
                  Conflict detection and impact analysis
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
              <div className="lg:col-span-2 space-y-6">
                <div className="bg-slate-50 dark:bg-slate-900 rounded-xl p-6 border border-slate-100 dark:border-slate-800 font-mono text-xs overflow-x-auto">
                  <div className="flex justify-between mb-4 border-b border-slate-200 dark:border-slate-800 pb-2">
                    <span className="text-slate-400">
                      # GENERATED MIGRATION SCRIPT v1.2
                    </span>
                    <span className="text-primary-600">PREVIEW ONLY</span>
                  </div>
                  <div className="space-y-1">
                    <p className="text-emerald-600">
                      -- 1. Infrastructure Setup
                    </p>
                    <p className="dark:text-slate-300">
                      CREATE ROLE IF NOT EXISTS INTERLOCK_ADMIN;
                    </p>
                    <p className="dark:text-slate-300">
                      GRANT ROLE SECURITYADMIN TO ROLE INTERLOCK_ADMIN;
                    </p>
                    <p className="text-emerald-600 mt-4">
                      -- 2. Role Normalization
                    </p>
                    <p className="dark:text-slate-300">
                      RENAME ROLE+"LEGACY_ANALYST" TO+"ANALYST_RO_LEGACY";
                    </p>
                    <p className="dark:text-slate-300">
                      GRANT ROLE+"ANALYST_RO_LEGACY" TO ROLE+"ANALYST_RO";
                    </p>
                    <p className="text-rose-600 mt-4">
                      -- 3. Ownership Transfer (Manual Review Required)
                    </p>
                    <p className="dark:text-slate-300 text-rose-500/80">
                      GRANT OWNERSHIP ON SCHEMA PROD.SALES TO ROLE ACCOUNTADMIN;
                    </p>
                  </div>
                </div>
              </div>

              <div className="space-y-6">
                <div className="p-6 bg-amber-50 dark:bg-amber-900/10 rounded-2xl border border-amber-100 dark:border-amber-900/50">
                  <div className="flex items-center gap-3 mb-4">
                    <AlertTriangle className="text-amber-600" size={20} />
                    <h4 className="font-bold text-amber-900 dark:text-amber-400">
                      Potential Conflicts
                    </h4>
                  </div>
                  <ul className="space-y-3">
                    {[
                      { item: "Overlapping Grants", impact: "Moderate" },
                      { item: "Missing Parent Roles", impact: "High" },
                      { item: "Naming Collisions", impact: "Low" },
                    ].map((c, i) => (
                      <li
                        key={i}
                        className="flex justify-between items-center text-xs"
                      >
                        <span className="text-amber-800 dark:text-amber-500/80">
                          {c.item}
                        </span>
                        <span className="px-2 py-0.5 bg-amber-100 dark:bg-amber-900/30 rounded text-amber-700 font-bold">
                          {c.impact}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
                <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all">
                  Commit Plan
                </button>
              </div>
            </div>
          </div>
        )}

        {activeTab === "execution" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <Play size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Staged Execution
                </h3>
                <p className="text-sm text-gray-500">
                  Live migration progress tracking
                </p>
              </div>
            </div>

            <div className="space-y-8">
              {[
                {
                  stage: "Phase 1: Admin Infrastructure",
                  status: "Completed",
                  progress: 100,
                  logs: "Applied 14 grants successfully.",
                },
                {
                  stage: "Phase 2: Functional Mapping",
                  status: "In Progress",
                  progress: 45,
                  logs: "Processing RENAME operations...",
                },
                {
                  stage: "Phase 3: Cleanup & Validation",
                  status: "Pending",
                  progress: 0,
                  logs: "Waiting for Phase 2.",
                },
              ].map((step, i) => (
                <div key={i} className="space-y-3">
                  <div className="flex justify-between items-center">
                    <h4 className="text-sm font-bold dark:text-white">
                      {step.stage}
                    </h4>
                    <span
                      className={`text-[10px] font-black uppercase ${step.status === "Completed" ? "text-emerald-600" : step.status === "In Progress" ? "text-primary-600" : "text-gray-400"}`}
                    >
                      {step.status}
                    </span>
                  </div>
                  <div className="h-2 bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div
                      className={`h-full transition-all duration-1000 ${step.status === "Completed" ? "bg-emerald-500" : "bg-primary-500"}`}
                      style={{ width: `${step.progress}%` }}
                    />
                  </div>
                  <p className="text-xs text-gray-500 font-mono">{step.logs}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === "cleanup" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-rose-50 dark:bg-rose-900/30 rounded-lg text-rose-600">
                <Trash2 size={24} />
              </div>
              <h3 className="text-xl font-bold dark:text-white">
                Post-Migration Cleanup
              </h3>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="space-y-6">
                <p className="text-gray-500 text-sm">
                  Automated removal of legacy artifacts after successful
                  InterLock adoption.
                </p>
                <div className="space-y-4">
                  {[
                    {
                      label: "Remove Empty Legacy Roles",
                      count: 42,
                      icon: <Users size={16} />,
                    },
                    {
                      label: "Drop Obsolete Managed Secrets",
                      count: 12,
                      icon: <Key size={16} />,
                    },
                    {
                      label: "Cleanup Staging Tables",
                      count: 3,
                      icon: <Database size={16} />,
                    },
                  ].map((item, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800"
                    >
                      <div className="flex items-center gap-3">
                        <div className="text-rose-600">{item.icon}</div>
                        <span className="text-sm font-medium dark:text-gray-300">
                          {item.label}
                        </span>
                      </div>
                      <span className="text-sm font-black text-rose-600">
                        {item.count}
                      </span>
                    </div>
                  ))}
                </div>
                <button className="w-full py-3 bg-rose-600 hover:bg-rose-700 text-white font-bold rounded-xl shadow-lg shadow-rose-500/20 transition-all flex items-center justify-center gap-2">
                  <Trash2 size={18} />
                  Execute Cleanup
                </button>
              </div>

              <div className="p-8 bg-slate-50 dark:bg-slate-900 rounded-2xl border border-dashed border-slate-200 dark:border-slate-800 flex flex-col items-center justify-center text-center">
                <Activity size={48} className="text-slate-300 mb-4" />
                <h4 className="font-bold dark:text-white mb-2">
                  Safety Snapshot Active
                </h4>
                <p className="text-xs text-slate-500">
                  Rollback metadata is stored for 30 days in the{" "}
                  <code>INTERLOCK_AUDIT</code> schema before final purging.
                </p>
              </div>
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
                  Sector-Specific Migration
                </h3>
                <p className="text-sm text-gray-500">
                  Apply industry-standard RBAC blue prints and guardrails
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
              <div className="lg:col-span-1 space-y-6">
                <div>
                  <label className="block text-xs font-bold text-gray-400 uppercase mb-2">
                    Target Industry Sector
                  </label>
                  <select className="w-full bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500">
                    <option>Financial Services (FSI)</option>
                    <option>Healthcare & Life Sciences</option>
                    <option>Technology & SaaS</option>
                    <option>Retail & E-commerce</option>
                  </select>
                </div>

                <div className="p-6 bg-blue-50 dark:bg-blue-900/20 rounded-2xl border border-blue-100 dark:border-blue-800/50">
                  <h4 className="text-sm font-bold text-blue-900 dark:text-blue-400 mb-2">
                    Sector Blueprint
                  </h4>
                  <p className="text-xs text-blue-700 dark:text-blue-500 leading-relaxed">
                    Applying FSI standards will enforce strict PII masking, data
                    sovereignty checks, and SOC2-compliant role inheritance
                    patterns.
                  </p>
                </div>

                <button className="w-full py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all">
                  Apply Sector Standards
                </button>
              </div>

              <div className="lg:col-span-2">
                <div className="bg-gray-50 dark:bg-gray-900 rounded-2xl p-6 border border-gray-100 dark:border-gray-800">
                  <h4 className="text-xs font-bold text-gray-400 uppercase mb-4">
                    Included Sector Guardrails
                  </h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {[
                      {
                        title: "PII Access Logging",
                        desc: "Mandatory audit for all PII schema access",
                      },
                      {
                        title: "Dual-Authorisation",
                        desc: "Requires two admins for production grants",
                      },
                      {
                        title: "Geographic Fencing",
                        desc: "Restricts data access by regional policy",
                      },
                      {
                        title: "Automatic Revocation",
                        desc: "Daily sweep for unused high-privilege roles",
                      },
                    ].map((g, i) => (
                      <div
                        key={i}
                        className="p-4 bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700"
                      >
                        <p className="text-sm font-bold dark:text-white mb-1">
                          {g.title}
                        </p>
                        <p className="text-[10px] text-gray-500">{g.desc}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "post-migration" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-emerald-50 dark:bg-emerald-900/30 rounded-lg text-emerald-600">
                <CheckCircle size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Post-Migration Validation
                </h3>
                <p className="text-sm text-gray-500">
                  Verify integrity and adoption across the Snowflake landscape
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
              {[
                {
                  label: "Validation %",
                  value: "100%",
                  trend: "Verified",
                  color: "text-emerald-600",
                },
                {
                  label: "Broken Grants",
                  value: "0",
                  trend: "Clean",
                  color: "text-emerald-600",
                },
                {
                  label: "User Adoption",
                  value: "88%",
                  trend: "+42%",
                  color: "text-primary-600",
                },
                {
                  label: "Legacy Usage",
                  value: "<1%",
                  trend: "Minimal",
                  color: "text-gray-400",
                },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800"
                >
                  <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                    {stat.label}
                  </p>
                  <p className={`text-2xl font-black ${stat.color}`}>
                    {stat.value}
                  </p>
                  <p className="text-[10px] text-gray-500 mt-2">{stat.trend}</p>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="space-y-4">
                <h4 className="text-sm font-bold dark:text-white flex items-center gap-2">
                  <Activity size={16} className="text-primary-600" />
                  Health Check Checklist
                </h4>
                <div className="space-y-2">
                  {[
                    "Functional roles successfully inherited from access roles",
                    'All legacy+"ADMIN" accounts mapped to service principals',
                    "Default schemas ownership transferred to INTERLOCK_ADMIN",
                    "Row-level security policies re-attached and verified",
                  ].map((check, i) => (
                    <div
                      key={i}
                      className="flex items-center gap-3 p-3 bg-emerald-50/50 dark:bg-emerald-900/10 rounded-xl border border-emerald-100 dark:border-emerald-900/30"
                    >
                      <CheckCircle
                        size={16}
                        className="text-emerald-600 shrink-0"
                      />
                      <span className="text-xs text-emerald-900 dark:text-emerald-400">
                        {check}
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-slate-50 dark:bg-slate-900 rounded-2xl p-8 border border-slate-100 dark:border-slate-800 flex flex-col items-center justify-center text-center">
                <h4 className="font-bold dark:text-white mb-4">
                  Adoption Velocity
                </h4>
                <div className="w-full h-32 flex items-end gap-2 px-4">
                  {[40, 65, 55, 80, 70, 95].map((h, i) => (
                    <div
                      key={i}
                      className="flex-1 bg-primary-500/20 dark:bg-primary-500/10 rounded-t-lg relative group"
                    >
                      <div
                        className="absolute bottom-0 left-0 right-0 bg-primary-600 rounded-t-lg transition-all duration-1000"
                        style={{ height: `${h}%` }}
                      />
                    </div>
                  ))}
                </div>
                <p className="text-[10px] text-gray-500 mt-6 uppercase tracking-widest font-bold">
                  Migration Adoption (7-Day Trend)
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Migration;
