import React, { useState, useMemo, useEffect } from "react";
import {
  Users,
  UserPlus,
  UserCheck,
  UserMinus,
  Key,
  Briefcase,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";
import UserProvisioning from "../components/UserProvisioning";
import RoleAndSoDAssignment from "../components/RoleAndSoDAssignment";
import UserOffboarding from "../components/UserOffboarding";
import CredentialsAndTokens from "../components/CredentialsAndTokens";
import PartnerAccess from "../components/PartnerAccess";

const UserManagement: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("provisioning");

  const tabs = useMemo(() => {
    const allTabs = [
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
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["5_User_Management"];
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
          <Users className="text-primary-600" size={32} />
          User Management
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Provisioning, role assignment, and offboarding workflows for Snowflake
          users.
        </p>
      </div>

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
        {activeTab === "provisioning" && <UserProvisioning />}
        {activeTab === "roles" && <RoleAndSoDAssignment />}
        {activeTab === "offboarding" && <UserOffboarding />}
        {activeTab === "credentials" && <CredentialsAndTokens />}
        {activeTab === "partner" && <PartnerAccess />}
      </div>
    </div >
  );
};

export default UserManagement;
