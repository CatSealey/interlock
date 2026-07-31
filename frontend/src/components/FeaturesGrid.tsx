import React, { useMemo } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'
import { useSettings } from '@/hooks/useSettings'
import { FEATURES } from '@/config/features'

const FeaturesGrid: React.FC = () => {
  const { data: settings, isLoading } = useSettings()

  const filteredFeatures = useMemo(() => {
    if (!settings) return FEATURES
    return FEATURES.filter(f => settings[f.id]?.visible !== false)
  }, [settings])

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
              <feature.icon className={feature.iconColorBase} size={24} />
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
