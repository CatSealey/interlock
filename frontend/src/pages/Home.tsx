import SetupWizardModal from '@/components/SetupWizardModal'
import FeaturesGrid from '@/components/FeaturesGrid'

export default function Home() {
  return (
    <div className="max-w-6xl mx-auto space-y-12">
      <section>
        <SetupWizardModal />
      </section>

      <section>
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white">Features & Modules</h2>
          <p className="text-slate-600 dark:text-slate-400">
            Explore the available governance and security modules
          </p>
        </div>
        <FeaturesGrid />
      </section>
    </div>
  )
}
