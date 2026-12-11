import React, { useState, useMemo, useEffect } from "react";
import {
  Activity,
  Shield,
  Clock,
  Zap,
  Globe,
  HardDrive,
  BarChart3,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";
import { PageHeader } from "@/components/ui/PageHeader";
import { ScanTab } from "@/components/health-checks/ScanTab";
import { HealthDashboardTab } from "@/components/health-checks/HealthDashboardTab";
import {
  useScanDormancy,
  useScanPrivilege,
  useScanFutureGrants,
  useScanNetwork,
  useScanResource,
} from "@/hooks/useHealthChecks";

const inputClass =
  "w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white";

const HealthChecks: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("dormancy");
  const [inactiveDays, setInactiveDays] = useState<number>(90);
  const [dormantDays, setDormantDays] = useState<number>(180);
  const [adminLimit, setAdminLimit] = useState<number>(5);
  const dormancy = useScanDormancy();
  const privilege = useScanPrivilege();
  const futureGrants = useScanFutureGrants();
  const network = useScanNetwork();
  const resource = useScanResource();

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "dormancy",
        label: "Dormancy Sweeper",
        icon: <Clock size={18} className="text-primary-600" />,
        settingsKey: "Dormancy Sweeper",
      },
      {
        id: "privilege",
        label: "Privilege Footprint",
        icon: <Shield size={18} className="text-primary-600" />,
        settingsKey: "Privilege Footprint",
      },
      {
        id: "future-grants",
        label: "Future Grants",
        icon: <Zap size={18} className="text-primary-600" />,
        settingsKey: "Future Grants",
      },
      {
        id: "network",
        label: "Network Perimeter",
        icon: <Globe size={18} className="text-primary-600" />,
        settingsKey: "Network Perimeter",
      },
      {
        id: "resource",
        label: "Resource Auditor",
        icon: <HardDrive size={18} className="text-primary-600" />,
        settingsKey: "Resource Auditor",
      },
      {
        id: "dashboard",
        label: "Health Dashboard",
        icon: <BarChart3 size={18} className="text-primary-600" />,
        settingsKey: "Health Dashboard",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["4_Health_Checks"];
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
        title="Health Checks"
        description="Automated scans for account hygiene, dormant roles, and security privilege footprint."
        icon={<Activity size={32} />}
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
        {activeTab === "dormancy" && (
          <ScanTab
            title="Inactive Identity & Dormancy Sweeper"
            icon={<Clock size={20} />}
            bullets={[
              "Identifies users inactive beyond the threshold",
              "Flags roles with zero query execution beyond the dormant threshold",
              "Highlights credentials for suspension review",
            ]}
            buttonLabel="Scan Inactive Identities"
            idleHint="Configure thresholds and click scan to see dormant entities."
            mutation={{
              mutate: () =>
                dormancy.mutate({
                  inactive_days_threshold: inactiveDays,
                  dormant_days_threshold: dormantDays,
                }),
              isPending: dormancy.isPending,
              error: dormancy.error,
              data: dormancy.data,
            }}
            controls={
              <div className="space-y-4">
                <div>
                  <label htmlFor="hc-inactive" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Inactivity Threshold (Days)
                  </label>
                  <input
                    id="hc-inactive"
                    type="number"
                    min={30}
                    max={365}
                    value={inactiveDays}
                    onChange={(e) => setInactiveDays(Number(e.target.value))}
                    className={inputClass}
                  />
                </div>
                <div>
                  <label htmlFor="hc-dormant" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Dormant Role Threshold (Days)
                  </label>
                  <input
                    id="hc-dormant"
                    type="number"
                    min={30}
                    max={730}
                    value={dormantDays}
                    onChange={(e) => setDormantDays(Number(e.target.value))}
                    className={inputClass}
                  />
                </div>
              </div>
            }
          />
        )}

        {activeTab === "privilege" && (
          <ScanTab
            title="High-Privilege Footprint Tracker"
            icon={<Shield size={20} />}
            bullets={[
              "Counts ACCOUNTADMIN role assignments",
              "Flags users with multiple high-privilege roles",
              "Recommends role consolidation",
            ]}
            buttonLabel="Scan Privilege Distribution"
            idleHint="Click scan to analyze privilege distribution."
            mutation={{
              mutate: () => privilege.mutate({ accountadmin_limit: adminLimit }),
              isPending: privilege.isPending,
              error: privilege.error,
              data: privilege.data,
            }}
            controls={
              <div>
                <label htmlFor="hc-admin-limit" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  ACCOUNTADMIN Limit
                </label>
                <input
                  id="hc-admin-limit"
                  type="number"
                  min={1}
                  max={100}
                  value={adminLimit}
                  onChange={(e) => setAdminLimit(Number(e.target.value))}
                  className={inputClass}
                />
              </div>
            }
          />
        )}

        {activeTab === "future-grants" && (
          <ScanTab
            title="Future Grants Alignment Verification"
            icon={<Zap size={20} />}
            bullets={[
              "Verifies FUTURE GRANTS are configured on all databases",
              "Checks that new objects follow naming conventions",
              "Flags databases without governance policies",
            ]}
            buttonLabel="Verify Future Grants"
            idleHint="Click verify to check future grants configuration."
            mutation={{
              mutate: () => futureGrants.mutate(),
              isPending: futureGrants.isPending,
              error: futureGrants.error,
              data: futureGrants.data,
            }}
          />
        )}

        {activeTab === "network" && (
          <ScanTab
            title="Network Perimeter & Data Share Monitor"
            icon={<Globe size={20} />}
            bullets={[
              "Detects public data shares",
              "Monitors IP whitelisting effectiveness",
              "Alerts on cross-account data sharing",
            ]}
            buttonLabel="Audit Network Exposure"
            idleHint="Click audit to check network exposure."
            mutation={{
              mutate: () => network.mutate(),
              isPending: network.isPending,
              error: network.error,
              data: network.data,
            }}
          />
        )}

        {activeTab === "resource" && (
          <ScanTab
            title="Compute Resource & Wastage Auditor"
            icon={<HardDrive size={20} />}
            bullets={[
              "Identifies over-provisioned warehouses",
              "Finds unused databases and schemas",
              "Recommends right-sizing",
            ]}
            buttonLabel="Audit Resources"
            idleHint="Click audit to check compute resources."
            mutation={{
              mutate: () => resource.mutate(),
              isPending: resource.isPending,
              error: resource.error,
              data: resource.data,
            }}
          />
        )}

        {activeTab === "dashboard" && <HealthDashboardTab />}
      </div>
    </div>
  );
};

export default HealthChecks;
