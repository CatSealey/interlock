import React, { useState, useEffect } from 'react';
import { useSettings, usePagesConfig, useSaveBatchSettings, useShowAllPages } from '@/hooks/useSettings';
import {
  Loader,
  Save,
  Eye,
  ChevronDown,
  ChevronRight,
  CheckSquare,
  Square,
  Settings as SettingsIcon,
  Lock,
  Shield,
  Scale,
  Activity,
  Users,
  Globe,
  PieChart,
  Link2,
  Database,
  Rocket,
  FileText,
  BookOpen,
  Book,
  User,
  TreeDeciduous,
  Bell,
  ClipboardList,
  CheckCircle,
  ShieldAlert,
  GraduationCap,
  Scroll,
  Trash2,
  BarChart2,
  Key,
  BarChart3,
  RefreshCcw,
  Unlock,
  Play,
  Zap,
  Download,
  Info,
  Tag,
  Share2,
  Mail,
  UserMinus,
  Briefcase,
  UserPlus,
  Wrench,
  Package,
  HeartPulse,
  Anchor,
  Table,
  UserCheck,
  Search,
  Building,
  PenTool,
  Clock
} from 'lucide-react';
import { toast } from 'react-hot-toast';

const stripEmoji = (str: string) => {
  // Exhaustive regex for all common emojis, special symbols, and variation selectors
  return str
    .replace(/[\u{1F000}-\u{1F9FF}\u{2600}-\u{26FF}\u{2700}-\u{27BF}\u{1F000}-\u{1F02F}\u{1F0A0}-\u{1F0FF}\u{2190}-\u{21FF}\u{2300}-\u{23FF}\u{2B50}\u{2B55}\u{2934}\u{2935}\u{2B05}\u{2B06}\u{2B07}\u{2B1B}\u{2B1C}\u{3297}\u{3299}\u{1F201}\u{FE00}-\u{FE0F}]/gu, '')
    .trim();
};

const PAGE_ICONS: Record<string, React.ReactNode> = {
  '1_RBAC_Orchestration': <Lock size={18} className="text-primary-600" />,
  '2_RLS_and_CLS_Planner': <Shield size={18} className="text-primary-600" />,
  '3_SoD_Workspace': <Scale size={18} className="text-primary-600" />,
  '4_Health_Checks': <Activity size={18} className="text-primary-600" />,
  '5_User_Management': <Users size={18} className="text-primary-600" />,
  '6_Auth_Network_Security': <Globe size={18} className="text-primary-600" />,
  '7_Monitoring': <PieChart size={18} className="text-primary-600" />,
  '8_Integrations': <Link2 size={18} className="text-primary-600" />,
  '9_Data_Governance': <Database size={18} className="text-primary-600" />,
  '10_Migration_Studio': <Rocket size={18} className="text-primary-600" />,
  '11_Governance_Templates': <FileText size={18} className="text-primary-600" />,
  '12_Knowledge_Base': <BookOpen size={18} className="text-primary-600" />,
};

