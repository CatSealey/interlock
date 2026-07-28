import React, { useState, useMemo, useEffect } from "react";
import { Database, Book, Share2, BarChart2, Tag } from "lucide-react";
import { useSettings } from "../hooks/useSettings";

const DataGovernance: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("catalog");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "catalog",
        label: "Asset Catalog",
        icon: <Book size={18} className="text-primary-600" />,
        streamlitName: "Asset Catalog",
      },
      {
        id: "lineage",
        label: "Data Lineage",
        icon: <Share2 size={18} className="text-primary-600" />,
        streamlitName: "Data Lineage",
      },
      {
        id: "quality",
        label: "Quality Metrics",
        icon: <BarChart2 size={18} className="text-primary-600" />,
        streamlitName: "Quality Metrics",
      },
      {
        id: "labels",
        label: "Sensitivity Labels",
        icon: <Tag size={18} className="text-primary-600" />,
        streamlitName: "Sensitivity Labels",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["9_Data_Governance"];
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
          <Database className="text-primary-600" size={32} />
          Data Governance
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Asset cataloging, data lineage, and sensitivity classification
          mapping.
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
        {activeTab === "catalog" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Book size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Enterprise Asset Catalog
                  </h3>
                  <p className="text-sm text-gray-500">
                    Mapping databases, schemas, and table lineage
                  </p>
                </div>
              </div>
              <div className="flex gap-2">
                <input
                  type="text"
                  placeholder="Search catalog..."
                  className="px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl text-sm outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {[
                { label: "Databases", count: "14", trend: "+2 this month" },
                { label: "Schemas", count: "82", trend: "Active" },
                { label: "Tables", count: "1,421", trend: "Scanned" },
                {
                  label: "Unlabeled",
                  count: "24",
                  trend: "Requires attention",
                },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="p-6 bg-gray-50/50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800"
                >
                  <p className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-1">
                    {stat.label}
                  </p>
                  <p className="text-2xl font-black dark:text-white">
                    {stat.count}
                  </p>
                  <p className="text-[10px] text-primary-600 font-bold mt-1 uppercase">
                    {stat.trend}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === "lineage" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center justify-between mb-8">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Share2 size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Data Lineage & Tracking
                  </h3>
                  <p className="text-sm text-gray-500">
                    Visualize data flow and dependencies across the organization
                  </p>
                </div>
              </div>
            </div>

            <div className="mb-8">
              <label className="block text-xs font-bold text-gray-400 uppercase mb-2">
                Lineage Search
              </label>
              <div className="relative">
                <input
                  type="text"
                  placeholder="e.g., CUSTOMERS_DB.TRANSACTIONS"
                  className="w-full bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all dark:text-white"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8">
              <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                <h4 className="font-bold text-sm dark:text-white mb-4">
                  Source Systems
                </h4>
                <ul className="space-y-3 font-medium text-xs text-gray-600 dark:text-gray-400">
                  <li className="flex items-center gap-2">
                    • ETL Pipeline (Matillion)
                  </li>
                  <li className="flex items-center gap-2">
                    • API Integration (REST)
                  </li>
                  <li className="flex items-center gap-2">
                    • S3 External Stage
                  </li>
                </ul>
              </div>
              <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                <h4 className="font-bold text-sm dark:text-white mb-4">
                  Downstream Uses
                </h4>
                <ul className="space-y-3 font-medium text-xs text-gray-600 dark:text-gray-400">
                  <li className="flex items-center gap-2">
                    • Analytics Dashboard (Tableau)
                  </li>
                  <li className="flex items-center gap-2">
                    • ML Model Training (SageMaker)
                  </li>
                  <li className="flex items-center gap-2">
                    • Financial Reporting
                  </li>
                </ul>
              </div>
            </div>

            <div className="p-12 text-center bg-gray-50 dark:bg-gray-900/30 rounded-2xl border border-dashed border-gray-200 dark:border-gray-800">
              <Share2
                size={48}
                className="text-gray-300 mb-4 animate-spin-slow"
              />
              <h4 className="font-bold dark:text-white mb-2">
                Interactive Lineage Graph
              </h4>
              <p className="text-xs text-gray-500">
                Interactive lineage visualization enables end-to-end data
                tracking. Select an asset above to visualize its map.
              </p>
            </div>
          </div>
        )}

        {activeTab === "quality" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <BarChart2 size={24} />
              </div>
              <div>
                <h3 className="text-xl font-bold dark:text-white">
                  Data Quality Metrics
                </h3>
                <p className="text-sm text-gray-500">
                  Real-time health evaluation and anomaly detection
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
              {[
                {
                  label: "Overall Quality",
                  value: "94%",
                  trend: "+2% ↑",
                  color: "text-emerald-600",
                },
                {
                  label: "Completeness",
                  value: "98%",
                  trend: "Stable",
                  color: "text-primary-600",
                },
                {
                  label: "Accuracy",
                  value: "96%",
                  trend: "Stable",
                  color: "text-primary-600",
                },
                {
                  label: "Timeliness",
                  value: "92%",
                  trend: "-1% ↓",
                  color: "text-amber-600",
                },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="p-6 bg-gray-50/50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800"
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

            <div>
              <h4 className="text-sm font-bold dark:text-white mb-6">
                Recent Quality Issues
              </h4>
              <div className="overflow-hidden border border-gray-100 dark:border-gray-800 rounded-xl">
                <table className="w-full text-left text-xs">
                  <thead className="bg-gray-50 dark:bg-gray-900/80 text-gray-400 uppercase font-bold">
                    <tr>
                      <th className="px-6 py-4">Dataset</th>
                      <th className="px-6 py-4">Issue Type</th>
                      <th className="px-6 py-4">Count</th>
                      <th className="px-6 py-4">Severity</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                    {[
                      {
                        dataset: "CUSTOMERS",
                        issue: "Missing Values",
                        count: 45,
                        severity: "Medium",
                        color: "text-amber-500",
                      },
                      {
                        dataset: "TRANSACTIONS",
                        issue: "Duplicates",
                        count: 128,
                        severity: "Medium",
                        color: "text-amber-500",
                      },
                      {
                        dataset: "USERS",
                        issue: "Out of Range",
                        count: 8,
                        severity: "Low",
                        color: "text-emerald-500",
                      },
                    ].map((row, i) => (
                      <tr
                        key={i}
                        className="hover:bg-gray-50 dark:hover:bg-gray-900/40 transition-colors"
                      >
                        <td className="px-6 py-4 font-bold dark:text-white">
                          {row.dataset}
                        </td>
                        <td className="px-6 py-4 text-gray-500">{row.issue}</td>
                        <td className="px-6 py-4 font-mono dark:text-gray-300">
                          {row.count}
                        </td>
                        <td className="px-6 py-4">
                          <span
                            className={`px-2 py-0.5 rounded-full font-bold uppercase text-[10px] ${row.color} bg-gray-100 dark:bg-gray-800`}
                          >
                            {row.severity}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === "labels" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Tag size={24} />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Sensitivity Classification
                </h3>
              </div>
              <div className="space-y-4">
                {[
                  {
                    label: "PII",
                    color: "bg-rose-500",
                    desc: "Personally Identifiable Information",
                  },
                  {
                    label: "PCI",
                    color: "bg-amber-500",
                    desc: "Payment Card Industry Data",
                  },
                  {
                    label: "Internal",
                    color: "bg-blue-500",
                    desc: "Proprietary Company Information",
                  },
                  {
                    label: "Public",
                    color: "bg-emerald-500",
                    desc: "No sensitivity restrictions",
                  },
                ].map((tag, i) => (
                  <div
                    key={i}
                    className="flex items-center gap-4 p-4 bg-gray-50/50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl"
                  >
                    <div className={`w-3 h-3 rounded-full ${tag.color}`} />
                    <div className="flex-1">
                      <p className="font-bold text-sm dark:text-white">
                        {tag.label}
                      </p>
                      <p className="text-xs text-gray-500">{tag.desc}</p>
                    </div>
                    <button className="text-[10px] font-bold text-primary-600 uppercase">
                      Manage
                    </button>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <h4 className="text-lg font-bold mb-4 dark:text-white">
                Auto-Tagging Rules
              </h4>
              <div className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800 mb-6">
                <p className="text-sm font-medium dark:text-gray-300 mb-4 italic">
                  "If column name matching EMAIL or SSN, apply PII label
                  automatically."
                </p>
                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-bold px-2 py-0.5 bg-green-100 text-green-700 rounded-full">
                    Active
                  </span>
                  <span className="text-[10px] font-bold text-gray-400">
                    Confidence: 98%
                  </span>
                </div>
              </div>
              <button className="w-full py-3 border-2 border-dashed border-gray-200 dark:border-gray-700 rounded-xl text-sm font-bold text-gray-400 hover:border-primary-500 hover:text-primary-600 transition-all">
                Create New Classification Rule
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default DataGovernance;
