import React, { useState, useEffect, useMemo } from 'react';
import {
  Scale,
  Search,
  Unlock,
  ClipboardCheck,
  Plus,
  Trash2,
  CheckCircle,
  AlertTriangle,
  Info,
  ArrowRight,
} from 'lucide-react';
import { useSettings } from '../hooks/useSettings';
import { SoDConstraint } from '@/types/sod';
import {
  useSoDConstraints,
  useSoDViolations,
  useCreateSoDConstraint,
  useDeleteSoDConstraint
} from '../hooks/useSoD';
import { PageHeader } from '@/components/ui/PageHeader';
import { Button } from '@/components/ui/Button';
import { StandardCard } from '@/components/ui/StandardCard';
import { Select } from '@/components/ui/Select';
import { ViolationScannerTab } from '@/components/sod/ViolationScannerTab';
import { severityColor } from '@/components/sod/severity';
import { ExceptionRequestPanel } from '@/components/sod/ExceptionRequestPanel';
import { ExceptionAuditTab } from '@/components/sod/ExceptionAuditTab';
import { SoDExceptionWorkbench } from '@/components/users/roles/SoDExceptionWorkbench';

const SoD: React.FC = () => {
  const { data: settings } = useSettings();
  type SoDTab = 'matrix' | 'scanner' | 'exceptions' | 'audit';
  const [activeTab, setActiveTab] = useState<SoDTab>('matrix');

  const {
    data: constraints = [],
    isLoading: constraintsLoading,
    error: constraintsError,
    refetch: refetchConstraints
  } = useSoDConstraints();

  const {
    data: violations = [],
    isLoading: violationsLoading,
    error: violationsError,
    refetch: refetchViolations
  } = useSoDViolations();

  const createConstraintMutation = useCreateSoDConstraint();
  const deleteConstraintMutation = useDeleteSoDConstraint();

  const loading = constraintsLoading || violationsLoading;
  const error = (constraintsError || violationsError) ? "Failed to synchronize conflict matrix" : null;

  // Form states
  const [newConstraint, setNewConstraint] = useState<Partial<SoDConstraint>>({
    constraint_type: 'ROLE_CONFLICT',
    severity: 'HIGH'
  });

  const fetchData = () => {
    refetchConstraints();
    refetchViolations();
  };

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'matrix', label: 'Conflict Matrix', icon: <Scale size={18} className="text-primary-600" />, settingsKey: 'Conflict Matrix' },
      { id: 'scanner', label: 'Violation Scanner', icon: <Search size={18} className="text-primary-600" />, settingsKey: 'Violation Scanner' },
      { id: 'exceptions', label: 'Break-Glass Exceptions', icon: <Unlock size={18} className="text-primary-600" />, settingsKey: 'Break-Glass Exceptions' },
      { id: 'audit', label: 'Exception Audit', icon: <ClipboardCheck size={18} className="text-primary-600" />, settingsKey: 'Exception Audit' },
    ];

    if (!settings) return allTabs;

    const pageSettings = settings['3_SoD_Workspace'];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter(tab => {
      return pageSettings.tabs?.[tab.settingsKey] !== false;
    });
  }, [settings]);

  // Ensure active tab is valid
  useEffect(() => {
    if (tabs.length > 0 && !tabs.find(t => t.id === activeTab)) {
      setActiveTab(tabs[0].id as SoDTab);
    }
  }, [tabs, activeTab]);

  const handleCreateConstraint = async () => {
    if (!newConstraint.constraint_name || !newConstraint.role_or_function_a || !newConstraint.role_or_function_b) {
      alert("Please fill in all required fields");
      return;
    }

    try {
      await createConstraintMutation.mutateAsync(newConstraint);
      setNewConstraint({ constraint_type: 'ROLE_CONFLICT', severity: 'HIGH' });
    } catch (err) {
      console.error(err);
    }
  };

  const handleDeleteConstraint = async (name: string) => {
    try {
      await deleteConstraintMutation.mutateAsync(name);
    } catch (err) {
      console.error(err);
    }
  };

  const getSeverityColor = severityColor;

  return (
    <div>
      <PageHeader
        title="SoD Workspace"
        description="Segregation of Duties - Conflict Detection & Exception Management"
        icon={<Scale size={32} />}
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

      {/* Navigation Tabs */}
      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as SoDTab)}
            className={`flex items-center gap-2 px-6 py-4 text-sm whitespace-nowrap border-b-2 transition-all duration-200 ${activeTab === tab.id
              ? 'border-primary-600 text-primary-600'
              : 'border-transparent text-gray-400 hover:text-gray-600 hover:border-gray-300'
            }`}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex flex-col items-center justify-center py-24 bg-white dark:bg-gray-800 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mb-4"></div>
          <p className="text-gray-500 dark:text-gray-400 font-medium">Analyzing privilege graph...</p>
        </div>
      ) : error ? (
        <div className="p-4 bg-red-50 dark:bg-red-900/20 border border-red-100 dark:border-red-900/30 rounded-xl flex items-center gap-3 text-red-700 dark:text-red-400 shadow-sm animate-in fade-in duration-300">
          <AlertTriangle size={20} />
          <p className="font-medium">{error}</p>
        </div>
      ) : (
        <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-500">
          {activeTab === 'matrix' && (
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
              <div className="xl:col-span-1 space-y-6">
                <StandardCard title="Define Role Conflict" icon={<Plus size={20} />}>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Constraint Name</label>
                      <input
                        type="text"
                        value={newConstraint.constraint_name || ''}
                        onChange={e => setNewConstraint({ ...newConstraint, constraint_name: e.target.value })}
                        placeholder="e.g., HR_PAYROLL_ISOLATION"
                        className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Role/Func A</label>
                        <input
                          type="text"
                          value={newConstraint.role_or_function_a || ''}
                          onChange={e => setNewConstraint({ ...newConstraint, role_or_function_a: e.target.value })}
                          placeholder="HR_ADMIN"
                          className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                        />
                      </div>
                      <div>
                        <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Role/Func B</label>
                        <input
                          type="text"
                          value={newConstraint.role_or_function_b || ''}
                          onChange={e => setNewConstraint({ ...newConstraint, role_or_function_b: e.target.value })}
                          placeholder="PAYROLL_MGR"
                          className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                        />
                      </div>
                    </div>
                    <div>
                      <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Severity Level</label>
                      <Select
                        value={newConstraint.severity}
                        onChange={e => setNewConstraint({ ...newConstraint, severity: e.target.value })}
                        options={[
                          { label: 'Critical Impact', value: 'CRITICAL' },
                          { label: 'High Risk', value: 'HIGH' },
                          { label: 'Medium Risk', value: 'MEDIUM' },
                          { label: 'Compliance Warning', value: 'LOW' },
                        ]}
                      />
                    </div>
                    <Button
                      onClick={handleCreateConstraint}
                      variant="primary"
                      className="w-full mt-2"
                      icon={<CheckCircle size={20} />}
                    >
                      Add to Database
                    </Button>
                  </div>
                </StandardCard>
              </div>

              <div className="xl:col-span-2 space-y-6">
                <StandardCard
                  title="Active SoD Constraints"
                  icon={<Scale size={20} />}
                  extra={
                    <span className="text-xs font-bold text-gray-400 uppercase bg-gray-100 dark:bg-gray-900 px-3 py-1 rounded-full border border-gray-200 dark:border-gray-700">
                      {constraints.length} Constraints Active
                    </span>
                  }
                >
                  {constraints.length === 0 ? (
                    <div className="flex flex-col items-center justify-center py-20 text-gray-400 bg-gray-50/50 dark:bg-gray-900/30 rounded-2xl border-2 border-dashed border-gray-100 dark:border-gray-800">
                      <Scale size={64} className="mb-4 opacity-10" />
                      <p className="font-bold">Conflict Matrix is Empty</p>
                      <p className="text-sm mt-1">Start by defining conflicting permissions.</p>
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {constraints.map((constraint, idx) => (
                        <div key={idx} className="group p-5 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-2xl hover:border-primary-500/50 transition-all shadow-sm hover:shadow-md">
                          <div className="flex justify-between items-start mb-4">
                            <h4 className="font-bold dark:text-white truncate pr-2">{constraint.constraint_name}</h4>
                            <button
                              onClick={() => handleDeleteConstraint(constraint.constraint_name)}
                              className="p-1.5 text-gray-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg transition-colors"
                            >
                              <Trash2 size={16} className="text-primary-600" />
                            </button>
                          </div>
                          <div className="flex items-center gap-3 mb-4">
                            <div className="flex-1 px-3 py-2 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 text-sm font-mono text-primary-600 dark:text-primary-400 text-center truncate">
                              {constraint.role_or_function_a}
                            </div>
                            <ArrowRight size={16} className="text-gray-300" />
                            <div className="flex-1 px-3 py-2 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 text-sm font-mono text-primary-600 dark:text-primary-400 text-center truncate">
                              {constraint.role_or_function_b}
                            </div>
                          </div>
                          <div className="flex items-center justify-between mt-2">
                            <span className={`px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider ${getSeverityColor(constraint.severity)}`}>
                              {constraint.severity}
                            </span>
                            <span className="text-[10px] items-center gap-1.5 text-gray-400 flex font-bold uppercase">
                              <Info size={12} />
                              System Restricted
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </StandardCard>
              </div>
            </div>
          )}

          {activeTab === 'scanner' && <ViolationScannerTab violations={violations} />}

          {activeTab === 'audit' && <ExceptionAuditTab />}

          {activeTab === 'exceptions' && (
            <div className="space-y-8">
              <ExceptionRequestPanel constraints={constraints} />
              <SoDExceptionWorkbench />
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default SoD;
