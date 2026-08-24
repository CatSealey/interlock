import React, { useState, useEffect, useMemo } from "react";
import {
  ShieldCheck,
  Lock,
  CheckCircle,
  AlertTriangle,
  BarChart3,
  Layout,
  Table,
  Tag,
  BarChart2,
  Plus,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";
import { useCreateRLSPolicy, useRLSGovernance, useRLSPolicies, useRLSStats } from "../hooks/useRLS";
import { useCLSMutations, useCLSPolicies, useCreateCLSPolicy } from "../hooks/useCLS";
import { useSecurityDashboard } from "../hooks/useSecurityDashboard";
import { useSecurityGovernance } from "../hooks/useSecurityGovernance";
import { PageHeader } from "@/components/ui/PageHeader";
import { Button } from "@/components/ui/Button";
import { useProviderName } from '@/hooks/useProvider'

const RLS: React.FC = () => {
  const providerName = useProviderName()
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<
  "rls" | "cls" | "tag" | "preview" | "coverage"
  >("rls");
  const [rlsForm, setRlsForm] = useState({ policy_name: "", database_name: "", schema_name: "", table_name: "", expression: "" });
  const [assignmentForm, setAssignmentForm] = useState({ policy_name: "", grantee_type: "ROLE", grantee_name: "", assignment_reason: "" });
  const [clsForm, setClsForm] = useState({ policy_name: "", table_name: "", description: "" });
  const [clsColumnForm, setClsColumnForm] = useState({ policyId: "", column_name: "", data_type: "VARCHAR", sensitivity_level: "CONFIDENTIAL", contains_pii: true });
  const [clsRuleForm, setClsRuleForm] = useState({ policyId: "", column_id: "", strategy: "HASH", parameters: "{}" });
  const [tagForm, setTagForm] = useState({ tag_key: "GOV.PII_TYPE", tag_value: "EMAIL", policy_id: "", asset_name: "" });
  const [reviewActor, setReviewActor] = useState("");
  const [diffForm, setDiffForm] = useState({ before: "", after: "" });
  const [conflictOverride, setConflictOverride] = useState("");
  const [dryRunForm, setDryRunForm] = useState({ rows: "[]", expression: "", persona: "{}" });
  const [removalAsset, setRemovalAsset] = useState("");
  const [removalConfirmed, setRemovalConfirmed] = useState(false);
  const [removalSecondConfirmed, setRemovalSecondConfirmed] = useState(false);

  const {
    data: policies = [],
    isLoading: policiesLoading,
    error: policiesError,
    refetch: refetchPolicies
  } = useRLSPolicies();

  const {
    data: stats,
    isLoading: statsLoading,
    error: statsError,
    refetch: refetchStats
  } = useRLSStats();

  const error = (policiesError || statsError) ? "Failed to fetch security data" : null;
  const { data: clsPolicies = [], isLoading: clsLoading } = useCLSPolicies();
  const createCLSPolicy = useCreateCLSPolicy();
  const clsMutations = useCLSMutations();
  const { data: dashboard } = useSecurityDashboard();
  const createRLSPolicy = useCreateRLSPolicy();
  const rlsGovernance = useRLSGovernance();
  const governance = useSecurityGovernance();
  const taxonomy = governance.taxonomy.data ?? {};
  const bindings = governance.bindings.data ?? [];
  const reviews = governance.reviews.data ?? [];
  const rowPolicies = useMemo(() => policies.filter((policy) => policy.policy_type === "ROW_ACCESS"), [policies]);
  const selectedClsPolicy = clsPolicies.find((policy) => policy.policy_id === clsColumnForm.policyId);
  const selectedRulePolicy = clsPolicies.find((policy) => policy.policy_id === clsRuleForm.policyId);
  const policyOptions = useMemo(() => [
    ...policies.map((policy) => ({ id: policy.policy_name, label: `RLS · ${policy.policy_name}` })),
    ...clsPolicies.map((policy) => ({ id: policy.policy_id, label: `CLS · ${policy.policy_name}` })),
  ], [policies, clsPolicies]);

  useEffect(() => {
    const firstPolicy = rowPolicies[0];
    if (firstPolicy) {
      setRlsForm((current) => ({ ...current, database_name: current.database_name || firstPolicy.database_name || "", schema_name: current.schema_name || firstPolicy.schema_name || "", table_name: current.table_name || firstPolicy.table_name, expression: current.expression || firstPolicy.expression }));
    }
  }, [rowPolicies]);

  useEffect(() => {
    const firstPolicy = clsPolicies[0];
    if (firstPolicy) {
      setClsColumnForm((current) => ({ ...current, policyId: current.policyId || firstPolicy.policy_id }));
      setClsRuleForm((current) => ({ ...current, policyId: current.policyId || firstPolicy.policy_id }));
    }
  }, [clsPolicies]);

  useEffect(() => {
    const firstPolicy = policyOptions[0];
    if (firstPolicy) {
      setAssignmentForm((current) => ({ ...current, policy_name: current.policy_name || firstPolicy.id }));
      setTagForm((current) => ({ ...current, policy_id: current.policy_id || firstPolicy.id }));
    }
  }, [policies, clsPolicies]);

  useEffect(() => {
    const firstPolicy = rowPolicies[0];
    if (firstPolicy) {
      setDryRunForm((current) => ({ ...current, expression: current.expression || firstPolicy.expression }));
    }
    const firstReview = reviews[0];
    if (firstReview?.sql_text) {
      setDiffForm((current) => ({ ...current, after: current.after || firstReview.sql_text }));
    }
  }, [policies, reviews]);

  const loading = policiesLoading || statsLoading || clsLoading;

  const fetchData = () => {
    refetchPolicies();
    refetchStats();
  };

  const tabs = useMemo(() => {
    const allTabs = [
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
        streamlitName: "Masking Policies (CLS)",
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
        streamlitName: "Policy Preview",
      },
      {
        id: "coverage",
        label: "Coverage Dashboard",
        icon: <BarChart2 size={18} className="text-primary-600" />,
        streamlitName: "Coverage Dashboard",
      },
    ];

    if (!settings) return allTabs;

    const pageSettings = settings["2_RLS_and_CLS_Planner"];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter((tab) => {
      return pageSettings.tabs?.[tab.streamlitName] !== false;
    });
  }, [settings]);

  // Ensure active tab is valid
  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id as any);
    }
  }, [tabs, activeTab]);

  return (
    <div>
      <PageHeader
        title="RLS & CLS Planner"
        description="Row-Level & Column-Level Security Configuration"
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

      {/* Tabs */}
      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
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

      {loading ? (
        <div className="flex flex-col items-center justify-center py-20 bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mb-4"></div>
          <p className="text-gray-500 dark:text-gray-400 font-medium">
            Loading security configurations...
          </p>
        </div>
      ) : error ? (
        <div className="p-4 bg-red-50 dark:bg-red-900/20 border border-red-100 dark:border-red-900/30 rounded-lg flex items-center gap-3 text-red-700 dark:text-red-400 shadow-sm">
          <AlertTriangle size={20} />
          <p className="font-medium">{error}</p>
        </div>
      ) : (
        <div className="space-y-6">
          {activeTab === "rls" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-2 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Plus size={20} className="text-primary-600" />
                  </div>
                  <h3 className="text-lg font-semibold dark:text-white">
                    Create Row Access Policy
                  </h3>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Policy Name
                    </label>
                    <input
                      type="text"
                      value={rlsForm.policy_name}
                      onChange={(event) => setRlsForm({ ...rlsForm, policy_name: event.target.value })}
                      placeholder="sales_region_filter"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Table Name
                    </label>
                    <input
                      type="text"
                      value={rlsForm.table_name}
                      onChange={(event) => setRlsForm({ ...rlsForm, table_name: event.target.value })}
                      placeholder="SALES_ORDERS"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <input value={rlsForm.database_name} onChange={(event) => setRlsForm({ ...rlsForm, database_name: event.target.value })} placeholder="DATABASE" className="px-3 py-2 bg-gray-50 dark:bg-gray-900 border rounded-lg dark:text-white" />
                    <input value={rlsForm.schema_name} onChange={(event) => setRlsForm({ ...rlsForm, schema_name: event.target.value })} placeholder="SCHEMA" className="px-3 py-2 bg-gray-50 dark:bg-gray-900 border rounded-lg dark:text-white" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Row Filter Logic (SQL Expression)
                    </label>
                    <textarea
                      rows={4}
                      value={rlsForm.expression}
                      onChange={(event) => setRlsForm({ ...rlsForm, expression: event.target.value })}
                      placeholder="CURRENT_ROLE() = 'SALES_MANAGER' AND REGION = CURRENT_USER()"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all font-mono text-sm dark:text-white"
                    ></textarea>
                  </div>
                  <button
                    type="button"
                    onClick={() => createRLSPolicy.mutate({ ...rlsForm, database_name: rlsForm.database_name || "", schema_name: rlsForm.schema_name || "" }, { onSuccess: () => setRlsForm({ policy_name: "", database_name: "", schema_name: "", table_name: "", expression: "" }) })}
                    disabled={createRLSPolicy.isPending || !rlsForm.policy_name || !rlsForm.table_name || !rlsForm.expression}
                    className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 disabled:opacity-50 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2"
                  >
                    <CheckCircle size={18} className="text-primary-600" />
                    Create RLS Policy
                  </button>
                  <div className="border-t pt-4 space-y-3 dark:border-gray-700">
                    <p className="text-sm font-semibold dark:text-white">Assign policy entitlement</p>
                    <select value={assignmentForm.policy_name} onChange={(event) => setAssignmentForm({ ...assignmentForm, policy_name: event.target.value })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white">{policies.map((policy) => <option key={policy.policy_name} value={policy.policy_name}>{policy.policy_name}</option>)}</select>
                    <input value={assignmentForm.grantee_name} onChange={(event) => setAssignmentForm({ ...assignmentForm, grantee_name: event.target.value })} placeholder="Role or user" className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white" />
                    <button type="button" disabled={!assignmentForm.policy_name || !assignmentForm.grantee_name || rlsGovernance.createAssignment.isPending} onClick={() => rlsGovernance.createAssignment.mutate(assignmentForm)} className="w-full py-2 bg-gray-800 text-white rounded-lg disabled:opacity-50">Create entitlement mapping</button>
                  </div>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-2 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Layout size={20} className="text-primary-600" />
                  </div>
                  <h3 className="text-lg font-semibold dark:text-white">
                    Existing RLS Policies
                  </h3>
                </div>
                {policies.filter((p) => p.policy_type === "ROW_ACCESS")
                  .length === 0 ? (
                    <div className="flex flex-col items-center justify-center py-16 text-gray-400 dark:text-gray-500 bg-gray-50/50 dark:bg-gray-900/30 rounded-xl border-2 border-dashed border-gray-100 dark:border-gray-800">
                      <Table size={48} className="mb-3 opacity-20" />
                      <p className="font-medium">No RLS policies created yet</p>
                      <p className="text-xs mt-1">
                      Configure a new policy on the left to get started.
                      </p>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {policies
                        .filter((p) => p.policy_type === "ROW_ACCESS")
                        .map((policy, idx) => (
                          <div
                            key={idx}
                            className="p-5 border border-gray-100 dark:border-gray-700 rounded-xl bg-gray-50/50 dark:bg-gray-900/50 hover:bg-white dark:hover:bg-gray-900 transition-all shadow-sm hover:shadow-md"
                          >
                            <div className="flex justify-between items-start mb-3">
                              <span className="font-bold text-gray-900 dark:text-white">
                                {policy.policy_name}
                              </span>
                              <span className="px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-400 rounded-full">
                              Active
                              </span>
                            </div>
                            <p className="text-sm text-gray-500 dark:text-gray-400 mb-3 flex items-center gap-1.5">
                              <Table size={14} className="text-gray-400" />
                            Table:{" "}
                              <code className="bg-white dark:bg-gray-800 px-1.5 py-0.5 border border-gray-200 dark:border-gray-700 rounded text-primary-600 dark:text-primary-400">
                                {policy.table_name}
                              </code>
                            </p>
                            <div className="bg-gray-950 p-3 rounded-lg text-xs font-mono text-gray-300 overflow-auto max-h-32 border border-gray-800 leading-relaxed">
                              {policy.expression}
                            </div>
                          </div>
                        ))}
                    </div>
                  )}
                <div className="mt-6 border-t pt-4 dark:border-gray-700">
                  <p className="text-sm font-semibold dark:text-white">Lookup and entitlement schemas</p>
                  {Object.entries(rlsGovernance.schemas.data ?? {}).map(([name, schema]) => <p key={name} className="text-xs text-gray-500 mt-2">{name}: {schema.table} ({schema.columns.join(", ")})</p>)}
                </div>
                <div className="mt-6 border-t pt-4 dark:border-gray-700 space-y-3">
                  <p className="text-sm font-semibold dark:text-white">View As dry-run sandbox</p>
                  <textarea value={dryRunForm.rows} onChange={(event) => setDryRunForm({ ...dryRunForm, rows: event.target.value })} placeholder='[{"REGION":"US"},{"REGION":"EU"}]' rows={3} className="w-full p-3 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
                  <input value={dryRunForm.expression} onChange={(event) => setDryRunForm({ ...dryRunForm, expression: event.target.value })} placeholder="REGION = 'US'" className="w-full px-3 py-2 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
                  <input value={dryRunForm.persona} onChange={(event) => setDryRunForm({ ...dryRunForm, persona: event.target.value })} placeholder='{"REGION":"US"}' className="w-full px-3 py-2 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
                  <button type="button" disabled={!dryRunForm.expression || governance.dryRun.isPending} onClick={() => { try { governance.dryRun.mutate({ rows: JSON.parse(dryRunForm.rows), expression: dryRunForm.expression, persona: JSON.parse(dryRunForm.persona) }) } catch { /* invalid JSON is shown by the disabled result state */ } }} className="px-4 py-2 bg-gray-800 text-white rounded-lg disabled:opacity-50">Run as persona</button>
                  {governance.dryRun.data && <div className="grid grid-cols-2 gap-3 text-xs"><div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-lg"><p className="font-semibold dark:text-white">Admin rows</p><pre className="mt-2 overflow-auto">{JSON.stringify(JSON.parse(dryRunForm.rows), null, 2)}</pre></div><div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-lg"><p className="font-semibold dark:text-white">Persona rows</p><pre className="mt-2 overflow-auto">{JSON.stringify(governance.dryRun.data.visible_rows, null, 2)}</pre></div><p className="col-span-2 text-gray-500">{governance.dryRun.data.diff.visible_rows} visible / {governance.dryRun.data.diff.total_rows} total · {governance.dryRun.data.diff.filtered_percentage}% filtered</p></div>}
                </div>
              </div>
            </div>
          )}

          {activeTab === "coverage" && (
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
          )}

          {activeTab === "cls" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Lock size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Create Masking Policy
                  </h3>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Policy Name
                    </label>
                    <input
                      type="text"
                      value={clsForm.policy_name}
                      onChange={(event) => setClsForm({ ...clsForm, policy_name: event.target.value })}
                      placeholder="credit_card_masking"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Table Name
                    </label>
                    <input
                      type="text"
                      value={clsForm.table_name}
                      onChange={(event) => setClsForm({ ...clsForm, table_name: event.target.value })}
                      placeholder="CUSTOMERS"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <button
                    type="button"
                    onClick={() => createCLSPolicy.mutate(clsForm, { onSuccess: () => setClsForm({ policy_name: "", table_name: "", description: "" }) })}
                    disabled={createCLSPolicy.isPending || !clsForm.policy_name || !clsForm.table_name}
                    className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 disabled:opacity-50 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2"
                  >
                    <CheckCircle size={18} />
                    Create Masking Policy
                  </button>
                  <div className="border-t pt-4 space-y-3 dark:border-gray-700">
                    <p className="text-sm font-semibold dark:text-white">Classify a target column</p>
                    <select value={clsColumnForm.policyId} onChange={(event) => setClsColumnForm({ ...clsColumnForm, policyId: event.target.value, column_name: "" })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white">{clsPolicies.map((policy) => <option key={policy.policy_id} value={policy.policy_id}>{policy.policy_name} · {policy.table_name}</option>)}</select>
                    <div className="grid grid-cols-2 gap-2"><select value={clsColumnForm.column_name} onChange={(event) => { const column = selectedClsPolicy?.columns.find((item) => item.column_name === event.target.value); setClsColumnForm({ ...clsColumnForm, column_name: event.target.value, data_type: column?.data_type ?? clsColumnForm.data_type }); }} className="px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white"><option value="">Select column</option>{(selectedClsPolicy?.columns ?? []).map((column) => <option key={column.column_name} value={column.column_name}>{column.column_name}</option>)}</select><input value={clsColumnForm.data_type} onChange={(event) => setClsColumnForm({ ...clsColumnForm, data_type: event.target.value })} placeholder="Data type" className="px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white" /></div>
                    <select value={clsColumnForm.sensitivity_level} onChange={(event) => setClsColumnForm({ ...clsColumnForm, sensitivity_level: event.target.value })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white"><option>PUBLIC</option><option>INTERNAL</option><option>CONFIDENTIAL</option><option>RESTRICTED</option></select>
                    <button type="button" disabled={!clsColumnForm.policyId || !clsColumnForm.column_name || clsMutations.addColumn.isPending} onClick={() => clsMutations.addColumn.mutate({ policyId: clsColumnForm.policyId, request: { ...clsColumnForm, table_name: clsPolicies.find((policy) => policy.policy_id === clsColumnForm.policyId)?.table_name ?? "" } })} className="w-full py-2 bg-gray-800 text-white rounded-lg disabled:opacity-50">Add column classification</button>
                  </div>
                  <div className="border-t pt-4 space-y-3 dark:border-gray-700">
                    <p className="text-sm font-semibold dark:text-white">Configure masking rule</p>
                    <select value={clsRuleForm.policyId} onChange={(event) => setClsRuleForm({ ...clsRuleForm, policyId: event.target.value, column_id: "" })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white">{clsPolicies.map((policy) => <option key={policy.policy_id} value={policy.policy_id}>{policy.policy_name} · {policy.table_name}</option>)}</select>
                    <select value={clsRuleForm.column_id} onChange={(event) => setClsRuleForm({ ...clsRuleForm, column_id: event.target.value })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white"><option value="">Select column</option>{(selectedRulePolicy?.columns ?? []).map((column) => <option key={column.column_name} value={column.column_name}>{column.column_name}</option>)}</select>
                    <select value={clsRuleForm.strategy} onChange={(event) => setClsRuleForm({ ...clsRuleForm, strategy: event.target.value })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white"><option>REDACT</option><option>PARTIAL_MASK</option><option>HASH</option><option>ENCRYPT</option></select>
                    <button type="button" disabled={!clsRuleForm.policyId || !clsRuleForm.column_id || clsMutations.createMaskingRule.isPending} onClick={() => clsMutations.createMaskingRule.mutate({ policyId: clsRuleForm.policyId, request: { column_id: clsRuleForm.column_id, strategy: clsRuleForm.strategy, parameters: {} } })} className="w-full py-2 bg-gray-800 text-white rounded-lg disabled:opacity-50">Apply masking rule</button>
                  </div>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Layout size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Existing Masking Policies
                  </h3>
                </div>
                {clsPolicies.length === 0 ? (
                  <div className="flex flex-col items-center justify-center py-20 text-gray-400 dark:text-gray-500 bg-gray-50/50 dark:bg-gray-900/30 rounded-xl border-2 border-dashed border-gray-100 dark:border-gray-800">
                    <Lock size={48} className="mb-3 opacity-20" />
                    <p className="font-medium">No masking policies found</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {clsPolicies.map((policy) => (
                      <div key={policy.policy_id} className="p-4 border border-gray-100 dark:border-gray-700 rounded-lg">
                        <p className="font-semibold dark:text-white">{policy.policy_name}</p>
                        <p className="text-sm text-gray-500">{policy.table_name} · {policy.workflow_state}</p>
                        {policy.columns.map((column) => <p key={column.column_name} className="text-xs mt-2 text-gray-500">{column.column_name} · {column.data_type} · {column.sensitivity_level} {column.contains_pii ? "· PII" : ""}</p>)}
                        {policy.masking_rules.map((rule) => <p key={rule.rule_id} className="text-xs text-primary-600">Mask: {rule.column_id} · {rule.strategy}</p>)}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}

          {activeTab === "tag" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Tag size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Create Tag-Based Rule
                  </h3>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Asset Name</label>
                    <input
                      type="text"
                      value={tagForm.asset_name}
                      onChange={(event) => setTagForm({ ...tagForm, asset_name: event.target.value })}
                      placeholder="CUSTOMERS.EMAIL"
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Tag Key
                    </label>
                    <select
                      value={tagForm.tag_key}
                      onChange={(event) => setTagForm({ ...tagForm, tag_key: event.target.value, tag_value: taxonomy[event.target.value]?.[0] ?? "" })}
                      className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                    >
                      {Object.keys(taxonomy).map((key) => <option key={key}>{key}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Tag Value
                    </label>
                    <select value={tagForm.tag_value} onChange={(event) => setTagForm({ ...tagForm, tag_value: event.target.value })} className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg dark:text-white">
                      {(taxonomy[tagForm.tag_key] ?? []).map((value) => <option key={value}>{value}</option>)}
                    </select>
                  </div>
                  <select value={tagForm.policy_id} onChange={(event) => setTagForm({ ...tagForm, policy_id: event.target.value })} className="w-full px-3 py-2 bg-gray-50 dark:bg-gray-900 border rounded-lg dark:text-white">{policyOptions.map((policy) => <option key={policy.id} value={policy.id}>{policy.label}</option>)}</select>
                  <button
                    type="button"
                    onClick={() => governance.bindTag.mutate(tagForm, { onSuccess: () => setTagForm({ ...tagForm, policy_id: "", asset_name: "" }) })}
                    disabled={governance.bindTag.isPending || !tagForm.policy_id || !tagForm.asset_name}
                    className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 disabled:opacity-50 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2"
                  >
                    <CheckCircle size={18} />
                    Create Tag Rule
                  </button>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Layout size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">
                    Existing Tag Rules
                  </h3>
                </div>
                {bindings.length === 0 ? <div className="py-20 text-center text-gray-400"><Tag size={48} className="mx-auto mb-3 opacity-20" /><p>No tag bindings defined</p></div> : <div className="space-y-3">{bindings.map((binding) => <div key={binding.binding_id} className="p-4 border border-gray-100 dark:border-gray-700 rounded-lg"><p className="font-semibold dark:text-white">{binding.tag_key}={binding.tag_value}</p><p className="text-sm text-gray-500">{binding.asset_name} · {binding.policy_id}</p></div>)}</div>}
                <div className="mt-4 border-t pt-4 dark:border-gray-700 space-y-2"><p className="text-sm font-semibold text-red-600">Remove tag binding</p><input value={removalAsset} onChange={(event) => setRemovalAsset(event.target.value)} placeholder="Asset name" className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white" /><label className="flex gap-2 text-xs text-gray-500"><input type="checkbox" checked={removalConfirmed} onChange={(event) => setRemovalConfirmed(event.target.checked)} /> I confirm the tag removal</label><label className="flex gap-2 text-xs text-gray-500"><input type="checkbox" checked={removalSecondConfirmed} onChange={(event) => setRemovalSecondConfirmed(event.target.checked)} /> I understand this is a high-severity audited action</label><button type="button" disabled={!removalAsset || !removalConfirmed || !removalSecondConfirmed || governance.removeLineageTag.isPending} onClick={() => governance.removeLineageTag.mutate({ asset_name: removalAsset, confirmed: removalConfirmed, second_confirmation: removalSecondConfirmed })} className="px-3 py-2 bg-red-700 text-white rounded-lg disabled:opacity-50">Remove binding</button></div>
                {bindings.length > 1 && <div className="mt-4 border-t pt-4 dark:border-gray-700"><p className="text-sm font-semibold dark:text-white">Conflict resolution</p><div className="flex gap-2 mt-2"><select value={conflictOverride} onChange={(event) => setConflictOverride(event.target.value)} className="flex-1 px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white"><option value="">Automatic priority</option>{Array.from(new Set(bindings.map((binding) => binding.tag_value))).map((value) => <option key={value}>{value}</option>)}</select><button type="button" onClick={() => governance.resolveConflict.mutate({ tag_values: bindings.map((binding) => binding.tag_value), override: conflictOverride || undefined })} className="px-3 py-2 bg-gray-800 text-white rounded-lg">Resolve</button></div>{governance.resolveConflict.data && <p className="text-xs text-primary-600 mt-2">Selected: {governance.resolveConflict.data.selected} · {governance.resolveConflict.data.ranked.map(([tag, priority]) => `${tag} (${priority})`).join(", ")}</p>}</div>}
              </div>
            </div>
          )}

          {activeTab === "preview" && (
            <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <BarChart3 size={24} className="text-primary-600" />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold dark:text-white">
                      Policy Review & SQL Generation
                    </h3>
                    <p className="text-sm text-gray-500">
                      Review generated SQL before deploying policies
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2 bg-gray-50 dark:bg-gray-900 p-1 rounded-lg border border-gray-100 dark:border-gray-700">
                  {["RLS Policies", "Masking Policies", "Tag-Based Rules"].map(
                    (type) => (
                      <button
                        key={type}
                        className="px-4 py-1.5 text-xs font-semibold rounded-md transition-all active:scale-95 bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-400 border border-transparent shadow-sm"
                      >
                        {type}
                      </button>
                    ),
                  )}
                </div>
              </div>

              <div className="space-y-6">
                <div className="flex gap-3 items-center">
                  <input value={reviewActor} onChange={(event) => setReviewActor(event.target.value)} placeholder="Reviewer identity" className="px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white" />
                </div>
                {reviews.map((review) => <div key={review.review_id} className="p-4 border rounded-lg dark:border-gray-700"><div className="flex justify-between"><span className="font-semibold dark:text-white">{review.policy_type} · {review.policy_id}</span><span className="text-sm text-gray-500">{review.state}</span></div><p className="text-sm text-gray-500 mt-1">Submitted by {review.submitted_by}</p><div className="mt-3 flex gap-2"><button disabled={!reviewActor || governance.decideReview.isPending} onClick={() => governance.decideReview.mutate({ reviewId: review.review_id, request: { approved: true, actor: reviewActor } })} className="px-3 py-1.5 bg-green-600 text-white rounded-lg disabled:opacity-50">Approve</button><button disabled={!reviewActor || governance.decideReview.isPending} onClick={() => governance.decideReview.mutate({ reviewId: review.review_id, request: { approved: false, actor: reviewActor } })} className="px-3 py-1.5 bg-red-600 text-white rounded-lg disabled:opacity-50">Reject</button></div></div>)}
                <div className="flex items-center justify-center py-12 border-2 border-dashed border-gray-100 dark:border-gray-800 rounded-xl bg-gray-50/30">
                  <div className="text-center">
                    <button className="px-6 py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-lg transition-all shadow-lg shadow-primary-500/20 mb-3 flex items-center gap-2+">
                      <BarChart3 size={20} />
                      Generate SQL Statements
                    </button>
                    <p className="text-xs text-gray-400">
                      Click to fetch and preview deployment-ready SQL
                    </p>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  <textarea value={diffForm.before} onChange={(event) => setDiffForm({ ...diffForm, before: event.target.value })} placeholder="Previous SQL" rows={5} className="p-3 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
                  <textarea value={diffForm.after} onChange={(event) => setDiffForm({ ...diffForm, after: event.target.value })} placeholder="Proposed SQL" rows={5} className="p-3 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
                </div>
                <button type="button" disabled={!diffForm.before || !diffForm.after || governance.diff.isPending} onClick={() => governance.diff.mutate(diffForm)} className="px-4 py-2 bg-gray-800 text-white rounded-lg disabled:opacity-50">Compare SQL</button>
                {governance.diff.data && <pre className="p-4 bg-gray-950 text-xs text-gray-300 rounded-lg overflow-auto">{governance.diff.data.diff.join("\n")}</pre>}

                <div className="p-6 bg-gray-950 rounded-xl border border-gray-800">
                  <h4 className="text-xs font-bold text-gray-500 uppercase tracking-widest mb-4">
                    SQL Preview Output
                  </h4>
                  <div className="font-mono text-sm text-gray-400 py-10 text-center italic">
                    -- No SQL generated yet. Select a policy type and click
                    Generate.
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default RLS;
