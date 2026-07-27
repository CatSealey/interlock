import React from 'react'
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

const features = [
    {
        title: 'RBAC Orchestration',
        description: 'Complete role-based access control lifecycle management, hierarchy visualization, and drift detection.',
        path: '/rbac',
        icon: <Lock className="text-blue-500" size={24} />,
        color: 'bg-blue-50 dark:bg-blue-900/20',
    },
    {
        title: 'RLS & CLS Planner',
        description: 'Design and deploy row-level security and masking policies to protect sensitive data.',
        path: '/rls',
        icon: <Shield className="text-emerald-500" size={24} />,
        color: 'bg-emerald-50 dark:bg-emerald-900/20',
    },
    {
        title: 'SoD Workspace',
        description: 'Identify and resolve Segregation of Duties conflicts and manage break-glass exceptions.',
        path: '/sod',
        icon: <Scale className="text-amber-500" size={24} />,
        color: 'bg-amber-50 dark:bg-amber-900/20',
    },
    {
        title: 'Health Checks',
        description: 'Automated scans for account hygiene, dormant roles, and security privilege footprint.',
        path: '/health-checks',
        icon: <Activity className="text-rose-500" size={24} />,
        color: 'bg-rose-50 dark:bg-rose-900/20',
    },
    {
        title: 'User Management',
        description: 'Provisioning, role assignment, and offboarding workflows for Snowflake users.',
        path: '/user-management',
        icon: <Users className="text-violet-500" size={24} />,
        color: 'bg-violet-50 dark:bg-violet-900/20',
    },
    {
        title: 'Auth & Network Security',
        description: 'Manage network policies, authentication rules, and perimeter compliance.',
        path: '/auth-network',
        icon: <Globe className="text-cyan-500" size={24} />,
        color: 'bg-cyan-50 dark:bg-cyan-900/20',
    },
    {
        title: 'Monitoring & Observability',
        description: 'Real-time drift detection, task monitoring, and governance alerting dashboard.',
        path: '/monitoring',
        icon: <PieChart className="text-orange-500" size={24} />,
        color: 'bg-orange-50 dark:bg-orange-900/20',
    },
    {
        title: 'External Integrations',
        description: 'Connect InterLock to external tools, notifications, and identity providers.',
        path: '/integrations',
        icon: <Link2 className="text-indigo-500" size={24} />,
        color: 'bg-indigo-50 dark:bg-indigo-900/20',
    },
    {
        title: 'Data Governance',
        description: 'Asset cataloging, data lineage, and sensitivity classification mapping.',
        path: '/data-governance',
        icon: <Database className="text-teal-500" size={24} />,
        color: 'bg-teal-50 dark:bg-teal-900/20',
    },
    {
        title: 'Migration Studio',
        description: 'Automated tools for RBAC normalization and migration from legacy structures.',
        path: '/migration',
        icon: <Rocket className="text-purple-500" size={24} />,
        color: 'bg-purple-50 dark:bg-purple-900/20',
    },
    {
        title: 'Governance Templates',
        description: 'Pre-defined security blueprints and sector-specific guidance library.',
        path: '/templates',
        icon: <FileText className="text-pink-500" size={24} />,
        color: 'bg-pink-50 dark:bg-pink-900/20',
    },
    {
        title: 'Knowledge Base',
        description: 'Documentation, best practices, and search utility for all InterLock features.',
        path: '/knowledge-base',
        icon: <BookOpen className="text-sky-500" size={24} />,
        color: 'bg-sky-50 dark:bg-sky-900/20',
    },
]

const FeaturesGrid: React.FC = () => {
    return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 py-6">
            {features.map((feature) => (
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
                                Explore <ArrowRight size={14} />
                            </div>
                        </div>
                    </div>
                </Link>
            ))}
        </div>
    )
}

export default FeaturesGrid
