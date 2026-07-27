import { useState, useMemo, useEffect } from "react";
import {
  Shield,
  TreeDeciduous,
  Package,
  Database,
  Rocket,
  Wrench,
  Activity,
  ShieldAlert,
} from "lucide-react";
import RoleMutationStudio from "@/components/RoleMutationStudio";
import AccountRolesTree from "@/components/AccountRolesTree";
import ReconciliationGrid from "@/components/ReconciliationGrid";
import LifecycleProvisioningWizard from "@/components/LifecycleProvisioningWizard";
import DatabaseRoleGovernance from "@/components/DatabaseRoleGovernance";
import AutoRevokeGuardrails from "@/components/AutoRevokeGuardrails";
import QuickStartTemplates from "@/components/QuickStartTemplates";
import { useSettings } from "@/hooks/useSettings";

type TabId =
  | "account-roles"
  | "templates"
  | "database-roles"
  | "provisioning"
  | "studio"
  | "reconciliation"
  | "auto-revoke";

export default function RBAC() {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<TabId>("account-roles");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "account-roles",
        label: "Account Roles",
        icon: <TreeDeciduous size={18} className="text-primary-600" />,
        streamlitName: "Account Roles",
      },
      {
        id: "templates",
        label: "Quick Start Templates",
        icon: <Package size={18} className="text-primary-600" />,
        streamlitName: "Quick Start Templates",
      },
      {
        id: "database-roles",
        label: "Database Roles",
        icon: <Database size={18} className="text-primary-600" />,
        streamlitName: "Database Role Governance",
      },
      {
        id: "provisioning",
        label: "Lifecycle Provisioning",
        icon: <Rocket size={18} className="text-primary-600" />,
        streamlitName: "Provisioning",
      },
      {
        id: "studio",
        label: "Role Mutation Studio",
        icon: <Wrench size={18} className="text-primary-600" />,
        streamlitName: "Mutation Studio",
      },
      {
        id: "reconciliation",
        label: "Reconciliation & Drift",
        icon: <Activity size={18} className="text-primary-600" />,
        streamlitName: "Reconciliation & Drift",
      },
      {
        id: "auto-revoke",
        label: "Auto-Revoke & Guardrails",
        icon: <ShieldAlert size={18} className="text-primary-600" />,
        streamlitName: "Auto-Revoke",
      },
    ] as const;

    if (!settings) return [...allTabs];

    const pageSettings = settings["1_RBAC_Orchestration"];
    if (!pageSettings?.tabs) return [...allTabs];

    return allTabs.filter((tab) => {
      // Check if visible in settings
      return pageSettings.tabs[tab.streamlitName] !== false;
    });
  }, [settings]);

  // Ensure active tab is valid if tabs change
  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  const handleNavigateToTab = (tabId: string) => {
    setActiveTab(tabId as TabId);
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-3">
          <Shield className="text-primary-600" size={32} />
          RBAC Orchestration
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Manage roles, permissions, and access control
        </p>
      </div>

      {/* Tabs */}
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

      {/* Tab Content */}
      <div className="min-h-[400px]">
        {activeTab === "account-roles" && (
          <AccountRolesTree onNavigateToTab={handleNavigateToTab} />
        )}
        {activeTab === "templates" && <QuickStartTemplates />}
        {activeTab === "database-roles" && <DatabaseRoleGovernance />}
        {activeTab === "provisioning" && <LifecycleProvisioningWizard />}
        {activeTab === "studio" && <RoleMutationStudio />}
        {activeTab === "reconciliation" && <ReconciliationGrid />}
        {activeTab === "auto-revoke" && <AutoRevokeGuardrails />}
      </div>
    </div>
  );
}
