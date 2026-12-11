import React, { useState, useMemo, useEffect } from "react";
import {
  BookOpen,
  Book,
  Search,
  Info,
  FileText,
  Database,
  Clock,
  ChevronRight,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";
import {
  useDocuments,
  useDocument,
  useKnowledgeBaseSearch,
  useKnowledgeBaseInfo,
} from "@/hooks/useKnowledgeBase";
import { PageHeader } from "@/components/ui/PageHeader";
import { StandardCard } from "@/components/ui/StandardCard";
import { DocumentViewer } from "@/components/knowledge-base/DocumentViewer";

const formatBytes = (n: number) => `${(n / 1024).toFixed(1)} KB`;

const Loading = () => <p className="text-sm text-gray-500">Loading...</p>;
const ErrorMsg = ({ what }: { what: string }) => (
  <p role="alert" className="text-sm text-red-600">
    Failed to load {what}.
  </p>
);

const BrowseTab: React.FC<{
  selectedId: string | null;
  onSelect: (id: string) => void;
}> = ({ selectedId, onSelect }) => {
  const [category, setCategory] = useState<string>("");
  const { data: docs, isLoading, error } = useDocuments();
  const { data: doc, isLoading: docLoading, error: docError } =
    useDocument(selectedId);

  const categories = useMemo(
    () => Array.from(new Set((docs ?? []).map((d) => d.category))).sort(),
    [docs],
  );
  const visible = (docs ?? []).filter((d) => !category || d.category === category);

  if (isLoading) return <Loading />;
  if (error) return <ErrorMsg what="documentation" />;
  if (!docs || docs.length === 0) {
    return (
      <p className="text-sm text-gray-500">
        No documentation files found. Add .md, .html or .pdf files to the
        documentation folders and they will appear here automatically.
      </p>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <label htmlFor="kb-category" className="text-sm font-semibold dark:text-white">
          Category
        </label>
        <select
          id="kb-category"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="px-3 py-2 rounded-lg border border-gray-200 dark:border-gray-700 dark:bg-gray-800 dark:text-white text-sm"
        >
          <option value="">All</option>
          {categories.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {visible.map((d) => (
          <button
            key={d.id}
            type="button"
            onClick={() => onSelect(d.id)}
            aria-pressed={d.id === selectedId}
            className={`text-left bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border transition-all group ${d.id === selectedId ? "border-primary-500" : "border-gray-100 dark:border-gray-700 hover:border-primary-500/50"}`}
          >
            <div className="flex justify-between items-start mb-4">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <FileText size={20} />
              </div>
              <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                {formatBytes(d.size)}
              </span>
            </div>
            <h4 className="font-bold text-lg dark:text-white mb-1 group-hover:text-primary-600 transition-colors">
              {d.name}
            </h4>
            <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">
              {d.category} &middot; Modified {d.modified}
            </p>
            <span className="flex items-center gap-1 text-primary-600 text-xs font-bold">
              View Document <ChevronRight size={14} />
            </span>
          </button>
        ))}
      </div>

      {selectedId && (
        <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
          {docLoading && <Loading />}
          {docError && <ErrorMsg what="document" />}
          {doc && (
            <>
              <div className="mb-6">
                <h3 className="text-xl font-bold dark:text-white">{doc.name}</h3>
                <p className="text-xs text-gray-500 mt-1">
                  File: <code>{doc.id}</code> &middot; Last modified: {doc.modified}{" "}
                  &middot; Size: {doc.size.toLocaleString()} bytes
                </p>
              </div>
              <div className="dark:text-gray-200">
                <DocumentViewer doc={doc} />
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
};

const SearchTab: React.FC<{ onOpen: (id: string) => void }> = ({ onOpen }) => {
  const [input, setInput] = useState("");
  const [query, setQuery] = useState("");

  useEffect(() => {
    const t = setTimeout(() => setQuery(input), 300);
    return () => clearTimeout(t);
  }, [input]);

  const { data, isLoading, error } = useKnowledgeBaseSearch(query);

  return (
    <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
      <div className="max-w-3xl space-y-6">
        <div className="relative">
          <Search
            className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"
            size={20}
          />
          <input
            type="text"
            aria-label="Search documentation"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="e.g., RBAC, governance, role"
            className="w-full pl-12 pr-4 py-4 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-2xl outline-none focus:ring-4 focus:ring-primary-500/10 focus:border-primary-500 transition-all dark:text-white text-lg"
          />
        </div>

        {!query.trim() && (
          <p className="text-sm text-gray-500">
            Enter a search term to find relevant documentation.
          </p>
        )}
        {query.trim() && isLoading && <Loading />}
        {query.trim() && error && <ErrorMsg what="search results" />}
        {data && data.total === 0 && (
          <p className="text-sm text-amber-600">
            No documents found containing '{data.query}'.
          </p>
        )}
        {data && data.total > 0 && (
          <div className="space-y-4">
            <p className="text-sm text-emerald-600">
              Found {data.total} document(s) matching '{data.query}'
            </p>
            {data.results.map((r) => (
              <div
                key={r.id}
                className="p-4 rounded-xl border border-gray-100 dark:border-gray-700"
              >
                <h4 className="font-bold dark:text-white">
                  {r.name}{" "}
                  <span className="text-xs font-normal text-gray-500">
                    ({r.occurrences} occurrences)
                  </span>
                </h4>
                <p className="text-xs text-gray-500 mb-2">
                  {r.id} &middot; Modified {r.modified}
                </p>
                <p className="text-sm text-gray-600 dark:text-gray-400 whitespace-pre-wrap break-words">
                  {r.preview}
                </p>
                <button
                  type="button"
                  onClick={() => onOpen(r.id)}
                  className="mt-2 text-xs font-bold text-primary-600 hover:underline"
                >
                  View full document
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

const InfoTab: React.FC = () => {
  const { data, isLoading, error } = useKnowledgeBaseInfo();
  if (isLoading) return <Loading />;
  if (error || !data) return <ErrorMsg what="documentation information" />;

  const stats = [
    { label: "Total Documents", value: String(data.total_documents), icon: <FileText className="text-blue-600" /> },
    { label: "Total Size", value: formatBytes(data.total_size), icon: <Database className="text-emerald-600" /> },
    { label: "Most Recent", value: data.most_recent ?? "-", icon: <Clock className="text-amber-600" /> },
  ];

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {stats.map((stat) => (
          <div
            key={stat.label}
            className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 flex items-center gap-4"
          >
            <div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-xl">{stat.icon}</div>
            <div>
              <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                {stat.label}
              </p>
              <p className="text-xl font-black dark:text-white">{stat.value}</p>
            </div>
          </div>
        ))}
      </div>

      <StandardCard title="Available Documents" icon={<Info size={20} />}>
        {data.documents.length === 0 ? (
          <p className="text-sm text-gray-500">No documentation files found</p>
        ) : (
          <table className="min-w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500">
                <th className="py-2 pr-4">Document</th>
                <th className="py-2 pr-4">Category</th>
                <th className="py-2 pr-4">Size (KB)</th>
                <th className="py-2">Modified</th>
              </tr>
            </thead>
            <tbody className="dark:text-white">
              {data.documents.map((d) => (
                <tr key={d.id} className="border-t border-gray-100 dark:border-gray-700">
                  <td className="py-2 pr-4">{d.name}</td>
                  <td className="py-2 pr-4">{d.category}</td>
                  <td className="py-2 pr-4">{(d.size / 1024).toFixed(1)}</td>
                  <td className="py-2">{d.modified}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </StandardCard>

      <StandardCard title="Documentation Structure" icon={<Book size={20} />}>
        <ul className="text-sm space-y-1 dark:text-white">
          {data.categories.map((c) => (
            <li key={c.name}>
              <code>{c.name}/</code> &mdash; {c.document_count} document(s),{" "}
              {formatBytes(c.total_size)}
            </li>
          ))}
        </ul>
      </StandardCard>
    </div>
  );
};

const KnowledgeBase: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("browse");
  const [selectedDocId, setSelectedDocId] = useState<string | null>(null);

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "browse",
        label: "Browse Documentation",
        icon: <Book size={18} className="text-primary-600" />,
        settingsKey: "Browse Documentation",
      },
      {
        id: "search",
        label: "Search",
        icon: <Search size={18} className="text-primary-600" />,
        settingsKey: "Search",
      },
      {
        id: "info",
        label: "Information",
        icon: <Info size={18} className="text-primary-600" />,
        settingsKey: "Information",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["12_Knowledge_Base"];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter(
      (tab) => pageSettings.tabs?.[tab.settingsKey] !== false,
    );
  }, [settings]);

  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  return (
    <div>
      <PageHeader
        title="Knowledge Base"
        description="Documentation, best practices, and search utility for all InterLock features."
        icon={<BookOpen size={32} />}
      />

      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-6 py-4 text-sm whitespace-nowrap border-b-2 transition-all duration-200 ${activeTab === tab.id
              ? "border-primary-600 text-primary-600"
              : "border-transparent text-gray-400 hover:text-gray-600 hover:border-gray-300"
            }`}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      <div className="space-y-8">
        {activeTab === "browse" && (
          <BrowseTab selectedId={selectedDocId} onSelect={setSelectedDocId} />
        )}
        {activeTab === "search" && (
          <SearchTab
            onOpen={(id) => {
              setSelectedDocId(id);
              setActiveTab("browse");
            }}
          />
        )}
        {activeTab === "info" && <InfoTab />}
      </div>
    </div>
  );
};

export default KnowledgeBase;
