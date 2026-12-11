import React, { useState, useMemo, useEffect } from "react";
import {
  Link2,
  Bell,
  BarChart2,
  Shield,
  Anchor,
  Key,
  Scroll,
  Globe,
  CheckCircle,
  Settings,
  ClipboardList,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";
import { PageHeader } from "@/components/ui/PageHeader";
import { ProviderPanel } from "@/components/integrations/ProviderPanel";
import { WebhooksPanel } from "@/components/integrations/WebhooksPanel";
import { CredentialsPanel } from "@/components/integrations/CredentialsPanel";
import { KeysCertsPanel } from "@/components/integrations/KeysCertsPanel";
import { NetworkRulesPanel } from "@/components/integrations/NetworkRulesPanel";
import { TestingPanel } from "@/components/integrations/TestingPanel";
import { ConfigurationPanel } from "@/components/integrations/ConfigurationPanel";
import { AuditLogPanel } from "@/components/integrations/AuditLogPanel";
import type { IntegrationCategory } from "@/types/integrations";

const CATEGORY_TAB: Record<IntegrationCategory, string> = {
  notifications: "notifications",
  data_tools: "data-tools",
  identity_providers: "idp",
};

const Integrations: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("notifications");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "notifications",
        label: "Notifications",
        icon: <Bell size={18} className="text-primary-600" />,
        settingsKey: "Notifications",
      },
      {
        id: "data-tools",
        label: "Data Tools",
        icon: <BarChart2 size={18} className="text-primary-600" />,
        settingsKey: "Data Tools",
      },
      {
        id: "idp",
        label: "Identity Providers",
        icon: <Shield size={18} className="text-primary-600" />,
        settingsKey: "Identity Providers",
      },
      {
        id: "webhooks",
        label: "Custom Webhooks",
        icon: <Anchor size={18} className="text-primary-600" />,
        settingsKey: "Custom Webhooks",
      },
      {
        id: "credentials",
        label: "Credentials",
        icon: <Key size={18} className="text-primary-600" />,
        settingsKey: "Credentials",
      },
      {
        id: "certificates",
        label: "Keys & Certificates",
        icon: <Scroll size={18} className="text-primary-600" />,
        settingsKey: "Keys & Certificates",
      },
      {
        id: "network-rules",
        label: "Network Rules",
        icon: <Globe size={18} className="text-primary-600" />,
        settingsKey: "Network Rules",
      },
      {
        id: "testing",
        label: "Testing",
        icon: <CheckCircle size={18} className="text-primary-600" />,
        settingsKey: "Testing",
      },
      {
        id: "config",
        label: "Configuration",
        icon: <Settings size={18} className="text-primary-600" />,
        settingsKey: "Configuration",
      },
      {
        id: "audit",
        label: "Audit Log",
        icon: <ClipboardList size={18} className="text-primary-600" />,
        settingsKey: "Audit Log",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["8_Integrations"];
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
        title="External Integrations"
        description="Connect InterLock to external tools, notifications, and identity providers."
        icon={<Link2 size={32} />}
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
        {activeTab === "notifications" && (
          <ProviderPanel
            category="notifications"
            title="Notification Channels"
            subtitle="Slack, Microsoft Teams and email delivery settings"
            icon={<Bell size={20} />}
          />
        )}
        {activeTab === "data-tools" && (
          <ProviderPanel
            category="data_tools"
            title="Data Tool Integrations"
            subtitle="Sync roles and metadata with external transformation and BI tools"
            icon={<BarChart2 size={20} />}
          />
        )}
        {activeTab === "idp" && (
          <ProviderPanel
            category="identity_providers"
            title="Identity Provider (IdP)"
            subtitle="SSO management and automated SCIM provisioning"
            icon={<Shield size={20} />}
          />
        )}
        {activeTab === "webhooks" && <WebhooksPanel />}
        {activeTab === "credentials" && <CredentialsPanel />}
        {activeTab === "certificates" && <KeysCertsPanel />}
        {activeTab === "network-rules" && <NetworkRulesPanel />}
        {activeTab === "testing" && <TestingPanel />}
        {activeTab === "config" && (
          <ConfigurationPanel onConfigure={(c) => setActiveTab(CATEGORY_TAB[c])} />
        )}
        {activeTab === "audit" && <AuditLogPanel />}
      </div>
    </div>
  );
};

export default Integrations;
