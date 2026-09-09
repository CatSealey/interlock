import { useState, useEffect, useMemo } from "react";
import { ShieldCheck, Table, Lock, Tag, BarChart3, BarChart2 } from "lucide-react";
import { useSettings } from "../hooks/useSettings";
import { useRLSPolicies, useRLSStats } from "../hooks/useRLS";
import { PageHeader } from "@/components/ui/PageHeader";
import { Button } from "@/components/ui/Button";
import { Tabs } from "@/components/ui/Tabs";
import type { TabItem } from "@/components/ui/Tabs";
import RowAccessPoliciesTab from "@/components/fgac/row-access-policies/RowAccessPoliciesTab";
import MaskingPoliciesTab from "@/components/fgac/masking-policies/MaskingPoliciesTab";
import TagBasedDdmTab from "@/components/fgac/tag-based-ddm/TagBasedDdmTab";
import PolicyReviewTab from "@/components/fgac/policy-review/PolicyReviewTab";
import CoverageDashboardTab from "@/components/fgac/coverage-dashboard/CoverageDashboardTab";

type TabId = "rls" | "cls" | "tag" | "preview" | "coverage";

interface FgacTabItem extends TabItem {
  streamlitName: string;
}

export default function FGAC() {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<TabId>("rls");
  const { refetch: refetchPolicies } = useRLSPolicies();
  const { refetch: refetchStats } = useRLSStats();

  const tabs = useMemo<TabItem[]>(() => {
    const allTabs: FgacTabItem[] = [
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
        streamlitName: "Column-Level Security (CLS)",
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
        streamlitName: "Policy Review",
      },
      {
        id: "coverage",
        label: "Coverage Dashboard",
        icon: <BarChart2 size={18} className="text-primary-600" />,
        streamlitName: "Coverage Dashboard",
      },
    ];

    if (!settings) return allTabs.map(({ id, label, icon }) => ({ id, label, icon }));

    const pageSettings = settings["2_FGAC_Planner"];
    if (!pageSettings?.tabs) return allTabs.map(({ id, label, icon }) => ({ id, label, icon }));

    return allTabs
      .filter((tab) => pageSettings.tabs?.[tab.streamlitName] !== false)
      .map(({ id, label, icon }) => ({ id, label, icon }));
  }, [settings]);

  // Ensure active tab is valid if tabs change
  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id as TabId);
    }
  }, [tabs, activeTab]);

  const fetchData = () => {
    refetchPolicies();
    refetchStats();
  };

  return (
    <div className="space-y-8">
      <PageHeader
        title="FGAC Planner"
        description="Fine-Grained Access Control Configuration"
        icon={<ShieldCheck size={32} />}
        actions={
          <Button
            onClick={fetchData}
            variant="ghost"
            className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700"
          >
            Refresh Data
          </Button>
        }
      />

      <Tabs
        items={tabs}
        activeId={activeTab}
        onChange={(id) => setActiveTab(id as TabId)}
      />

      <div className="min-h-[400px]">
        {activeTab === "rls" && <RowAccessPoliciesTab />}
        {activeTab === "cls" && <MaskingPoliciesTab />}
        {activeTab === "tag" && <TagBasedDdmTab />}
        {activeTab === "preview" && <PolicyReviewTab />}
        {activeTab === "coverage" && <CoverageDashboardTab />}
      </div>
    </div>
  );
}
