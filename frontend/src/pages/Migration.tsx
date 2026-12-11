import React, { useState, useMemo, useEffect, useCallback } from "react";
import {
  Rocket,
  ClipboardList,
  Download,
  FileText,
  Play,
  Trash2,
  Building,
  CheckCircle,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";
import { PageHeader } from "@/components/ui/PageHeader";
import { AssessmentTab } from "@/components/migration/AssessmentTab";
import { ImportNormalizeTab } from "@/components/migration/ImportNormalizeTab";
import { PlanDryRunTab } from "@/components/migration/PlanDryRunTab";
import { StagedExecutionTab } from "@/components/migration/StagedExecutionTab";
import { CleanupTab } from "@/components/migration/CleanupTab";
import { SectorSpecificTab } from "@/components/migration/SectorSpecificTab";
import { PostMigrationTab } from "@/components/migration/PostMigrationTab";
import type { PhaseExecutionResponse, PlanResponse, RoleMapping } from "@/types/migration";

const Migration: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("assessment");
  // Workspace shared across tabs: the mappings drive plan, execution, cleanup and validation.
  const [mappings, setMappingsState] = useState<RoleMapping[]>([]);
  const [plan, setPlan] = useState<PlanResponse | null>(null);
  const [phaseResults, setPhaseResults] = useState<Record<number, PhaseExecutionResponse>>({});

  const setMappings = useCallback((m: RoleMapping[]) => {
    setMappingsState(m);
    setPlan(null);
    setPhaseResults({});
  }, []);
  const recordPhase = useCallback(
    (r: PhaseExecutionResponse) => setPhaseResults((prev) => ({ ...prev, [r.phase]: r })),
    [],
  );

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "assessment",
        label: "Assessment",
        icon: <ClipboardList size={18} className="text-primary-600" />,
        settingsKey: "Assessment",
      },
      {
        id: "import",
        label: "Import & Normalize",
        icon: <Download size={18} className="text-primary-600" />,
        settingsKey: "Import & Normalize",
      },
      {
        id: "plan",
        label: "Plan & Dry Run",
        icon: <FileText size={18} className="text-primary-600" />,
        settingsKey: "Plan & Dry Run",
      },
      {
        id: "execution",
        label: "Staged Execution",
        icon: <Play size={18} className="text-primary-600" />,
        settingsKey: "Staged Execution",
      },
      {
        id: "cleanup",
        label: "Cleanup",
        icon: <Trash2 size={18} className="text-primary-600" />,
        settingsKey: "Cleanup",
      },
      {
        id: "sector",
        label: "Sector-Specific",
        icon: <Building size={18} className="text-primary-600" />,
        settingsKey: "Sector-Specific",
      },
      {
        id: "post-migration",
        label: "Post-Migration",
        icon: <CheckCircle size={18} className="text-primary-600" />,
        settingsKey: "Post-Migration",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["10_Migration_Studio"];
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
        title="Migration Studio"
        description="Automated tools for RBAC normalization and migration from legacy structures."
        icon={<Rocket size={32} />}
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
        {activeTab === "assessment" && <AssessmentTab />}
        {activeTab === "import" && <ImportNormalizeTab mappings={mappings} onMappingsChange={setMappings} />}
        {activeTab === "plan" && <PlanDryRunTab mappings={mappings} plan={plan} onPlanChange={setPlan} />}
        {activeTab === "execution" && (
          <StagedExecutionTab mappings={mappings} results={phaseResults} onResult={recordPhase} />
        )}
        {activeTab === "cleanup" && <CleanupTab mappings={mappings} />}
        {activeTab === "sector" && <SectorSpecificTab onLoad={setMappings} />}
        {activeTab === "post-migration" && <PostMigrationTab mappings={mappings} />}
      </div>
    </div>
  );
};

export default Migration;
