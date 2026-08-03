import SetupWizardModal from "@/components/setup/SetupWizardModal";
import FeaturesGrid from "@/components/home/FeaturesGrid";
import { useSetupStatus } from "@/hooks/useSetup";

export default function Home() {
  const { data: setupStatus, isLoading } = useSetupStatus();

  return (
    <div className="space-y-6 pb-12">
      <div className="flex flex-col gap-4">
        <div className="flex items-center">
          <img
            src="/assets/InterLockColour.png"
            alt="InterLock"
            className="h-[84px] w-auto dark:hidden"
          />
          <img
            src="/assets/InterLockWhite.png"
            alt="InterLock"
            className="h-[84px] w-auto hidden dark:block"
          />
        </div>
      </div>

      <section className="relative">
        <div className="absolute -inset-1 bg-gradient-to-r from-primary-600 to-indigo-600 rounded-2xl blur opacity-10"></div>
        <div className="relative bg-white dark:bg-gray-800 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
          <SetupWizardModal setupStatus={setupStatus} isLoading={isLoading} />
        </div>
      </section>

      <section>
        <FeaturesGrid />
      </section>

      <footer className="pt-12 border-t border-gray-100 dark:border-gray-800">
        <div className="flex justify-between items-center text-[10px] font-bold text-gray-400 uppercase tracking-widest">
          <span>v2.4.0-Enterprise</span>
          <div className="flex gap-6">
            <a href="#" className="hover:text-primary-600 transition-colors">
              Documentation
            </a>
            <a href="#" className="hover:text-primary-600 transition-colors">
              Support
            </a>
            <a href="#" className="hover:text-primary-600 transition-colors">
              Privacy
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}
