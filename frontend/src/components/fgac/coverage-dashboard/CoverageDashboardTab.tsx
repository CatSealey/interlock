import { AlertTriangle, BarChart2, CheckCircle, Layout } from "lucide-react";
import { useRLSStats } from "@/hooks/useRLS";
import { useSecurityDashboard } from "@/hooks/useSecurityDashboard";
import { useProviderName } from "@/hooks/useProvider";

export default function CoverageDashboardTab() {
  const providerName = useProviderName();
  const { data: stats } = useRLSStats();
  const { data: dashboard } = useSecurityDashboard();

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 transition-all hover:scale-[1.02]">
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-1">
            Total Tables
          </p>
          <p className="text-3xl font-bold dark:text-white">
            {stats?.total_tables || 0}
          </p>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 transition-all hover:scale-[1.02]">
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-1">
            Protected Tables
          </p>
          <p className="text-3xl font-bold text-green-600">
            {stats?.protected_tables || 0}
          </p>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 transition-all hover:scale-[1.02]">
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-1">
            Security Coverage
          </p>
          <div className="flex items-end gap-2">
            <p className="text-3xl font-bold text-primary-600">
              {dashboard?.overall_score ?? stats?.coverage_percentage ?? 0}%
            </p>
          </div>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 transition-all hover:scale-[1.02]">
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-1">
            Masking Rules
          </p>
          <p className="text-3xl font-bold text-orange-600">
            {dashboard?.masking_rules_count ?? stats?.masking_rules_count ?? 0}
          </p>
        </div>
      </div>

      <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
            <BarChart2 size={24} className="text-primary-600" />
          </div>
          <h3 className="text-xl font-bold dark:text-white">
            Security Intelligence Overview
          </h3>
        </div>
        <div className="aspect-[21/9] bg-gray-50/50 dark:bg-gray-900/50 rounded-2xl flex flex-col items-center justify-center text-gray-400 border-2 border-dashed border-gray-100 dark:border-gray-800">
          <div className="animate-pulse flex flex-col items-center">
            <Layout size={48} className="mb-4 opacity-20" />
            <p className="font-semibold text-gray-500 dark:text-gray-400">
              Data Visualization Layer Initializing...
            </p>
            <p className="text-xs mt-2 px-6 text-center text-gray-400">
              {`Fetching ${providerName} security metadata and computing policy`}
              overlap matrices.
            </p>
          </div>
        </div>
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="space-y-4">
            <h4 className="text-sm font-bold uppercase tracking-wider text-gray-400">
              Unprotected Sensitive Data
            </h4>
            <div className="space-y-2">
              {stats?.unprotected_tables.slice(0, 3).map((table, i) => (
                <div
                  key={i}
                  className="flex items-center gap-3 p-3 bg-red-50/50 dark:bg-red-900/10 border border-red-100 dark:border-red-900/20 rounded-lg group hover:bg-red-50 transition-colors"
                >
                  <AlertTriangle size={16} className="text-red-500" />
                  <span className="text-sm font-medium text-red-700 dark:text-red-400">
                    {table}
                  </span>
                  <span className="ml-auto text-[10px] text-red-400 uppercase font-bold opacity-0 group-hover:opacity-100 transition-opacity">
                    Critical
                  </span>
                </div>
              ))}
              {(!stats?.unprotected_tables ||
                stats.unprotected_tables.length === 0) && (
                <div className="flex items-center gap-3 p-4 bg-green-50/50 dark:bg-green-900/10 border border-green-100 dark:border-green-900/20 rounded-lg">
                  <CheckCircle size={16} className="text-green-500" />
                  <span className="text-sm font-medium text-green-700 dark:text-green-400">
                    All sensitive tables are covered by policies.
                  </span>
                </div>
              )}
            </div>
          </div>
          <div className="space-y-4">
            <h4 className="text-sm font-bold uppercase tracking-wider text-gray-400">
              Policy Health Signals
            </h4>
            <div className="p-4 bg-gray-50 dark:bg-gray-900/50 border border-gray-100 dark:border-gray-800 rounded-xl space-y-4">
              <div className="space-y-2">
                <div className="flex justify-between text-xs font-semibold">
                  <span className="text-gray-500">
                    RLS Effectiveness
                  </span>
                  <span className="text-primary-600">88%</span>
                </div>
                <div className="w-full bg-gray-200 dark:bg-gray-700 h-1.5 rounded-full overflow-hidden">
                  <div className="bg-primary-600 h-full w-[88%] rounded-full shadow-[0_0_8px_rgba(79,70,229,0.4)]"></div>
                </div>
              </div>
              <div className="space-y-2">
                <div className="flex justify-between text-xs font-semibold">
                  <span className="text-gray-500">CLS Granularity</span>
                  <span className="text-orange-600">64%</span>
                </div>
                <div className="w-full bg-gray-200 dark:bg-gray-700 h-1.5 rounded-full overflow-hidden">
                  <div className="bg-orange-500 h-full w-[64%] rounded-full shadow-[0_0_8px_rgba(249,115,22,0.4)]"></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