const getTabIcon = (text: string) => {
  if (text.includes('👤')) return <User size={14} className="text-primary-600" />;
  if (text.includes('🌳')) return <TreeDeciduous size={14} className="text-primary-600" />;
  if (text.includes('🔔')) return <Bell size={14} className="text-primary-600" />;
  if (text.includes('🔐')) return <Lock size={14} className="text-primary-600" />;
  if (text.includes('📋')) return <ClipboardList size={14} className="text-primary-600" />;
  if (text.includes('🌐')) return <Globe size={14} className="text-primary-600" />;
  if (text.includes('✅')) return <CheckCircle size={14} className="text-primary-600" />;
  if (text.includes('🛡️')) return <Shield size={14} className="text-primary-600" />;
  if (text.includes('⚙️')) return <SettingsIcon size={14} className="text-primary-600" />;
  if (text.includes('📈')) return <BarChart2 size={14} className="text-primary-600" />;
  if (text.includes('🔑')) return <Key size={14} className="text-primary-600" />;
  if (text.includes('📊')) return <BarChart3 size={14} className="text-primary-600" />;
  if (text.includes('🗄️')) return <Database size={14} className="text-primary-600" />;
  if (text.includes('😴')) return <Clock size={14} className="text-primary-600" />;
  if (text.includes('🔄')) return <RefreshCcw size={14} className="text-primary-600" />;
  if (text.includes('🔓')) return <Unlock size={14} className="text-primary-600" />;
  if (text.includes('🚀')) return <Rocket size={14} className="text-primary-600" />;
  if (text.includes('🔮')) return <Zap size={14} className="text-primary-600" />;
  if (text.includes('📥')) return <Download size={14} className="text-primary-600" />;
  if (text.includes('ℹ️')) return <Info size={14} className="text-primary-600" />;
  if (text.includes('🏷️')) return <Tag size={14} className="text-primary-600" />;
  if (text.includes('📖')) return <Book size={14} className="text-primary-600" />;
  if (text.includes('🔀')) return <Share2 size={14} className="text-primary-600" />;
  if (text.includes('⚖️')) return <Scale size={14} className="text-primary-600" />;
  if (text.includes('📮')) return <Mail size={14} className="text-primary-600" />;
  if (text.includes('➖')) return <UserMinus size={14} className="text-primary-600" />;
  if (text.includes('👔')) return <Briefcase size={14} className="text-primary-600" />;
  if (text.includes('📝')) return <FileText size={14} className="text-primary-600" />;
  if (text.includes('➕')) return <UserPlus size={14} className="text-primary-600" />;
  if (text.includes('🔧')) return <Wrench size={14} className="text-primary-600" />;
  if (text.includes('📦')) return <Package size={14} className="text-primary-600" />;
  if (text.includes('🎓') || text.includes('🎓')) return <GraduationCap size={14} className="text-primary-600" />;
  if (text.includes('🏥') || text.includes('🏥')) return <HeartPulse size={14} className="text-primary-600" />;
  if (text.includes('🪝')) return <Anchor size={14} className="text-primary-600" />;
  if (text.includes('📜')) return <Scroll size={14} className="text-primary-600" />;
  if (text.includes('🎨')) return <Lock size={14} className="text-primary-600" />;
  if (text.includes('🧹')) return <Trash2 size={14} className="text-primary-600" />;
  if (text.includes('🔍')) return <Search size={14} className="text-primary-600" />;
  if (text.includes('🏢')) return <Building size={14} className="text-primary-600" />;
  if (text.includes('👥')) return <Users size={14} className="text-primary-600" />;
  if (text.includes('🎨')) return <Lock size={14} className="text-primary-600" />;
  if (text.includes('🎭')) return <Shield size={14} className="text-primary-600" />;
  if (text.includes('🧪')) return <Activity size={14} className="text-primary-600" />;
  if (text.includes('⚠️')) return <ShieldAlert size={14} className="text-primary-600" />;
  if (text.includes('▶️')) return <Play size={14} className="text-primary-600" />;
  if (text.includes('📋')) return <Table size={14} className="text-primary-600" />;
  if (text.includes('👥')) return <UserCheck size={14} className="text-primary-600" />;
  if (text.includes('✍️')) return <PenTool size={14} className="text-primary-600" />;

  return null;
};

