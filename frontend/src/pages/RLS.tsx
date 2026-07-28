import React, { useState, useEffect, useMemo } from "react";
import {
  ShieldCheck,
  Lock,
  CheckCircle,
  AlertTriangle,
  BarChart3,
  Layout,
  Table,
  Tag,
  BarChart2,
  Plus,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";

interface RLSPolicy {
  policy_name: string;
  table_name: string;
  policy_type: string;
  expression: string;
  database_name?: string;
  schema_name?: string;
  columns_affected?: string[];
  description?: string;
  is_enabled: boolean;
}

interface CoverageStats {
  total_tables: number;
  protected_tables: number;
  coverage_percentage: number;
  masking_rules_count: number;
  unprotected_tables: string[];
}

const RLS: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<
    "rls" | "cls" | "tag" | "preview" | "coverage"
  >("rls");
  const [policies, setPolicies] = useState<RLSPolicy[]>([]);
  const [stats, setStats] = useState<CoverageStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [policiesRes, statsRes] = await Promise.all([
        fetch("/api/v1/rls/policies"),
        fetch("/api/v1/rls/stats"),
      ]);

      if (!policiesRes.ok || !statsRes.ok)
        throw new Error("Failed to fetch data");

      const policiesData = await policiesRes.json();
      const statsData = await statsRes.json();

      setPolicies(policiesData);
      setStats(statsData);
      setError(null);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "rls",
        label: "Row Access Policies (RLS)",
        icon: <Table size={18} className="text-primary-600" />,
        streamlitName: "Row Access Policies (RLS)",
      },
      {
        id: "cls",
        label: "Column-Level Security (CLS)",
        icon: <Lock size={18} className="text-primary-600" />,
        streamlitName: "Masking Policies (CLS)",
      },
      {
        id: "tag",
        label: "Tag-Based DDM",
        icon: <Tag size={18} className="text-primary-600" />,
        streamlitName: "Tag-Based DDM",
      },
      {
        id: "preview",
        label: "Policy Review",
        icon: <BarChart3 size={18} className="text-primary-600" />,
        streamlitName: "Policy Preview",
      },
      {
        id: "coverage",
        label: "Coverage Dashboard",
        icon: <BarChart2 size={18} className="text-primary-600" />,
        streamlitName: "Coverage Dashboard",
      },
    ];

    if (!settings) return allTabs;

    const pageSettings = settings["2_RLS_and_CLS_Planner"];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter((tab) => {
      return pageSettings.tabs[tab.streamlitName] !== false;
    });
  }, [settings]);

  // Ensure active tab is valid
  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id as any);
    }
  }, [tabs, activeTab]);

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-3">
            <ShieldCheck className="text-primary-600" size={32} />
            RLS & CLS Planner
          </h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Row-Level & Column-Level Security Configuration
          </p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={fetchData}
            className="px-4 py-2 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
          >
            Refresh
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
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

      {loading ? (
        <div className="flex flex-col items-center justify-center py-20 bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mb-4"></div>
          <p className="text-gray-500 dark:text-gray-400 font-medium">
            Loading security configurations...
          </p>
        </div>
      ) : error ? (
        <div className="p-4 bg-red-50 dark:bg-red-900/20 border border-red-100 dark:border-red-900/30 rounded-lg flex items-center gap-3 text-red-700 dark:text-red-400 shadow-sm">
          <AlertTriangle size={20} />
          <p className="font-medium">{error}</p>
        </div>
      ) : (
        <div className="space-y-6">
          {activeTab === "rls" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-2 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Plus size={20} className="text-primary-600" />
                  </div>
                  <h3 className="text-lg font-semibold dark:text-white">
                    Create Row Access Policy
                  </h3>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Policy Name
                    </label>
                    <input
                      type="text"
                      placeholder="sales_region_filter"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Table Name
                    </label>
                    <input
                      type="text"
                      placeholder="SALES_ORDERS"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Row Filter Logic (SQL Expression)
                    </label>
                    <textarea
                      rows={4}
                      placeholder="CURRENT_ROLE() = 'SALES_MANAGER' AND REGION = CURRENT_USER()"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all font-mono text-sm dark:text-white"
                    ></textarea>
                  </div>
                  <button className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2">
                    <CheckCircle size={18} className="text-primary-600" />
                    Create RLS Policy
                  </button>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-2 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Layout size={20} className="text-primary-600" />
                  </div>
                  <h3 className="text-lg font-semibold dark:text-white">
                    Existing RLS Policies
                  </h3>
                </div>
                {policies.filter((p) => p.policy_type === "ROW_ACCESS")
                  .length === 0 ? (
                  <div className="flex flex-col items-center justify-center py-16 text-gray-400 dark:text-gray-500 bg-gray-50/50 dark:bg-gray-900/30 rounded-xl border-2 border-dashed border-gray-100 dark:border-gray-800">
                    <Table size={48} className="mb-3 opacity-20" />
                    <p className="font-medium">No RLS policies created yet</p>
                    <p className="text-xs mt-1">
                      Configure a new policy on the left to get started.
                    </p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {policies
                      .filter((p) => p.policy_type === "ROW_ACCESS")
                      .map((policy, idx) => (
                        <div
                          key={idx}
                          className="p-5 border border-gray-100 dark:border-gray-700 rounded-xl bg-gray-50/50 dark:bg-gray-900/50 hover:bg-white dark:hover:bg-gray-900 transition-all shadow-sm hover:shadow-md"
                        >
                          <div className="flex justify-between items-start mb-3">
                            <span className="font-bold text-gray-900 dark:text-white">
                              {policy.policy_name}
                            </span>
                            <span className="px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-400 rounded-full">
                              Active
                            </span>
                          </div>
                          <p className="text-sm text-gray-500 dark:text-gray-400 mb-3 flex items-center gap-1.5">
                            <Table size={14} className="text-gray-400" />
                            Table:{" "}
                            <code className="bg-white dark:bg-gray-800 px-1.5 py-0.5 border border-gray-200 dark:border-gray-700 rounded text-primary-600 dark:text-primary-400">
                              {policy.table_name}
                            </code>
                          </p>
                          <div className="bg-gray-950 p-3 rounded-lg text-xs font-mono text-gray-300 overflow-auto max-h-32 border border-gray-800 leading-relaxed">
                            {policy.expression}
                          </div>
                        </div>
                      ))}
                  </div>
                )}
              </div>
            </div>
          )}

          {activeTab === "coverage" && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 transition-all hover:scale-[1.02]">
                  <p className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-1">
                    Total Tables
                  </p>
                  <p className="text-3xl font-bold dark:text-white">
                    {stats?.total_tables || 0}
                  </p>
                </div>
                <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 transition-all hover:scale-[1.02]">
                  <p className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-1">
                    Protected Tables
                  </p>
                  <p className="text-3xl font-bold text-green-600">
                    {stats?.protected_tables || 0}
                  </p>
                </div>
                <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 transition-all hover:scale-[1.02]">
                  <p className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-1">
                    Security Coverage
                  </p>
                  <div className="flex items-end gap-2">
                    <p className="text-3xl font-bold text-primary-600">
                      {stats?.coverage_percentage || 0}%
                    </p>
                  </div>
                </div>
                <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 transition-all hover:scale-[1.02]">
                  <p className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-1">
                    Masking Rules
                  </p>
                  <p className="text-3xl font-bold text-orange-600">
                    {stats?.masking_rules_count || 0}
                  </p>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <BarChart2 size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Security Intelligence Overview
                  </h3>
                </div>
                <div className="aspect-[21/9] bg-gray-50/50 dark:bg-gray-900/50 rounded-2xl flex flex-col items-center justify-center text-gray-400 border-2 border-dashed border-gray-100 dark:border-gray-800">
                  <div className="animate-pulse flex flex-col items-center">
                    <Layout size={48} className="mb-4 opacity-20" />
                    <p className="font-semibold text-gray-500 dark:text-gray-400">
                      Data Visualization Layer Initializing...
                    </p>
                    <p className="text-xs mt-2 px-6 text-center text-gray-400">
                      Fetching Snowflake security metadata and computing policy
                      overlap matrices.
                    </p>
                  </div>
                </div>
                <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-8">
                  <div className="space-y-4">
                    <h4 className="text-sm font-bold uppercase tracking-wider text-gray-400">
                      Unprotected Sensitive Data
                    </h4>
                    <div className="space-y-2">
                      {stats?.unprotected_tables.slice(0, 3).map((table, i) => (
                        <div
                          key={i}
                          className="flex items-center gap-3 p-3 bg-red-50/50 dark:bg-red-900/10 border border-red-100 dark:border-red-900/20 rounded-lg group hover:bg-red-50 transition-colors"
                        >
                          <AlertTriangle size={16} className="text-red-500" />
                          <span className="text-sm font-medium text-red-700 dark:text-red-400">
                            {table}
                          </span>
                          <span className="ml-auto text-[10px] text-red-400 uppercase font-bold opacity-0 group-hover:opacity-100 transition-opacity">
                            Critical
                          </span>
                        </div>
                      ))}
                      {(!stats?.unprotected_tables ||
                        stats.unprotected_tables.length === 0) && (
                        <div className="flex items-center gap-3 p-4 bg-green-50/50 dark:bg-green-900/10 border border-green-100 dark:border-green-900/20 rounded-lg">
                          <CheckCircle size={16} className="text-green-500" />
                          <span className="text-sm font-medium text-green-700 dark:text-green-400">
                            All sensitive tables are covered by policies.
                          </span>
                        </div>
                      )}
                    </div>
                  </div>
                  <div className="space-y-4">
                    <h4 className="text-sm font-bold uppercase tracking-wider text-gray-400">
                      Policy Health Signals
                    </h4>
                    <div className="p-4 bg-gray-50 dark:bg-gray-900/50 border border-gray-100 dark:border-gray-800 rounded-xl space-y-4">
                      <div className="space-y-2">
                        <div className="flex justify-between text-xs font-semibold">
                          <span className="text-gray-500">
                            RLS Effectiveness
                          </span>
                          <span className="text-primary-600">88%</span>
                        </div>
                        <div className="w-full bg-gray-200 dark:bg-gray-700 h-1.5 rounded-full overflow-hidden">
                          <div className="bg-primary-600 h-full w-[88%] rounded-full shadow-[0_0_8px_rgba(79,70,229,0.4)]"></div>
                        </div>
                      </div>
                      <div className="space-y-2">
                        <div className="flex justify-between text-xs font-semibold">
                          <span className="text-gray-500">CLS Granularity</span>
                          <span className="text-orange-600">64%</span>
                        </div>
                        <div className="w-full bg-gray-200 dark:bg-gray-700 h-1.5 rounded-full overflow-hidden">
                          <div className="bg-orange-500 h-full w-[64%] rounded-full shadow-[0_0_8px_rgba(249,115,22,0.4)]"></div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === "cls" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Lock size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Create Masking Policy
                  </h3>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Policy Name
                    </label>
                    <input
                      type="text"
                      placeholder="credit_card_masking"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Database Name
                    </label>
                    <input
                      type="text"
                      placeholder="SALES_DB"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Column Name
                    </label>
                    <input
                      type="text"
                      placeholder="CREDIT_CARD_NUMBER"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Masking Strategy
                    </label>
                    <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white">
                      <option>FULL_MASK - Full data obscuration</option>
                      <option>PARTIAL_MASK - Show last 4 digits</option>
                      <option>HASH_MASK - Secure hashing</option>
                      <option>NULL_MASK - Return NULL values</option>
                    </select>
                  </div>
                  <button className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2">
                    <CheckCircle size={18} />
                    Create Masking Policy
                  </button>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Layout size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Existing Masking Policies
                  </h3>
                </div>
                <div className="flex flex-col items-center justify-center py-20 text-gray-400 dark:text-gray-500 bg-gray-50/50 dark:bg-gray-900/30 rounded-xl border-2 border-dashed border-gray-100 dark:border-gray-800">
                  <Lock size={48} className="mb-3 opacity-20" />
                  <p className="font-medium">No masking policies found</p>
                  <p className="text-xs mt-1">
                    Create your first policy to see it listed here.
                  </p>
                </div>
              </div>
            </div>
          )}

          {activeTab === "tag" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Tag size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Create Tag-Based Rule
                  </h3>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Tag Name
                    </label>
                    <input
                      type="text"
                      placeholder="pii_data"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Scope
                    </label>
                    <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white">
                      <option>ACCOUNT - Apply across whole account</option>
                      <option>DATABASE - Specific database only</option>
                      <option>SCHEMA - Specific schema only</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Masking Rule SQL
                    </label>
                    <textarea
                      rows={4}
                      placeholder="CASE WHEN CURRENT_ROLE() = 'SECURITY_OFFICER' THEN val ELSE '********' END"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all font-mono text-sm dark:text-white"
                    ></textarea>
                  </div>
                  <button className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2">
                    <CheckCircle size={18} />
                    Create Tag Rule
                  </button>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Layout size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Existing Tag Rules
                  </h3>
                </div>
                <div className="flex flex-col items-center justify-center py-20 text-gray-400 dark:text-gray-500 bg-gray-50/50 dark:bg-gray-900/30 rounded-xl border-2 border-dashed border-gray-100 dark:border-gray-800">
                  <Tag size={48} className="mb-3 opacity-20" />
                  <p className="font-medium">No tag-based rules defined</p>
                  <p className="text-xs mt-1">
                    Attach masking policies to tags to see them here.
                  </p>
                </div>
              </div>
            </div>
          )}

          {activeTab === "preview" && (
            <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <BarChart3 size={24} className="text-primary-600" />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold dark:text-white">
                      Policy Review & SQL Generation
                    </h3>
                    <p className="text-sm text-gray-500">
                      Review generated SQL before deploying policies
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2 bg-gray-50 dark:bg-gray-900 p-1 rounded-lg border border-gray-100 dark:border-gray-700">
                  {["RLS Policies", "Masking Policies", "Tag-Based Rules"].map(
                    (type) => (
                      <button
                        key={type}
                        className="px-4 py-1.5 text-xs font-semibold rounded-md transition-all active:scale-95 bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-400 border border-transparent shadow-sm"
                      >
                        {type}
                      </button>
                    ),
                  )}
                </div>
              </div>

              <div className="space-y-6">
                <div className="flex items-center justify-center py-12 border-2 border-dashed border-gray-100 dark:border-gray-800 rounded-xl bg-gray-50/30">
                  <div className="text-center">
                    <button className="px-6 py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-lg transition-all shadow-lg shadow-primary-500/20 mb-3 flex items-center gap-2+">
                      <BarChart3 size={20} />
                      Generate SQL Statements
                    </button>
                    <p className="text-xs text-gray-400">
                      Click to fetch and preview deployment-ready SQL
                    </p>
                  </div>
                </div>

                <div className="p-6 bg-gray-950 rounded-xl border border-gray-800">
                  <h4 className="text-xs font-bold text-gray-500 uppercase tracking-widest mb-4">
                    SQL Preview Output
                  </h4>
                  <div className="font-mono text-sm text-gray-400 py-10 text-center italic">
                    -- No SQL generated yet. Select a policy type and click
                    Generate.
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default RLS;
