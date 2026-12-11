import FeaturesGrid from "@/components/home/FeaturesGrid";

export default function Home() {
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
