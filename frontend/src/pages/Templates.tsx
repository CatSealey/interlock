import React, { useState, useMemo, useEffect } from "react";
import {
  FileText,
  BookOpen,
  Building,
  Search,
  Book,
  PenTool,
  Lock,
  CheckCircle,
  GraduationCap,
  ClipboardList,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";
import { PageHeader } from "@/components/ui/PageHeader";
import { TemplateLibraryTab } from "@/components/templates/TemplateLibraryTab";
import { SectorGuidanceTab } from "@/components/templates/SectorGuidanceTab";
import { AccessReviewTab } from "@/components/templates/AccessReviewTab";
import { RoleRegisterTab } from "@/components/templates/RoleRegisterTab";
import { ChangeRequestsTab } from "@/components/templates/ChangeRequestsTab";
import { BespokeApprovalsTab } from "@/components/templates/BespokeApprovalsTab";
import { ComplianceDocsTab } from "@/components/templates/ComplianceDocsTab";
import { BestPracticesTab } from "@/components/templates/BestPracticesTab";
import { TrainingTab } from "@/components/templates/TrainingTab";
import { AuditTrailTab } from "@/components/templates/AuditTrailTab";

const Templates: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("library");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "library",
        label: "Template Library",
        icon: <BookOpen size={18} className="text-primary-600" />,
        settingsKey: "Template Library",
      },
      {
        id: "sector",
        label: "Sector Guidance",
        icon: <Building size={18} className="text-primary-600" />,
        settingsKey: "Sector Guidance",
      },
      {
        id: "review",
        label: "Access Review",
        icon: <Search size={18} className="text-primary-600" />,
        settingsKey: "Access Review",
      },
      {
        id: "register",
        label: "Role Register",
        icon: <Book size={18} className="text-primary-600" />,
        settingsKey: "Role Register",
      },
      {
        id: "requests",
        label: "Change Requests",
        icon: <PenTool size={18} className="text-primary-600" />,
        settingsKey: "Change Requests",
      },
      {
        id: "approvals",
        label: "Bespoke Approvals",
        icon: <Lock size={18} className="text-primary-600" />,
        settingsKey: "Bespoke Approvals",
      },
      {
        id: "compliance",
        label: "Compliance Docs",
        icon: <CheckCircle size={18} className="text-primary-600" />,
        settingsKey: "Compliance Docs",
      },
      {
        id: "best-practices",
        label: "Best Practices",
        icon: <GraduationCap size={18} className="text-primary-600" />,
        settingsKey: "Best Practices",
      },
      {
        id: "training",
        label: "Training",
        icon: <GraduationCap size={18} className="text-primary-600" />,
        settingsKey: "Training",
      },
      {
        id: "audit",
        label: "Audit Trail",
        icon: <ClipboardList size={18} className="text-primary-600" />,
        settingsKey: "Audit Trail",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["11_Governance_Templates"];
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
        title="Governance Templates"
        description="Pre-defined security blueprints and sector-specific guidance library."
        icon={<FileText size={32} />}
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
        {activeTab === "library" && <TemplateLibraryTab />}
        {activeTab === "sector" && <SectorGuidanceTab />}
        {activeTab === "review" && <AccessReviewTab />}
        {activeTab === "register" && <RoleRegisterTab />}
        {activeTab === "requests" && <ChangeRequestsTab />}
        {activeTab === "approvals" && <BespokeApprovalsTab />}
        {activeTab === "compliance" && <ComplianceDocsTab />}
        {activeTab === "best-practices" && <BestPracticesTab />}
        {activeTab === "training" && <TrainingTab />}
        {activeTab === "audit" && <AuditTrailTab />}
      </div>
    </div>
  );
};

export default Templates;
