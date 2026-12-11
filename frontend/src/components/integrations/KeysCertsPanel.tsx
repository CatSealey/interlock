import { Scroll } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { useCredentialRoster } from '@/hooks/useCredentialGovernance'
import { useIntegrationCertificates } from '@/hooks/useIntegrations'
import { LoadingState, ErrorState, EmptyState } from '@/components/monitoring/shared/QueryStates'
import { Notice, errorMessage } from './shared'

export function KeysCertsPanel() {
  const roster = useCredentialRoster()
  const certs = useIntegrationCertificates()
  const keys = (roster.data ?? []).filter((c) => c.credential_type === 'RSA_KEY_PAIR')

  return (
    <StandardCard
      title="Keys & Certificates"
      subtitle="Key-pair inventory and TLS certificate status"
      icon={<Scroll size={20} />}
    >
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div>
          <h4 className="text-xs font-bold dark:text-white uppercase mb-4">Active Key Pairs</h4>
          {roster.isLoading && <LoadingState />}
          {roster.error && <ErrorState message={errorMessage(roster.error)} />}
          {roster.data && keys.length === 0 && <EmptyState message="No key pairs registered." />}
          {keys.length > 0 && (
            <table className="w-full text-left text-xs">
              <thead className="text-gray-400 uppercase font-bold border-b border-gray-100 dark:border-gray-800">
                <tr><th className="py-2">Identity</th><th>Age (days)</th><th>Status</th><th>Staged key</th></tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {keys.map((k) => (
                  <tr key={k.identifier}>
                    <td className="py-2 font-mono dark:text-white">{k.user_name}</td>
                    <td className="dark:text-gray-300">{k.age_days ?? 'N/A'}</td>
                    <td className="dark:text-gray-300">{k.rotation_status}</td>
                    <td className="dark:text-gray-300">{k.has_secondary_key_staged ? 'Yes' : 'No'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          <div className="mt-4">
            <Notice>Key generation and rotation are not performed here; use Credentials &amp; Tokens.</Notice>
          </div>
        </div>
        <div>
          <h4 className="text-xs font-bold dark:text-white uppercase mb-4">TLS Certificates</h4>
          {certs.isLoading && <LoadingState />}
          {certs.error && <ErrorState message={errorMessage(certs.error)} />}
          {certs.data && (
            <>
              {certs.data.certificates.length === 0 && <EmptyState message="No certificates tracked." />}
              <div className="mt-4"><Notice tone="warn">{certs.data.note}</Notice></div>
            </>
          )}
        </div>
      </div>
    </StandardCard>
  )
}
