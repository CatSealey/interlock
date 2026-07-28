import React, { useMemo } from 'react'
import { Link } from 'react-router-dom'
import {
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
    ArrowRight
} from 'lucide-react'
import { useSettings } from '../hooks/useSettings'

const FeaturesGrid: React.FC = () => {
    const { data: settings, isLoading } = useSettings()

    const features = useMemo(() => [
        {
            id: '1_RBAC_Orchestration',
            title: 'RBAC Orchestration',
            description: 'Complete role-based access control lifecycle management, hierarchy visualization, and drift detection.',
            path: '/rbac',
            icon: <Lock className="text-blue-600 dark:text-blue-400" size={24} />,
            color: 'bg-blue-50 dark:bg-blue-900/20',
        },
        {
            id: '2_RLS_and_CLS_Planner',
            title: 'RLS & CLS Planner',
            description: 'Design and deploy row-level security and masking policies to protect sensitive data.',
            path: '/rls',
            icon: <Shield className="text-emerald-600 dark:text-emerald-400" size={24} />,
            color: 'bg-emerald-50 dark:bg-emerald-900/20',
        },
        {
            id: '3_SoD_Workspace',
            title: 'SoD Workspace',
            description: 'Identify and resolve Segregation of Duties conflicts and manage break-glass exceptions.',
            path: '/sod',
            icon: <Scale className="text-amber-600 dark:text-amber-400" size={24} />,
            color: 'bg-amber-50 dark:bg-amber-900/20',
        },
        {
            id: '4_Health_Checks',
            title: 'Health Checks',
            description: 'Automated scans for account hygiene, dormant roles, and security privilege footprint.',
            path: '/health-checks',
            icon: <Activity className="text-rose-600 dark:text-rose-400" size={24} />,
            color: 'bg-rose-50 dark:bg-rose-900/20',
        },
        {
            id: '5_User_Management',
            title: 'User Management',
            description: 'Provisioning, role assignment, and offboarding workflows for Snowflake users.',
            path: '/user-management',
            icon: <Users className="text-violet-600 dark:text-violet-400" size={24} />,
            color: 'bg-violet-50 dark:bg-violet-900/20',
        },
        {
            id: '6_Auth_Network_Security',
            title: 'Auth & Network Security',
            description: 'Manage network policies, authentication rules, and perimeter compliance.',
            path: '/auth-network',
            icon: <Globe className="text-cyan-600 dark:text-cyan-400" size={24} />,
            color: 'bg-cyan-50 dark:bg-cyan-900/20',
        },
        {
            id: '7_Monitoring',
            title: 'Monitoring & Observability',
            description: 'Real-time drift detection, task monitoring, and governance alerting dashboard.',
            path: '/monitoring',
            icon: <PieChart className="text-orange-600 dark:text-orange-400" size={24} />,
            color: 'bg-orange-50 dark:bg-orange-900/20',
        },
        {
            id: '8_Integrations',
            title: 'External Integrations',
            description: 'Connect InterLock to external tools, notifications, and identity providers.',
            path: '/integrations',
            icon: <Link2 className="text-primary-600 dark:text-primary-400" size={24} />,
            color: 'bg-primary-50 dark:bg-primary-900/20',
        },
        {
            id: '9_Data_Governance',
            title: 'Data Governance',
            description: 'Asset cataloging, data lineage, and sensitivity classification mapping.',
            path: '/data-governance',
            icon: <Database className="text-teal-600 dark:text-teal-400" size={24} />,
            color: 'bg-teal-50 dark:bg-teal-900/20',
        },
        {
            id: '10_Migration_Studio',
            title: 'Migration Studio',
            description: 'Automated tools for RBAC normalization and migration from legacy structures.',
            path: '/migration',
            icon: <Rocket className="text-purple-600 dark:text-purple-400" size={24} />,
            color: 'bg-purple-50 dark:bg-purple-900/20',
        },
        {
            id: '11_Governance_Templates',
            title: 'Governance Templates',
            description: 'Pre-defined security blueprints and sector-specific guidance library.',
            path: '/templates',
            icon: <FileText className="text-pink-600 dark:text-pink-400" size={24} />,
            color: 'bg-pink-50 dark:bg-pink-900/20',
        },
        {
            id: '12_Knowledge_Base',
            title: 'Knowledge Base',
            description: 'Documentation, best practices, and search utility for all InterLock features.',
            path: '/knowledge-base',
            icon: <BookOpen className="text-sky-600 dark:text-sky-400" size={24} />,
            color: 'bg-sky-50 dark:bg-sky-900/20',
        },
    ], [])

    const filteredFeatures = useMemo(() => {
        if (!settings) return features
        return features.filter(f => settings[f.id]?.visible !== false)
    }, [settings, features])

    if (isLoading) {
        return (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 py-6 animate-pulse">
                {[...Array(6)].map((_, i) => (
                    <div key={i} className="h-40 bg-slate-100 dark:bg-slate-800 rounded-xl"></div>
                ))}
            </div>
        )
    }

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 py-6">
            {filteredFeatures.map((feature) => (
                <Link
                    key={feature.path}
                    to={feature.path}
                    className="group block card hover:shadow-lg transition-all border border-slate-200 dark:border-slate-800"
                >
                    <div className="flex items-start space-x-4">
                        <div className={`p-3 rounded-xl ${feature.color} group-hover:scale-110 transition-transform`}>
                            {feature.icon}
                        </div>
                        <div className="flex-1">
                            <h3 className="font-bold text-slate-900 dark:text-white group-hover:text-primary-600 transition-colors">
                                {feature.title}
                            </h3>
                            <p className="mt-1 text-sm text-slate-600 dark:text-slate-400 line-clamp-2">
                                {feature.description}
                            </p>
                            <div className="mt-3 flex gap-1 items-center text-xs font-semibold text-primary-600 dark:text-primary-400 opacity-0 group-hover:opacity-100 transition-opacity">
                                Explore <ArrowRight size={14} className="text-primary-600" />
                            </div>
                        </div>
                    </div>
                </Link>
            ))}
        </div>
    )
}

export default FeaturesGrid
