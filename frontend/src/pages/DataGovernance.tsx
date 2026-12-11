import React, { useState, useMemo, useEffect } from "react";
import { Database, Book, Share2, BarChart2, Tag } from "lucide-react";
import { useSettings } from "../hooks/useSettings";
import { PageHeader } from "@/components/ui/PageHeader";
import {
  AssetCatalogTab,
  LineageTab,
  QualityTab,
  SensitivityLabelsTab,
} from "@/components/data-governance";

const DataGovernance: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("catalog");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "catalog",
        label: "Asset Catalog",
        icon: <Book size={18} className="text-primary-600" />,
        settingsKey: "Asset Catalog",
      },
      {
        id: "lineage",
        label: "Data Lineage",
        icon: <Share2 size={18} className="text-primary-600" />,
        settingsKey: "Data Lineage",
      },
      {
        id: "quality",
        label: "Quality Metrics",
        icon: <BarChart2 size={18} className="text-primary-600" />,
        settingsKey: "Quality Metrics",
      },
      {
        id: "labels",
        label: "Sensitivity Labels",
        icon: <Tag size={18} className="text-primary-600" />,
        settingsKey: "Sensitivity Labels",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["9_Data_Governance"];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter(
      (tab) => pageSettings.tabs?.[tab.settingsKey] !== false,
    );
  }, [settings]);

  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  return (
    <div>
      <PageHeader
        title="Data Governance"
        description="Asset cataloging, data lineage, and sensitivity classification mapping."
        icon={<Database size={32} />}
      />

      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-6 py-4 text-sm whitespace-nowrap border-b-2 transition-all duration-200 ${activeTab === tab.id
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
        {activeTab === "catalog" && <AssetCatalogTab />}
        {activeTab === "lineage" && <LineageTab />}
        {activeTab === "quality" && <QualityTab />}
        {activeTab === "labels" && <SensitivityLabelsTab />}
      </div>
    </div>
  );
};

export default DataGovernance;