const Settings: React.FC = () => {
  const { data: settings, isLoading: settingsLoading } = useSettings();
  const { data: config, isLoading: configLoading } = usePagesConfig();
  const saveBatch = useSaveBatchSettings();
  const showAll = useShowAllPages();

  // Local state for pending changes
  const [localSettings, setLocalSettings] = useState<Record<string, any>>({});
  const [expandedPages, setExpandedPages] = useState<Record<string, boolean>>({});

  // Sync local state when settings data arrives
  useEffect(() => {
    if (settings) {
      setLocalSettings(JSON.parse(JSON.stringify(settings)));
    }
  }, [settings]);

  if (settingsLoading || configLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <Loader className="animate-spin text-primary-600" size={32} />
      </div>
    );
  }

  const pages = Object.entries(config || {}).filter(([id]) => id !== '0_Home' && id !== '13_Settings');

  const handleTogglePage = (pageId: string, visible: boolean) => {
    setLocalSettings(prev => ({
      ...prev,
      [pageId]: {
        ...(prev[pageId] || { tabs: {} }),
        visible
      }
    }));
  };

  const handleToggleTab = (pageId: string, tabName: string, visible: boolean) => {
    setLocalSettings(prev => {
      const pageData = prev[pageId] || { visible: true, tabs: {} };
      return {
        ...prev,
        [pageId]: {
          ...pageData,
          tabs: {
            ...(pageData.tabs || {}),
            [tabName]: visible
          }
        }
      };
    });
  };

  const handleSave = () => {
    saveBatch.mutate(localSettings, {
      onSuccess: () => toast.success('Settings saved successfully'),
      onError: (err: any) => toast.error(`Failed to save: ${err.message}`)
    });
  };

  const handleShowAll = () => {
    showAll.mutate(undefined, {
      onSuccess: () => toast.success('All pages and tabs enabled'),
      onError: (err: any) => toast.error(`Failed: ${err.message}`)
    });
  };

  const toggleExpand = (pageId: string) => {
    setExpandedPages(prev => ({
      ...prev,
      [pageId]: !prev[pageId]
    }));
  };

  return (
    <div className="max-w-4xl mx-auto pb-20">
      <div className="flex flex-col md:flex-row md:items-center justify-between mb-8 gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-3">
            <SettingsIcon className="text-primary-600" size={32} />
            Settings
          </h1>
          <p className="text-slate-600 dark:text-slate-400">Manage application configuration and feature visibility</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleShowAll}
            disabled={showAll.isPending}
            className="flex items-center gap-2 px-4 py-2 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors disabled:opacity-50"
          >
            <Eye size={18} className="text-primary-600" />
            <span>Show All</span>
          </button>
          <button
            onClick={handleSave}
            disabled={saveBatch.isPending}
            className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors shadow-sm shadow-primary-500/10 disabled:opacity-50"
          >
            {saveBatch.isPending ? <Loader className="animate-spin text-primary-600" size={18} /> : <Save size={18} className="text-primary-600" />}
            <span>Save Changes</span>
          </button>
        </div>
      </div>

      <div className="bg-white dark:bg-slate-900 rounded-xl shadow-sm border border-slate-200 dark:border-slate-800 overflow-hidden">
        <div className="p-6 border-b border-slate-200 dark:border-slate-800">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-white">Navigation Visibility</h2>
          <p className="text-sm text-slate-500 mt-1">Configure which pages and specific tabs are accessible in the UI.</p>
        </div>

        <div className="divide-y divide-slate-200 dark:divide-slate-800">
          {pages.map(([id, pageConfig]: [string, any]) => {
            const isExpanded = expandedPages[id];
            const tabs = pageConfig.tabs || [];
            const isVisible = localSettings[id]?.visible !== false;

            return (
              <div key={id} className="flex flex-col">
                <div className={`p-4 flex items-center justify-between hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors ${!isVisible ? 'bg-slate-50/50 dark:bg-slate-800/20' : ''}`}>
                  <div className="flex items-center gap-3">
                    {tabs.length > 0 ? (
                      <button
                        onClick={() => toggleExpand(id)}
                        className="p-1 hover:bg-slate-200 dark:hover:bg-slate-700 rounded transition-colors text-slate-500"
                      >
                        {isExpanded ? <ChevronDown size={18} className="text-primary-600" /> : <ChevronRight size={18} className="text-primary-600" />}
                      </button>
                    ) : (
                      <div className="w-7"></div>
                    )}
                    <div className="flex flex-col">
                      <span className={`font-medium transition-colors flex items-center gap-2 ${isVisible ? 'text-slate-900 dark:text-white' : 'text-slate-400 dark:text-slate-600 line-through'}`}>
                        <span className="text-primary-600">
                          {PAGE_ICONS[id]}
                        </span>
                        {stripEmoji(pageConfig.label || id)}
                      </span>
                      <span className="text-xs text-slate-400">{id}</span>
                    </div>
                  </div>
                  <button
                    onClick={() => handleTogglePage(id, !isVisible)}
                    className={`p-2 rounded-lg transition-colors ${isVisible ? 'text-primary-600 bg-primary-50 dark:bg-primary-900/20' : 'text-slate-400 bg-slate-100 dark:bg-slate-800'}`}
                  >
                    {isVisible ? <CheckSquare size={22} /> : <Square size={22} />}
                  </button>
                </div>

                {isExpanded && tabs.length > 0 && (
                  <div className="bg-slate-50/50 dark:bg-slate-800/30 pl-14 pr-4 py-2 divide-y divide-slate-100 dark:divide-slate-800/50">
                    {tabs.map((tab: string) => {
                      const isTabVisible = localSettings[id]?.tabs?.[tab] !== false;
                      const isTabDisabled = !isVisible;

                      return (
                        <div key={tab} className="py-3 flex items-center justify-between">
                          <span className={`text-sm flex items-center gap-2 ${isTabDisabled ? 'text-slate-400' : isTabVisible ? 'text-slate-700 dark:text-slate-300' : 'text-slate-400 line-through'}`}>
                            <span className="text-primary-600">
                              {getTabIcon(tab)}
                            </span>
                            {stripEmoji(tab)}
                          </span>
                          <button
                            disabled={isTabDisabled}
                            onClick={() => handleToggleTab(id, tab, !isTabVisible)}
                            className={`p-1.5 rounded transition-colors ${isTabDisabled ? 'opacity-30 cursor-not-allowed' : isTabVisible ? 'text-primary-600' : 'text-slate-400'}`}
                          >
                            {isTabVisible ? <CheckSquare size={18} className="text-primary-600" /> : <Square size={18} className="text-primary-600" />}
                          </button>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default Settings;
