import React, { useState, useMemo, useEffect } from "react";
import {
  Users,
  UserPlus,
  UserCheck,
  UserMinus,
  Key,
  Briefcase,
  Bot,
} from "lucide-react";
import { useSettings } from "@/hooks/useSettings";
import UserProvisioning from "@/components/users/provisioning/UserProvisioning";
import RoleAndSoDAssignment from "@/components/users/roles/RoleAndSoDAssignment";
import UserOffboarding from "@/components/users/offboarding/UserOffboarding";
import CredentialsAndTokens from "@/components/users/credentials/CredentialsAndTokens";
import PartnerAccess from "@/components/users/partner/PartnerAccess";
import ServiceAccounts from "@/components/users/service-accounts/ServiceAccounts";
import { PageHeader } from "@/components/ui/PageHeader";

import { Tabs } from "@/components/ui/Tabs";
import type { TabItem } from "@/components/ui/Tabs";
import { useProviderName } from '@/hooks/useProvider'

interface UserManagementTabItem extends TabItem {
  streamlitName: string;
}

const UserManagement: React.FC = () => {
  const providerName = useProviderName()
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("provisioning");

  const tabs = useMemo<TabItem[]>(() => {
    const allTabs: UserManagementTabItem[] = [
      {
        id: "provisioning",
        label: "User Provisioning",
        icon: <UserPlus size={18} className="text-primary-600" />,
        streamlitName: "User Provisioning",
      },
      {
        id: "roles",
        label: "Role & SoD Assignment",
        icon: <UserCheck size={18} className="text-primary-600" />,
        streamlitName: "Role & SoD Assignment",
      },
      {
        id: "offboarding",
        label: "User Offboarding",
        icon: <UserMinus size={18} className="text-primary-600" />,
        streamlitName: "User Offboarding",
      },
      {
        id: "credentials",
        label: "Credentials & Tokens",
        icon: <Key size={18} className="text-primary-600" />,
        streamlitName: "Credentials & Tokens",
      },
      {
        id: "partner",
        label: "Partner Access",
        icon: <Briefcase size={18} className="text-primary-600" />,
        streamlitName: "Partner & Contractor Access",
      },
      {
        id: "service-accounts",
        label: "Service Accounts",
        icon: <Bot size={18} className="text-primary-600" />,
        streamlitName: "Service Accounts",
      },
    ];

    if (!settings) return allTabs.map(({ id, label, icon }) => ({ id, label, icon }));
    const pageSettings = settings["5_User_Management"];
    if (!pageSettings?.tabs) return allTabs.map(({ id, label, icon }) => ({ id, label, icon }));

    return allTabs
      .filter((tab) => pageSettings.tabs?.[tab.streamlitName] !== false)
      .map(({ id, label, icon }) => ({ id, label, icon }));
  }, [settings]);

  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  return (
    <div className="space-y-8">
      <PageHeader
        title="User Management"
        description={`Provisioning, role assignment, and offboarding workflows for ${providerName} users.`}
        icon={<Users size={24} />}
      />

      <Tabs
        items={tabs}
        activeId={activeTab}
        onChange={(id) => setActiveTab(id)}
      />

      <div className="min-h-[400px]">
        {activeTab === "provisioning" && <UserProvisioning />}
        {activeTab === "roles" && <RoleAndSoDAssignment />}
        {activeTab === "offboarding" && <UserOffboarding />}
        {activeTab === "credentials" && <CredentialsAndTokens />}
        {activeTab === "partner" && <PartnerAccess />}
        {activeTab === "service-accounts" && <ServiceAccounts />}
      </div>
    </div>
  );
};


export default UserManagement;
