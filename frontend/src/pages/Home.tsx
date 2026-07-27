import SetupWizardModal from '@/components/SetupWizardModal'
import FeaturesGrid from '@/components/FeaturesGrid'
import { Layout } from 'lucide-react'

export default function Home() {
  return (
    <div className="max-w-6xl mx-auto space-y-12 pb-12">
      <div className="flex flex-col gap-2">
        <h1 className="text-4xl font-black text-gray-900 dark:text-white flex items-center gap-3">
          <span className="text-primary-600">Inter</span>Lock
        </h1>
        <p className="text-gray-500 font-medium">Complete Data Governance & Compliance Platform for Snowflake</p>
      </div>

      <section className="relative">
        <div className="absolute -inset-1 bg-gradient-to-r from-primary-600 to-indigo-600 rounded-2xl blur opacity-10"></div>
        <div className="relative bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
          <SetupWizardModal />
        </div>
      </section>

      <section>
        <div className="flex justify-between items-end mb-8">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-1">Features & Modules</h2>
            <p className="text-gray-500 text-sm">
              Explore the available governance and security modules
            </p>
          </div>
          <div className="flex gap-2">
            <span className="px-3 py-1 bg-primary-50 dark:bg-primary-900/30 text-primary-600 text-[10px] font-bold uppercase rounded-full border border-primary-200 dark:border-primary-800">
              Native App
            </span>
          </div>
        </div>
        <FeaturesGrid />
      </section>

      <footer className="pt-12 border-t border-gray-100 dark:border-gray-800">
        <div className="flex justify-between items-center text-[10px] font-bold text-gray-400 uppercase tracking-widest">
          <span>v2.4.0-Enterprise</span>
          <div className="flex gap-6">
            <a href="#" className="hover:text-primary-600 transition-colors">Documentation</a>
            <a href="#" className="hover:text-primary-600 transition-colors">Support</a>
            <a href="#" className="hover:text-primary-600 transition-colors">Privacy</a>
          </div>
        </div>
      </footer>
    </div>
  )
}
