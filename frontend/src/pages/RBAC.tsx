import { useState, useMemo, useEffect } from "react";
import {
  Lock,
  TreeDeciduous,
  Database,
  Rocket,
  Wrench,
  Activity,
  ShieldAlert,
  SlidersHorizontal,
} from "lucide-react";
import RoleMutationStudio from "@/components/studio/RoleMutationStudio";
import AccountRolesTree from "@/components/rbac/AccountRolesTree";
import ReconciliationGrid from "@/components/drift/ReconciliationGrid";
import LifecycleProvisioningWizard from "@/components/rbac/LifecycleProvisioningWizard";
import DatabaseRoleGovernance from "@/components/governance/DatabaseRoleGovernance";
import AutoRevokeGuardrails from "@/components/guardrails/AutoRevokeGuardrails";
import { GovernanceSetup } from "@/components/rbac/GovernanceSetup";
import { useSettings } from "@/hooks/useSettings";
import { PageHeader } from "@/components/ui/PageHeader";

import { Tabs } from "@/components/ui/Tabs";
import type { TabItem } from "@/components/ui/Tabs";

type TabId =
  | "account-roles"
  | "database-roles"
  | "provisioning"
  | "studio"
  | "reconciliation"
  | "auto-revoke"
  | "governance-setup";

interface RbacTabItem extends TabItem {
  streamlitName: string;
}

interface RbacNavigationState {
  selectedRole?: string;
  parentRole?: string;
  cloneSource?: string;
  focusRole?: string;
}

export default function RBAC() {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<TabId>("account-roles");
  const [navigationState, setNavigationState] = useState<RbacNavigationState>({});

  const tabs = useMemo<TabItem[]>(() => {
    const allTabs: RbacTabItem[] = [
      {
        id: "account-roles",
        label: "Account Roles",
        icon: <TreeDeciduous size={18} className="text-primary-600" />,
        streamlitName: "Account Roles",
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
      {
        id: "governance-setup",
        label: "Governance Setup",
        icon: <SlidersHorizontal size={18} className="text-primary-600" />,
        streamlitName: "Governance Setup",
      },
    ];

    if (!settings) return allTabs.map(({ id, label, icon }) => ({ id, label, icon }));

    const pageSettings = settings["1_RBAC_Orchestration"];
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

  const handleNavigateToTab = (tabId: string, data?: RbacNavigationState) => {
    setNavigationState(data ?? {});
    setActiveTab(tabId as TabId);
  };

  return (
    <div className="space-y-8">
      <PageHeader
        title="RBAC Orchestration"
        description="Complete role-based access control lifecycle management, hierarchy visualization, and drift detection."
        icon={<Lock size={32} />}
      />

      <Tabs
        items={tabs}
        activeId={activeTab}
        onChange={(id) => setActiveTab(id as TabId)}
      />

      <div className="min-h-[400px]">
        {activeTab === "account-roles" && (
          <AccountRolesTree onNavigateToTab={handleNavigateToTab} />
        )}
        {activeTab === "database-roles" && <DatabaseRoleGovernance />}
        {activeTab === "provisioning" && <LifecycleProvisioningWizard parentRole={navigationState.parentRole} cloneSource={navigationState.cloneSource} />}
        {activeTab === "studio" && <RoleMutationStudio selectedRole={navigationState.selectedRole} />}
        {activeTab === "reconciliation" && <ReconciliationGrid focusRole={navigationState.focusRole} />}
        {activeTab === "auto-revoke" && <AutoRevokeGuardrails />}
        {activeTab === "governance-setup" && <GovernanceSetup />}
      </div>
    </div>
  );
}

